import argparse
import json
import numpy as np
import time, math
from pathlib import Path
import re
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")

from io_helpers             import scenario_run_folder          # redirect-stdout helper
from quantum_aux            import prepare_input_scenarios
from qubo_model             import create_qubo_model
from simplified_qubo_model  import create_qubo_model_fixed
from qubits_reduction       import from_qubo_to_squbo
from quantum_circuit        import create_quantum_circuit
from solve_quantum          import solve
from plot_quantum           import plot_exploration_summary #, objective_value_evolution

# ---------------------------------------------------------------------------
# Global settings
# ---------------------------------------------------------------------------
USE_SIMPLIFIED = True  # toggle between simplified and full QUBO model
fake = False  # toggle between fake backend and ideal backend
if fake:
    RESULTS_DIR = Path("Results_simplified_Fake") if USE_SIMPLIFIED else Path("Results_Fake")
else:
    RESULTS_DIR = Path("Results_simplified") if USE_SIMPLIFIED else Path("Results")


def save_qubo_json(qubo_dict, offset, penalties, folder: Path):
    """
    Serialize the QUBO dictionary, offset, and penalties into a JSON file for human readability.

    Args:
        qubo_dict (dict[tuple[int, int] | tuple[str, str], float]):
            The QUBO coefficients mapping variable index or name pairs to coefficients.
        offset (float): The constant offset of the QUBO.
        penalties (dict[str, list[float]]): Penalty terms used in the QUBO model.
        folder (Path): The directory in which to save the 'qubo.json' file.
    """
    # Convert tuple keys to string "i,j"
    qubo_json = {f"{i},{j}": coeff for (i, j), coeff in qubo_dict.items()}
    payload = {"qubo": qubo_json, "offset": offset, "penalties": penalties}
    content = json.dumps(payload, indent=2)
    # Write serialized JSON string to file
    with open(folder / 'qubo.json', 'w', encoding='utf-8') as f:
        f.write(content)


def load_qubo_json(folder: Path):
    """
    Load QUBO dictionary, offset, and penalties from a previously saved JSON file.

    Supports both integer-indexed and string-named variable keys.

    Args:
        folder (Path): The directory containing the 'qubo.json' file.

    Returns:
        tuple[dict, float, dict]:
            - QUBO dictionary mapping variable index/name pairs to coefficients.
            - Offset value of the QUBO.
            - Penalties dictionary matching the saved format.
    """
    with open(folder / 'qubo.json', 'r', encoding='utf-8') as f:
        payload = json.load(f)

    # Reconstruct QUBO dict
    qubo = {}
    for key_str, coeff in payload['qubo'].items():
        parts = key_str.split(',')
        if len(parts) == 2:
            i_str, j_str = parts
            try:
                key = (int(i_str), int(j_str))
            except ValueError:
                key = (i_str, j_str)
        else:
            key = (key_str,)
        qubo[key] = coeff

    offset = payload['offset']
    penalties = payload.get('penalties', {})
    return qubo, offset, penalties


def main() -> None:
    """
    Execute the end-to-end quantum optimization pipeline for each defined scenario.

    Workflow:
        1. Parse command-line arguments for QUBO loading option.
        2. Prepare input scenarios.
        3. For each scenario:
           a. Create or load QUBO model, offset, and penalties and save to disk.
           b. Precompute QUBO matrices and Hamiltonian.
           c. For each run:
              i. Build quantum circuit and initial parameters.
             ii. Solve the QUBO via the quantum solver.
            iii. Generate and save plots for objective evolution and exploration summary.
             iv. Print detailed solution analysis and timing metrics.
        4. Print overall execution time.
    """
    # Parse CLI args
    parser = argparse.ArgumentParser(description="Quantum optimization pipeline with QUBO IO")
    parser.add_argument('--run-qmio', action='store_true',
                        help='Use previously saved QUBO/SQUBO files instead of recomputing')
    args = parser.parse_args()
    run_qmio_flag = args.run_qmio

    overall_t0 = time.time()

    scenarios = prepare_input_scenarios(["S-H24 — 5 buildings, 24 timesteps"])
    # scenarios = prepare_input_scenarios(["S‑A - Full surplus, cheap sell",
    #                                      "S‑A-1 - Full surplus, arbitrage opportunity",
    #                                      "S‑B - Full deficit, expensive buy",
    #                                      "S‑B-1 - Full deficit, price+deficit",
    #                                      "S-F - Caso límite de variables",
    #                                      "S-G - Caso Real, bat cargada",
    #                                      "S-G-1 - Caso Real, bat descargada",
    #                                      "S-H12 - 5 buildings, 12 timesteps",
    #                                      "S-H24 — 5 buildings, 24 timesteps"])

    for scen_idx, scen in enumerate(scenarios, start=25):
        scen_name = scen['name']
        print(f"\n=== {scen_name} ===")

        # Determine the reference solution based on the model simplification flag
        ref_sol = scen['reference_solution_sim'] if USE_SIMPLIFIED else scen['reference_solution']
        worst_sol = scen['worst_reference_solution_sim'] if USE_SIMPLIFIED else scen['worst_reference_solution']

        # Create scenario-specific results folder
        scen_folder = RESULTS_DIR / f"Scenario{scen_idx}"
        scen_folder.mkdir(parents=True, exist_ok=True)

        # QUBO generation or loading
        qubo_json_path = scen_folder / 'qubo.json'
        if run_qmio_flag and qubo_json_path.exists():
            qubo, offset, penalties = load_qubo_json(scen_folder)
            print(f"Loaded QUBO and penalties from {qubo_json_path}")
        else:
            if USE_SIMPLIFIED:
                penalties, (qubo, offset) = create_qubo_model_fixed(
                    scen['p_flat'], len(scen['p_flat']),
                    scen['grid_cost'], scen['sell_price'],
                    scen['initial_charge']
                )
            else:
                penalties, (qubo, offset) = create_qubo_model(
                    p_flat         = scen['p_flat'],
                    time_steps     = len(scen['p_flat']),
                    grid_cost      = scen['grid_cost'],
                    sell_price     = scen['sell_price'],
                    initial_charge = scen['initial_charge']
                )
            save_qubo_json(qubo, offset, penalties, scen_folder)
            print(f"Saved QUBO and penalties to {qubo_json_path}")

        # ---------------------------------------------------------------------------
        # Precompute QUBO matrices once per scenario (or load from JSON if --load-qubo)
        # ---------------------------------------------------------------------------
        squbo_json_path = scen_folder / "squbo.json"

        if run_qmio_flag and squbo_json_path.exists():
            # -----------------------------------------------------------------
            # 1) Read directly from "squbo.json" instead of recalculating
            # -----------------------------------------------------------------
            with open(squbo_json_path, "r", encoding="utf-8") as f:
                payload = json.load(f)

            # Reconstruct mat_qubo and squbo as NumPy arrays
            mat_qubo   = np.array(payload["mat_qubo"])
            squbo      = np.array(payload["squbo"])

            # Reconstruct variables: originally a set (or list) of strings
            # Here we read as a list, but convert to set to keep the same type
            variables  = set(payload["variables"])

            # Hamiltonian: deserialize from labels and coeffs to recreate SparsePauliOp
            h_obj = payload["hamiltonian"]
            labels_loaded = h_obj["labels"]      # e.g. ["IIIIX", "IIIXI", ...]
            coeffs_loaded = h_obj["coeffs"]      # e.g. [[1117.03125, 0.0], [15458.9062, 0.0], ...]
            coeffs_complex = [complex(r, i) for (r, i) in coeffs_loaded]

            from qiskit.quantum_info import SparsePauliOp
            hamiltonian = SparsePauliOp(labels_loaded, coeffs_complex)

            print(f"Loaded SQUBO (including Hamiltonian) from {squbo_json_path}")

        else:
            # -----------------------------------------------------------------
            # 2) If NOT in --load-qubo mode (or squbo.json doesn't exist), compute everything
            # -----------------------------------------------------------------
            mat_qubo, squbo, variables, hamiltonian = from_qubo_to_squbo(qubo)

            # Serialize what from_qubo_to_squbo returns to JSON
            labels = hamiltonian.paulis.to_labels()
            coeffs_complex = hamiltonian.coeffs
            coeffs_list = [[float(c.real), float(c.imag)] for c in coeffs_complex]

            resultados_squbo = {
                "mat_qubo":   mat_qubo.tolist(),
                "squbo":      squbo.tolist(),
                "variables":  list(variables),
                "hamiltonian": {
                    "labels": labels,
                    "coeffs": coeffs_list
                }
            }

            with open(squbo_json_path, "w", encoding="utf-8") as f:
                json.dump(resultados_squbo, f, indent=2)  # type: ignore

            name = scen["name"]
            print(f"\nScenario: {name}\n")
            print(f"Saved SQUBO (including Hamiltonian) to {squbo_json_path}")

        # ---------------------------------------------------------------------------
        # Continue with the original flow
        # ---------------------------------------------------------------------------
        vars_sorted = sorted(variables)
        n_qubo   = mat_qubo.shape[0]
        n_qubits = math.ceil(math.log2(2 * n_qubo))
        print(f"Classical vars: {n_qubo} | Qubits: {n_qubits}")

        # Execute solver runs
        # N_RUNS = scen.get('n_runs', 1) or 1
        N_RUNS = 1
        for run_id in range(1, N_RUNS + 1):
            print(f"\nRun number: {run_id}\n")
            # Redirect output and file saving context; run_dir not used directly
            with scenario_run_folder(RESULTS_DIR, scen_idx, run_id):
                opt_start = time.time()

                # Build circuit and initial random parameters
                qc  = create_quantum_circuit(n_qubo)
                x0  = 2 * np.pi * np.random.random(n_qubo)

                # Solve QUBO using quantum solver
                sols, hists, vals, quantum_counts = solve(
                    x0, qc, hamiltonian, penalties,
                    shots=1024, n_runs=1,
                    scenario=scen,
                    variables=vars_sorted,
                    reference_vector=ref_sol,
                    verbose=True
                )
                opt_end = time.time()
                hist = hists[0]
                sol  = sols[0]
                quantum_calls = quantum_counts[0]

                # Save plots for analysis
                # objective_value_evolution(
                #     np.asarray(hist['objective'], dtype=float), 0)

                run_folder = RESULTS_DIR / f"Scenario{scen_idx}" / str(run_id)
                if not run_qmio_flag:
                    plot_exploration_summary(
                        theta_history        = hist['theta'],
                        logical_solutions    = hist['logical'],
                        logical_solutions_cos= hist['logical_cos'],
                        target_solution      = ref_sol,
                        step=100
                    )
                else:
                    # FLAG ACTIVATED: save the entire exploration summary to a single JSON inside run_folder
                    theta_all = hist["theta"]
                    logical_all = hist["logical"]
                    logical_cos_all = hist["logical_cos"]

                    # Convert NumPy arrays to plain Python lists, if needed
                    theta_all = [np.asarray(t).tolist() for t in theta_all]
                    logical_all = [np.asarray(l).tolist() for l in logical_all]
                    logical_cos_all = [np.asarray(c).tolist() for c in logical_cos_all]

                    # Build a single payload containing all iterations
                    plot_payload = {
                        "theta_history": theta_all,
                        "logical_solutions": logical_all,
                        "logical_solutions_cos": logical_cos_all,
                        "target_solution": list(ref_sol),
                        "step": 100
                    }

                    # Write that payload to one JSON file in the run_folder
                    filename = run_folder / "plot_results.json"
                    with open(filename, "w", encoding="utf-8") as pj:
                        json.dump(plot_payload, pj, indent=2)

                    print(f"Saved exploration summary JSON in {filename}")

                # Detailed solution summary
                names_used = [vars_sorted[i] for i, v in enumerate(sol) if v == 1]
                t_vars = defaultdict(list)
                for name in names_used:
                    nums = re.findall(r'\d+', name)
                    if nums:
                        t = int(nums[0])
                        t_vars[t].append(name)
                for t in sorted(t_vars):
                    print(f"t{t}_vars = {t_vars[t]}")

                print("\n")
                # scen_name = scen['name']
                # print(f"\n=== {scen_name} ===")
                print("all_vars =", vars_sorted)

                # ---------------------------------------------------
                # Calculation of total price (€) for the found solution
                # ---------------------------------------------------
                total_price = 0.0
                for name in names_used:
                    nums = re.findall(r'\d+', name)
                    if not nums:
                        continue
                    t = int(nums[0])
                    if name.startswith('grid_out'):
                        expo = int(nums[1])
                        power = 2 ** expo
                        total_price -= power * scen['sell_price'][t] / 1000
                    elif name.startswith('grid_in'):
                        expo = int(nums[1])
                        power = 2 ** expo
                        total_price += power * scen['grid_cost'][t] / 1000
                    # other variables → cost 0

                print(f"\nTotal scenario price in euros (quantum solution): {total_price:.2f}")

                # ---------------------------------------------------
                # Calculation of total price (€) for the reference optimal solution
                # ---------------------------------------------------
                # First, extract the variable names that 'ref_sol' activates
                names_ref_used = [vars_sorted[i] for i, v in enumerate(ref_sol) if v == 1]

                total_price_ref = 0.0
                for name in names_ref_used:
                    nums = re.findall(r'\d+', name)
                    if not nums:
                        continue
                    t = int(nums[0])
                    if name.startswith('grid_out'):
                        expo = int(nums[1])
                        power = 2 ** expo
                        total_price_ref -= power * scen['sell_price'][t] / 1000
                    elif name.startswith('grid_in'):
                        expo = int(nums[1])
                        power = 2 ** expo
                        total_price_ref += power * scen['grid_cost'][t] / 1000
                    # other variables → cost 0
                print(f"Total scenario price in euros (optimum solution): {total_price_ref:.2f}")

                # ---------------------------------------------------
                # Calculation of total price (€) for the reference worst solution
                # ---------------------------------------------------
                # First, extract the variable names that 'ref_sol' activates
                names_ref_used = [vars_sorted[i] for i, v in enumerate(worst_sol) if v == 1]

                total_price_worse = 0.0
                for name in names_ref_used:
                    nums = re.findall(r'\d+', name)
                    if not nums:
                        continue
                    t = int(nums[0])
                    if name.startswith('grid_out'):
                        expo = int(nums[1])
                        power = 2 ** expo
                        total_price_worse -= power * scen['sell_price'][t] / 1000
                    elif name.startswith('grid_in'):
                        expo = int(nums[1])
                        power = 2 ** expo
                        total_price_worse += power * scen['grid_cost'][t] / 1000
                    # other variables → cost 0
                print(f"Total scenario price in euros (worst solution): {total_price_worse:.2f}")

                # print(f"Solution cost percentage: {100 * total_price/total_price_ref:.6f}%")
                numerator = total_price - total_price_ref
                denominator = total_price_worse - total_price_ref
                if abs(denominator) < 1e-12:
                    scaled_score = float("nan")
                    quality_score = float("nan")
                    print("Warning: Cannot compute scaled score (denominator near to 0).")
                else:
                    scaled_score = numerator / denominator
                    quality_score = 1 - scaled_score
                print(f"Max/min scale: {scaled_score}")
                print(f"Quality score: {quality_score} ")

                # Energy calculations
                # miedo = [0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0]
                # miedo2 = [0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 1, 0, 0, 0]

                pad      = [1] * (2 ** n_qubits - len(sol))
                spin_z   = np.array([1 if x == 0 else -1 for x in sol] + pad)
                spin_opt = np.array([1 if x == 0 else -1 for x in ref_sol] + pad)
                # spin_miedo = np.array([1 if x == 0 else -1 for x in miedo] + pad)
                # spin_miedo2 = np.array([1 if x == 0 else -1 for x in miedo2] + pad)
                sce_energy = (spin_z @ squbo @ spin_z.T) / (2 * n_qubits)
                opt_energy = (spin_opt @ squbo @ spin_opt.T) / (2 * n_qubits)
                # miedo_energy = (spin_miedo @ squbo @ spin_miedo.T) / (2 * n_qubits)
                # miedo_energy2 = (spin_miedo2 @ squbo @ spin_miedo2.T) / (2 * n_qubits)
                print("\nBinary solution:", sol.tolist())
                print(f"Final classical energy: {sce_energy:.2f}")
                print(f"Final optimum classical energy: {opt_energy:.2f}")
                print(f"Solution energy percentage: {100 * sce_energy/opt_energy:.6f}%")
                print(f"Quantum cycles: {quantum_calls}")
                # print(f"MIEDO: {miedo_energy}")
                # print(f"Miedo %: {100 * miedo_energy / opt_energy:.6f}%")
                # print(f"MIEDO2: {miedo_energy2}")
                # print(f"Miedo2 %: {100 * miedo_energy2 / opt_energy:.6f}%")

                # QUBO-level energy comparison
                aux = np.array(ref_sol)
                print(f"\nEnergy QUBO ref: {aux @ mat_qubo @ aux.T}")
                print(f"Energy QUBO sol: {sol @ mat_qubo @ sol.T}")

                # Timing metrics
                total_elapsed = opt_end - opt_start
                m, s = divmod(int(total_elapsed), 60)
                print(f"\nRun time: {m} min {s} s")

        # Scenario-level summary
        elapsed = int(time.time() - overall_t0)
        print(f"--- Scenario {scen_idx} done in {elapsed} s ---")

    # Overall execution summary
    total_t = time.time() - overall_t0
    m, s = divmod(int(total_t), 60)
    print(f"\n=== ALL SCENARIOS FINISHED in {m} min and {s} s ===")


if __name__ == '__main__':
    main()
