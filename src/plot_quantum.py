import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from matplotlib import patheffects as pe
matplotlib.use("Agg")
import os
from pathlib import Path
from collections import defaultdict
from qiskit.quantum_info import SparsePauliOp
from sklearn.decomposition import PCA
from quantum_aux import prepare_input_scenarios


# --- Configuración visual global para paper ---
plt.rcParams.update({
    "font.size": 11,          # tamaño de fuente global ≈ caption LaTeX
    "axes.titlesize": 0,      # elimina títulos automáticos
    "axes.labelsize": 11,     # ejes más legibles
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "legend.fontsize": 10,
})

_SAVE_DIR = lambda fname: Path(os.environ.get("QUANTUM_RUN_DIR", ".")) / fname

_PARITY = np.array([-1 if bin(i).count("1") % 2 else 1 for i in range(256)], dtype=np.complex128)

def plot_quantum_results_0(final_bin, index):
    """
    Plot the distribution of results, highlighting the top 4 most probable bitstrings.

    Args:
        final_bin (dict): Dictionary of bitstrings as keys and their probabilities as values.
        index (int): Number of the scenario.
    """
    matplotlib.rcParams.update({"font.size": 10})
    final_bits = final_bin
    values = np.abs(list(final_bits.values()))
    top_4_values = sorted(values, reverse=True)[:4]
    positions = []
    for value in top_4_values:
        positions.append(np.where(values == value)[0])
    fig = plt.figure(figsize=(11, 6))
    ax = fig.add_subplot(1, 1, 1)
    plt.xticks(rotation=45)
    plt.title("Result Distribution")
    plt.xlabel("Bitstrings (reversed)")
    plt.ylabel("Probability")
    ax.bar(list(final_bits.keys()), list(final_bits.values()), color="tab:grey")
    for p in positions:
        ax.get_children()[int(p)].set_color("tab:purple")
    # plt.show()
    plt.savefig(f"Results/Quantum_Results_{index}.png")

def _plot_cdf(objective_values: dict, ax, color):
    """
    Helper function to plot the cumulative distribution function (CDF).

    Args:
        objective_values (dict): Dictionary of objective function values and their probabilities.
        ax (matplotlib.axes.Axes): The axes object where the CDF is plotted.
        color (str): Color of the CDF curve.
    """
    x_vals = sorted(objective_values.keys(), reverse=True)
    y_vals = np.cumsum([objective_values[x] for x in x_vals])
    ax.plot(x_vals, y_vals, color=color)

def plot_cdf(dist, ax, index, title='CDF values'):
    """
    Plot the cumulative distribution function (CDF) for a given distribution.

    Args:
        dist (dict): Dictionary of objective function values and their probabilities.
        ax (matplotlib.axes.Axes): The axes object where the CDF is plotted.
        title (str): Title of the CDF plot.
        index (int): Number of the scenario.
    """
    _plot_cdf(dist, ax, "C1")
    ax.vlines(min(list(dist.keys())), 0, 1, "C1", linestyle="--")
    ax.set_title(title)
    ax.set_xlabel("Objective function value")
    ax.set_ylabel("Cumulative distribution function")
    ax.grid(alpha=0.3)
    plt.savefig(f"Results/Cumulative_Distribution_Functions_{index}.png")

def samples_to_objective_values(samples, hamiltonian):
    """
    Convert samples (bitstrings) to their corresponding objective function values.

    Args:
        samples (dict): Dictionary of bitstrings and their probabilities.
        hamiltonian (SparsePauliOp): The Hamiltonian operator for the problem.

    Returns:
        defaultdict: Objective function values with their associated probabilities.
    """
    objective_values = defaultdict(float)
    for bit_str, prob in samples.items():
        candidate_sol = int(bit_str)
        f_val = evaluate_sparse_pauli(candidate_sol, hamiltonian).real
        objective_values[f_val] += prob

    return objective_values

def plot_quantum_results(final_bin, index):
    """
    Plot the top 10 most probable bitstrings and their probabilities.

    Args:
        final_bin (dict): Dictionary of bitstrings as keys and their probabilities as values.
        index (int): Number of the scenario.
    """
    # Sort the bitstrings by probability in descending order
    sorted_bits = sorted(final_bin.items(), key=lambda x: x[1], reverse=True)

    # Select the top 10 most probable bitstrings
    top_10_bits = sorted_bits[:10]

    # Extract bitstrings and their corresponding probabilities
    bitstrings, probabilities = zip(*top_10_bits)

    # Print the top 10 most probable bitstrings to the console
    # print("\nTop 10 most probable bitstrings:")
    # for i, (bitstring, prob) in enumerate(top_10_bits, 1):
    #     print(f"{i}. Bitstring: {bitstring}, Probability: {prob:.4f}")

    # Create the plot
    plt.figure(figsize=(10, 6))
    plt.bar(bitstrings, probabilities, color="tab:blue")
    plt.xticks(rotation=45, fontsize=10)
    plt.title("Top 10 Most Probable Bitstrings")
    plt.xlabel("Bitstrings")
    plt.ylabel("Probability")
    plt.tight_layout()
    # plt.show()
    plt.savefig(f"Results/Most_Probable_Solutions_{index}.png")

def to_bitstring(integer, num_bits):
    """
    Convert an integer to a bitstring of a specified number of bits.

    Args:
        integer (int): The integer to convert.
        num_bits (int): The number of bits in the bitstring.

    Returns:
        list: A list of integers representing the bitstring.
    """
    result = np.binary_repr(integer, width=num_bits)
    return [int(digit) for digit in result]

def objective_value_evolution(obj, index):
    """
    Plot the evolution of the objective function values over iterations.

    Args:
        obj (list): A list of objective function values.
        index (int): Number of the scenario.
    """
    plt.figure(figsize=(12, 6))
    plt.plot(obj)
    plt.xlabel("Iteration")
    plt.ylabel("Cost")
    # plt.show()
    plt.savefig(f"Results/Objective_Function_Evolution_{index}.png")
    plt.close()

def evaluate_sparse_pauli(state: int, observable: SparsePauliOp) -> complex:
    """
    Evaluate the expectation value of a measured state with respect to a SparsePauliOp.

    Args:
        state (int): Integer representation of the bitstring.
        observable (SparsePauliOp): Hamiltonian in SparsePauliOp format.

    Returns:
        complex: The energy value of the given state.
    """
    packed_uint8 = np.packbits(observable.paulis.z, axis=1, bitorder="little")
    state_bytes = np.frombuffer(state.to_bytes(packed_uint8.shape[1], "little"), dtype=np.uint8)
    reduced = np.bitwise_xor.reduce(packed_uint8 & state_bytes, axis=1)
    return np.sum(observable.coeffs * _PARITY[reduced])

def calculate_all_energies(final_distribution, hamiltonian):
    """
    Calculate the energy of all solutions in the final distribution.

    Args:
        final_distribution (dict): Dictionary of bitstrings and probabilities.
        hamiltonian (SparsePauliOp): The Hamiltonian operator for the problem.

    Returns:
        dict: Dictionary with the energies of all solutions.
    """
    energies = {}
    for bit_str, prob in final_distribution.items():
        candidate_sol = int(bit_str, 2)  # Convert bitstring to integer
        energy = evaluate_sparse_pauli(candidate_sol, hamiltonian).real
        energies[bit_str] = energy
    return energies

def plot_energies(energies, index):
    """
    Create a bar chart where each bar represents the number of solutions in an energy range,
    with ranges sorted from highest to lowest energy. Percentages are displayed above each bar.

    Args:
        energies (dict): Dictionary with bitstrings as keys and their corresponding energies as values.
        index (int): Number of the scenario.
    """
    # Extract energy values
    energy_values = list(energies.values())

    # Determine the range limits
    min_energy = min(energy_values)
    max_energy = max(energy_values)
    bins = np.linspace(min_energy, max_energy, 11)  # Create 10 equal ranges

    # Count how many solutions fall into each range
    counts, bin_edges = np.histogram(energy_values, bins=bins)

    # Prepare labels for the ranges and reverse them to go from highest to lowest
    labels = [f"{bin_edges[i]:.2f} - {bin_edges[i + 1]:.2f}" for i in range(len(bin_edges) - 1)]
    labels.reverse()
    counts = counts[::-1]

    # Calculate percentages
    total_solutions = sum(counts)
    percentages = [(count / total_solutions) * 100 for count in counts]

    # Create the bar chart
    plt.figure(figsize=(12, 6))
    bars = plt.bar(labels, counts, color="tab:blue", width=0.8)
    plt.xticks(rotation=45, fontsize=10, ha='right')
    plt.title("Distribution of Solutions by Energy Range")
    plt.xlabel("Energy Range")
    plt.ylabel("Number of Solutions")
    plt.tight_layout()

    # Add percentages on top of each bar
    for bar, percent in zip(bars, percentages):
        plt.text(
            bar.get_x() + bar.get_width() / 2,  # Centered on the bar
            bar.get_height() + 0.5,  # Slightly above the bar
            f"{percent:.2f}%",  # Format as percentage
            ha='center', fontsize=9
        )

    # plt.show()
    plt.savefig(f"Results/Energy_Distribution_{index}.png")

def plot_exploration_summary(theta_history, logical_solutions, logical_solutions_cos=None,
                            target_solution=None, step=100):
# def plot_exploration_summary(theta_history, logical_solutions, logical_solutions_cos=None,
#                              classical_energies=None, target_solution=None, step=100):
    """
    Dibuja cinco gráficas, muestreando cada `step` iteraciones para mejor legibilidad.
    """
    iterations = np.arange(len(theta_history))
    theta_array = np.array(theta_history)
    logical_array = np.array(logical_solutions)

    sampled_idx = np.arange(0, len(theta_array), step)
    sampled_iterations = iterations[sampled_idx]

    # PCA θ
    pca_theta = PCA(n_components=2).fit_transform(theta_array)
    plt.figure(figsize=(7, 5))
    plt.scatter(pca_theta[:, 0], pca_theta[:, 1], c=iterations, cmap='viridis')
    plt.title("Exploración de DE en el espacio de parámetros θ ∈ [0, 2π)")
    plt.colorbar(label="Iteración")
    plt.xlabel("PCA 1")
    plt.ylabel("PCA 2")
    plt.grid(True)
    plt.savefig(_SAVE_DIR("DE_Exploration_0_2pi.png"), dpi=300, bbox_inches="tight")
    plt.close()
    # plt.show()

    # PCA ±1
    proj_logic = PCA(n_components=2).fit_transform(logical_array)
    plt.figure(figsize=(7, 5))
    plt.scatter(proj_logic[:, 0], proj_logic[:, 1], c=iterations, cmap='plasma')
    plt.title("Exploración de DE en el espacio de soluciones lógicas (±1)")
    plt.colorbar(label="Iteración")
    plt.xlabel("PCA 1")
    plt.ylabel("PCA 2")
    plt.grid(True)
    plt.savefig(_SAVE_DIR("DE_Exploration_0_1.png"), dpi=300, bbox_inches="tight")
    plt.close()
    # plt.show()

    # PCA cos(θ)
    if logical_solutions_cos is not None:
        logical_soft_array = np.array(logical_solutions_cos)
        proj_soft = PCA(n_components=2).fit_transform(logical_soft_array)
        plt.figure(figsize=(7, 5))
        plt.scatter(proj_soft[:, 0], proj_soft[:, 1], c=iterations, cmap='coolwarm')
        plt.title("Exploración en el espacio suavizado cos(θ)")
        plt.colorbar(label="Iteración")
        plt.xlabel("PCA 1")
        plt.ylabel("PCA 2")
        plt.grid(True)
        plt.savefig(_SAVE_DIR("DE_Exploration_cos.png"), dpi=300, bbox_inches="tight")
        plt.close()
        # plt.show()

    # Energía clásica
    # if classical_energies is not None:
    #     classical_array = np.array(classical_energies)[sampled_idx]
    #     plt.figure(figsize=(8, 4))
    #     plt.plot(sampled_iterations, classical_array, marker='o', linestyle='-', color='crimson')
    #
    #     # Etiquetar solo el último valor
    #     last_iter = sampled_iterations[-1]
    #     last_val = classical_array[-1]
    #     plt.text(last_iter, last_val + 15, f"{last_val:.0f}", fontsize=10, ha='center', va='bottom', color='black')
    #
    #     plt.title("Evolución de la energía clásica H(logical)")
    #     plt.xlabel("Iteración")
    #     plt.ylabel("H clásico")
    #     plt.grid(True)
    #     plt.tight_layout()
    #     plt.savefig(_SAVE_DIR("Classic_energy.png"), dpi=300, bbox_inches="tight")
    #     plt.close()
        # plt.show()

    # Distancia de Hamming
    if target_solution is not None:
        hamming_all = []
        for sol in logical_array:
            bin_sol = (sol == -1).astype(int)  # -1 → 1 ,  +1 → 0
            hamming_all.append(np.sum(bin_sol != target_solution))

        hamming_sampled = np.array(hamming_all)[sampled_idx]
        plt.figure(figsize=(8, 4))
        plt.plot(sampled_iterations, hamming_sampled,
                 marker='x', linestyle='-', color='navy')
        plt.title("Hamming distance to reference solution")
        plt.xlabel("Iteration")
        plt.ylabel("Hamming distance")
        plt.grid(True)
        plt.savefig(_SAVE_DIR("Hamming_distance.png"), dpi=300, bbox_inches="tight")
        plt.close()
        # plt.show()

# ─────────────────────────────────────────────────────────────────────────────
# Visualización del escenario a partir de p_flat (heatmap + agregados)
# ─────────────────────────────────────────────────────────────────────────────

# Tamaños "paper"
FONT_TICKS  = 14   # índices t_0, B_1, etc.
FONT_LABEL  = 14   # ejes X/Y y colorbar label
FONT_LEGEND = 14   # leyendas
FONT_ANN    = 15   # numeritos dentro de celdas/barras

SAVE_PDF = True

def set_paper_fonts(label=20, ticks=18, legend=18):
    """Ajusta de una vez los tamaños típicos para todas las figuras."""
    global FONT_LABEL, FONT_TICKS, FONT_LEGEND
    FONT_LABEL  = int(label)
    FONT_TICKS  = int(ticks)
    FONT_LEGEND = int(legend)

def apply_paper_style(fig, axes):
    """Aplica estilo de paper a uno o varios ejes (Axes, list/tuple o np.ndarray)."""
    if axes is None:
        ax_list = []
    elif isinstance(axes, np.ndarray):
        ax_list = [ax for ax in axes.ravel().tolist() if ax is not None]
    elif isinstance(axes, (list, tuple)):
        ax_list = [ax for ax in axes if ax is not None]
    else:
        ax_list = [axes]

    for ax in ax_list:
        if hasattr(ax, "set_title"): ax.set_title("")
        if hasattr(ax, "tick_params"): ax.tick_params(axis="both", which="major", labelsize=FONT_TICKS)
        # Si quieres, fuerza también tamaño de etiquetas de ejes:
        if ax.get_xlabel(): ax.set_xlabel(ax.get_xlabel(), fontsize=FONT_LABEL)
        if ax.get_ylabel(): ax.set_ylabel(ax.get_ylabel(), fontsize=FONT_LABEL)

    fig.set_size_inches(12, fig.get_size_inches()[1])  # ensancha un poco por defecto
    fig.tight_layout(rect=[0, 0, 1, 0.98])

def style_colorbar(cbar):
    cbar.ax.tick_params(labelsize=FONT_TICKS)
    cbar.set_label(cbar.ax.get_ylabel() or "", fontsize=FONT_LABEL)

def style_legend(leg):
    for t in leg.get_texts():
        t.set_fontsize(FONT_LEGEND)

def _ensure_parent_dir(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)

def _text_contrast(ax, x, y, s, face_rgba, fontsize=FONT_ANN, weight="bold"):
    """
    Dibuja texto dentro de una celda con color automático (negro/blanco)
    dependiendo del fondo, y con un halo para contraste.
    """
    r, g, b, _ = face_rgba
    L = 0.299*r + 0.587*g + 0.114*b
    color = "black" if L > 0.60 else "white"
    txt = ax.text(
        x, y, s,
        ha="center", va="center",
        color=color, fontsize=fontsize, fontweight=weight,
    )
    txt.set_path_effects([
        pe.withStroke(linewidth=2.2, foreground=("white" if color == "black" else "black"))
    ])
    return txt


def plot_pflat_split_panels(p_flat, fname="Results/Scenario_SF_pflat_split.png"):
    """
    Dos subplots: arriba excedentes (E_{t,i}^+), abajo déficits (E_{t,i}^-).
    Si sólo hay excedentes o déficits, muestra un único panel.
    Los números internos usan un tamaño de fuente ampliado.
    """
    pflat = np.asarray(p_flat)
    data_pos = np.clip(pflat, 0, None).T
    data_neg = -np.clip(pflat, None, 0).T

    T, B = pflat.shape[0], pflat.shape[1]
    timesteps = [f"$t_{{{i}}}$" for i in range(T)]
    buildings = [f"$B_{j+1}$" for j in range(B)]

    vmax_pos = max(1, float(np.nanmax(data_pos))) if np.any(data_pos > 0) else 1.0
    vmax_neg = max(1, float(np.nanmax(data_neg))) if np.any(data_neg > 0) else 1.0

    only_pos = np.any(data_pos > 0) and not np.any(data_neg > 0)
    only_neg = np.any(data_neg > 0) and not np.any(data_pos > 0)

    # tamaño de texto dentro de celdas
    ANN_SIZE = FONT_ANN + 4

    def _annotate(ax, data, cmap, vmax, sign):
        for t in range(T):
            for b in range(B):
                val = data[b, t]
                if val > 0:
                    rgba = cmap(val / vmax)
                    _text_contrast(ax, t, b, f"{sign}{int(val)}", rgba, fontsize=ANN_SIZE)

    if only_pos or only_neg:
        fig, ax = plt.subplots(1, 1, figsize=(12, 4.0))
        if only_pos:
            cmap = plt.get_cmap("Blues")
            im = ax.imshow(data_pos, aspect="auto", vmin=0, vmax=vmax_pos, cmap=cmap)
            _annotate(ax, data_pos, cmap, vmax_pos, "+")
        else:
            cmap = plt.get_cmap("Reds")
            im = ax.imshow(data_neg, aspect="auto", vmin=0, vmax=vmax_neg, cmap=cmap)
            _annotate(ax, data_neg, cmap, vmax_neg, "-")

        ax.set_xticks(range(T)); ax.set_xticklabels(timesteps)
        ax.set_yticks(range(B)); ax.set_yticklabels(buildings)
        ax.set_xlabel("Time step", fontsize=FONT_LABEL)
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label("[kWh]", fontsize=FONT_LABEL)
        style_colorbar(cbar)
        out_path = _SAVE_DIR(fname)
        _ensure_parent_dir(out_path)
        apply_paper_style(fig, ax)
        plt.savefig(out_path.with_suffix(".pdf"), dpi=400, bbox_inches="tight")
        plt.close()
        return

    # Caso mixto: dos paneles
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    cmap_pos = plt.get_cmap("Blues")
    cmap_neg = plt.get_cmap("Reds")

    im1 = axes[0].imshow(data_pos, aspect="auto", vmin=0, vmax=vmax_pos, cmap=cmap_pos)
    _annotate(axes[0], data_pos, cmap_pos, vmax_pos, "+")
    cbar1 = plt.colorbar(im1, ax=axes[0]); style_colorbar(cbar1)

    im2 = axes[1].imshow(data_neg, aspect="auto", vmin=0, vmax=vmax_neg, cmap=cmap_neg)
    _annotate(axes[1], data_neg, cmap_neg, vmax_neg, "-")
    cbar2 = plt.colorbar(im2, ax=axes[1]); style_colorbar(cbar2)

    for ax in axes:
        ax.set_yticks(range(B)); ax.set_yticklabels(buildings)
    axes[1].set_xticks(range(T)); axes[1].set_xticklabels(timesteps)
    axes[1].set_xlabel("Time step", fontsize=FONT_LABEL)

    out_path = _SAVE_DIR(fname)
    _ensure_parent_dir(out_path)
    apply_paper_style(fig, axes)
    plt.savefig(out_path.with_suffix(".pdf"), dpi=400, bbox_inches="tight")
    plt.close()

def plot_pflat_split_panels_1(p_flat, fname="Results/Scenario_SF_pflat_split.png"):
    """
    Heatmap(s) por timestep y edificio.
    - Si hay solo excedentes → muestra solo el panel positivo.
    - Si hay solo déficits    → muestra solo el panel negativo.
    - Si hay ambos            → muestra ambos paneles (como antes).
    """
    pflat = np.asarray(p_flat)
    data_pos = np.clip(pflat, 0, None).T  # (B, T)
    data_neg = -np.clip(pflat, None, 0).T  # (B, T) magnitud positiva

    T, B = pflat.shape[0], pflat.shape[1]
    timesteps = [f"$t_{{{i}}}$" for i in range(T)]
    buildings = [f"$B_{j + 1}$" for j in range(B)]

    vmax_pos = max(1, float(np.nanmax(data_pos))) if np.any(data_pos > 0) else 1.0
    vmax_neg = max(1, float(np.nanmax(data_neg))) if np.any(data_neg > 0) else 1.0

    only_pos = np.any(data_pos > 0) and not np.any(data_neg > 0)
    only_neg = np.any(data_neg > 0) and not np.any(data_pos > 0)

    def _annotate(ax, data, cmap, vmax, sign):
        # sign: '+' para excedentes, '-' para déficits
        for t in range(T):
            for b in range(B):
                val = data[b, t]
                if val > 0:
                    rgba = cmap(val / vmax)
                    _text_contrast(ax, t, b, f"{sign}{int(val)}", rgba)

    if only_pos or only_neg:
        # Un único panel
        fig, ax = plt.subplots(1, 1, figsize=(12, 4.0))
        if only_pos:
            cmap = plt.get_cmap("Blues")
            im = ax.imshow(data_pos, aspect="auto", vmin=0, vmax=vmax_pos, cmap=cmap)
            _annotate(ax, data_pos, cmap, vmax_pos, "+")
        else:
            cmap = plt.get_cmap("Reds")
            im = ax.imshow(data_neg, aspect="auto", vmin=0, vmax=vmax_neg, cmap=cmap)
            _annotate(ax, data_neg, cmap, vmax_neg, "-")

        ax.set_xticks(range(T));
        ax.set_xticklabels(timesteps)
        ax.set_yticks(range(B));
        ax.set_yticklabels(buildings)
        ax.set_xlabel("Time step", fontsize=FONT_LABEL)

        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label("[kWh]", fontsize=FONT_LABEL)
        style_colorbar(cbar)

        out_path = _SAVE_DIR(fname)
        _ensure_parent_dir(out_path)
        apply_paper_style(fig, ax)
        plt.savefig(out_path.with_suffix(".pdf"), dpi=400, bbox_inches="tight")
        plt.close()
        return

    # Caso mixto: dos paneles como antes
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)

    # ── Panel superior: excedentes
    cmap_pos = plt.get_cmap("Blues")
    im1 = axes[0].imshow(data_pos, aspect="auto", vmin=0, vmax=vmax_pos, cmap=cmap_pos)
    axes[0].set_yticks(range(B));
    axes[0].set_yticklabels(buildings)
    _annotate(axes[0], data_pos, cmap_pos, vmax_pos, "+")

    cbar1 = plt.colorbar(im1, ax=axes[0])
    cbar1.set_label("[kWh]", fontsize=FONT_LABEL)
    style_colorbar(cbar1)

    # ── Panel inferior: déficits
    cmap_neg = plt.get_cmap("Reds")
    im2 = axes[1].imshow(data_neg, aspect="auto", vmin=0, vmax=vmax_neg, cmap=cmap_neg)
    axes[1].set_xticks(range(T));
    axes[1].set_xticklabels(timesteps)
    axes[1].set_yticks(range(B));
    axes[1].set_yticklabels(buildings)
    axes[1].set_xlabel("Time step", fontsize=FONT_LABEL)
    _annotate(axes[1], data_neg, cmap_neg, vmax_neg, "-")

    cbar2 = plt.colorbar(im2, ax=axes[1])
    cbar2.set_label("[kWh]", fontsize=FONT_LABEL)
    style_colorbar(cbar2)

    out_path = _SAVE_DIR(fname)
    _ensure_parent_dir(out_path)
    apply_paper_style(fig, axes)
    plt.savefig(out_path.with_suffix(".pdf"), dpi=400, bbox_inches="tight")
    plt.close()


def _Eplus_Eminus_row(p_row):
    p = np.asarray(p_row)
    eplus = np.sum(np.clip(p, 0, None))
    eminus = np.sum(np.clip(-p, 0, None))
    return float(eplus), float(eminus)

def plot_pflat_aggregates(p_flat, fname="Results/Scenario_pflat_aggregates.png"):
    """
    Barras agregadas por timestep: E_t^+ (positivo) y E_t^- (negativo).
    - Etiquetas LaTeX t_0, t_1, ...
    - Leyenda fuera (abajo), sin solape
    """
    pflat = np.asarray(p_flat)
    T = pflat.shape[0]

    eplus, eminus = [], []
    for t in range(T):
        ep, em = _Eplus_Eminus_row(pflat[t])
        eplus.append(ep); eminus.append(em)

    x = np.arange(T)
    fig, ax = plt.subplots(figsize=(12, 3.8))

    # Barras: positivos arriba / negativos abajo
    ax.bar(x, eplus, width=0.6, label=r"$E_t^{+}$")
    ax.bar(x, [-v for v in eminus], width=0.6, label=r"$E_t^{-}$")

    # Eje X con t_i en LaTeX
    ax.set_xticks(x)
    ax.set_xticklabels([fr"$t_{{{i}}}$" for i in range(T)])

    # Ejes y tamaños
    ax.set_xlabel("Time step", fontsize=FONT_LABEL)
    ax.set_ylabel("Energy [kWh]", fontsize=FONT_LABEL)
    ax.tick_params(axis="both", which="major", labelsize=FONT_TICKS)

    # Línea base y rejilla suave
    ax.axhline(0, lw=1.0, color="0.25")
    ax.grid(axis="y", alpha=0.25)

    # Leyenda fuera (abajo), sin marco
    leg = ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.28),
        ncol=2,
        frameon=False,
        fontsize=FONT_LEGEND + 2,
        handlelength=2.0,
        handletextpad=0.6,
        columnspacing=1.2,
    )

    # Ajustes de márgenes: deja sitio para la leyenda inferior
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.28)

    out_path = _SAVE_DIR(fname)
    _ensure_parent_dir(out_path)

    # ── Guardar PNG y PDF
    # plt.savefig(out_path, dpi=400, bbox_inches="tight")
    plt.savefig(out_path.with_suffix(".pdf"), dpi=400, bbox_inches="tight")

    plt.close()

# ---------------------------------------------------------------------------
# Tariffs c_t / r_t + spread
# ---------------------------------------------------------------------------
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

def plot_tariffs(ct, rt, fname="Results/Scenario_SF_tariffs.png"):
    """
    Dibuja c_t (compra) y r_t (venta) y sombrea el spread Δ_t = c_t - r_t.
    Sin títulos; leyenda grande y clara; figura ancha para LaTeX.
    """
    ct = np.asarray(ct, dtype=float)
    rt = np.asarray(rt, dtype=float)
    T = len(ct)
    x = np.arange(T)
    timesteps = [f"$t_{{{i}}}$" for i in range(T)]

    fig, ax = plt.subplots(figsize=(12, 3.8))
    ln_buy,  = ax.plot(x, ct, marker="o", markersize=6, linewidth=2.5)
    ln_sell, = ax.plot(x, rt, marker="o", markersize=6, linewidth=2.5)
    ax.fill_between(x, rt, ct, where=(ct > rt), alpha=0.15, step="mid", label="_nolegend_")

    ax.set_xticks(x); ax.set_xticklabels(timesteps)
    ax.set_xlabel("Time step", fontsize=FONT_LABEL)
    ax.set_ylabel("Tariff [€/MWh]", fontsize=FONT_LABEL)
    ax.grid(alpha=0.25)
    ax.tick_params(axis="both", which="major", labelsize=FONT_TICKS)

    color_buy  = ln_buy.get_color()
    color_sell = ln_sell.get_color()
    handles = [
        Line2D([0], [0], color=color_buy,  marker="o", linewidth=2.5, label=r"$c_t$ (buy)"),
        Line2D([0], [0], color=color_sell, marker="o", linewidth=2.5, label=r"$r_t$ (sell)"),
        Patch(facecolor=color_buy, alpha=0.15, edgecolor="none", label=r"Spread $\Delta_t=c_t-r_t$"),
    ]
    # ── Leyenda más grande y más clara
    leg = ax.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.30),
        ncol=3,
        frameon=False,
        fontsize=FONT_LEGEND + 2,
        handlelength=2.5,
        handletextpad=0.8,
        columnspacing=1.5,
    )

    # style_legend(leg)
    fig.subplots_adjust(bottom=0.38)

    out_path = _SAVE_DIR(fname)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    apply_paper_style(fig, ax)

    # Guardar en PNG
    # plt.savefig(out_path, dpi=400, bbox_inches="tight")

    # Guardar también en PDF
    plt.savefig(out_path.with_suffix(".pdf"), dpi=400, bbox_inches="tight")

    plt.close()

# ---------------------------------------------------------------------------
# Timeline: flags batería + grid in/out
# ---------------------------------------------------------------------------
def _solmap_from_binary(all_vars, binary_solution):
    return {name: int(bit) for name, bit in zip(all_vars, binary_solution)}

def _decode_grid_amount(sol, direction, t, max_bits=4):
    return sum(2**k for k in range(max_bits) if sol.get(f"grid_{direction}_{t}_{k}", 0) == 1)

def _compute_soc(charge_flags, discharge_flags, soc0, step):
    soc = [soc0]; deltas = []
    for c, d in zip(charge_flags, discharge_flags):
        delta = step*(c - d); deltas.append(delta); soc.append(soc[-1] + delta)
    return np.array(soc), np.array(deltas)

def _auto_text_color(rgb):
    r, g, b, *_ = rgb + (1.0,); L = 0.299*r + 0.587*g + 0.114*b
    return "black" if L > 0.6 else "white"

def plot_activation_timeline_v3(all_vars, binary_solution,
                                T=5, max_bits=4, soc0=5, soc_step=5,
                                title="Battery action and grid exchanges",
                                fname="Results/best_solution_timeline.png"):
    """
    Superior: niveles (discharge/idle/charge) + SoC (eje derecho).
    Inferior: barras g_in/g_out. Sin títulos; tipografías grandes.
    """
    sol = _solmap_from_binary(all_vars, binary_solution)
    charge     = [sol.get(f"charge_flag_{t}", 0) for t in range(T)]
    discharge  = [sol.get(f"discharge_flag_{t}", 0) for t in range(T)]
    g_in       = [_decode_grid_amount(sol, "in",  t, max_bits) for t in range(T)]
    g_out      = [_decode_grid_amount(sol, "out", t, max_bits) for t in range(T)]
    soc_edge, _  = _compute_soc(charge, discharge, soc0, soc_step)
    soc_pre, soc_post = soc_edge[:-1], soc_edge[1:]

    x = np.arange(T)
    ts = [f"$t_{{{i}}}$" for i in range(T)]
    grid_vline_color = (0.85, 0.85, 0.85, 1.0)

    fig, axes = plt.subplots(2, 1, figsize=(12, 6.0), sharex=True)
    fig.subplots_adjust(hspace=0.50)

    # ── Panel superior
    ax1 = axes[0]
    y = np.zeros(T)
    y[np.array(discharge) == 1] = -1
    y[np.array(charge) == 1] = +1

    # líneas verticales detrás
    for i in range(T):
        ax1.axvline(i, color=grid_vline_color, lw=0.6, zorder=0)

    ax1.set_yticks([-1, 0, 1]);
    ax1.set_yticklabels(["discharge", "idle", "charge"])
    ax1.set_ylim(-1.8, 1.8)
    ax1.grid(alpha=0.25, axis="y", zorder=0)  # grid al fondo
    ax1.tick_params(axis="both", which="major", labelsize=FONT_TICKS)

    # cuadrados por ENCIMA y sin borde
    ax1.scatter(x, y, s=220, marker="s", edgecolors="none", zorder=3)

    # Etiquetas ±soc_step
    LABEL_DY = 0
    LABEL_DX = 20
    for i in range(T):
        if charge[i] == 1:
            ax1.annotate(
                f"+{soc_step}", xy=(i, 1),
                xytext=(LABEL_DX, LABEL_DY), textcoords="offset points",
                ha="center", va="center",
                color="tab:green", fontsize=FONT_ANN, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.9),
                zorder=6
            )
        elif discharge[i] == 1:
            ax1.annotate(
                f"-{soc_step}", xy=(i, -1),
                xytext=(LABEL_DX, LABEL_DY), textcoords="offset points",
                ha="center", va="center",
                color="tab:red", fontsize=FONT_ANN, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.9),
                zorder=6
            )

    ax1r = ax1.twinx()
    ax1r.plot([-0.5, 0.0], [soc_pre[0], soc_pre[0]], color="0.45", lw=2)
    for t in range(T):
        if soc_pre[t] != soc_post[t]:
            ax1r.vlines(t, soc_pre[t], soc_post[t], colors="0.45", lw=2)
        ax1r.plot([t, t + 1], [soc_post[t], soc_post[t]], color="0.45", lw=2)
    ax1r.set_ylabel("SoC [units]", fontsize=FONT_LABEL, color="0.35")
    soc_min, soc_max = float(np.min(soc_edge)), float(np.max(soc_edge))
    margin = max(1.0, 0.06 * (soc_max - soc_min + 1.0))
    ax1r.set_ylim(soc_min - margin, soc_max + margin)
    ax1r.tick_params(axis='y', colors="0.35", labelsize=FONT_TICKS)

    # ── Panel inferior
    ax2 = axes[1]
    # Línea de referencia en 0, pero detrás de las barras
    ax2.axhline(0, lw=0.8, color="0.25", zorder=1)
    # Barras: se dibujan con zorder más alto
    bars_in = ax2.bar(x, g_in, width=0.6, label=r"$g^{\mathrm{in}}_t$", zorder=3)
    bars_out = ax2.bar(x, -np.array(g_out), width=0.6, label=r"$g^{\mathrm{out}}_t$", zorder=3)
    ax2.set_xticks(x); ax2.set_xticklabels(ts)
    ax2.set_xlabel("Time step", fontsize=FONT_LABEL); ax2.set_ylabel("Units (binary weights)", fontsize=FONT_LABEL)
    ax2.grid(alpha=0.25, axis="y")
    ax2.tick_params(axis="both", which="major", labelsize=FONT_TICKS)
    for i in range(T):
        ax2.axvline(i, color=grid_vline_color, lw=0.6)

    # etiquetas dentro de las barras
    for i, b in enumerate(bars_in):
        val = g_in[i]
        if val != 0:
            fc = b.get_facecolor()
            ax2.text(b.get_x() + b.get_width()/2, b.get_height()*0.5,
                     f"{val}", ha="center", va="center",
                     color=_auto_text_color(fc), fontsize=FONT_ANN, fontweight="bold")
    for i, b in enumerate(bars_out):
        val = g_out[i]
        if val != 0:
            fc = b.get_facecolor()
            ax2.text(b.get_x() + b.get_width()/2, (-val)*0.5,
                     f"{val}", ha="center", va="center",
                     color=_auto_text_color(fc), fontsize=FONT_ANN, fontweight="bold")

    leg = ax2.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.28),
        ncol=2,
        frameon=False,
        fontsize=FONT_LEGEND + 4,   # ← más grande que el global
        handlelength=2.2,
        handletextpad=0.6,
        columnspacing=1.2,
        )
    # style_legend(leg)

    ax1.set_xlim(-0.5, T - 0.5)

    out = _SAVE_DIR(fname); out.parent.mkdir(parents=True, exist_ok=True)
    apply_paper_style(fig, axes)

    # Guardar en PNG
    # plt.savefig(out, dpi=400, bbox_inches="tight")

    # Guardar también en PDF
    plt.savefig(out.with_suffix(".pdf"), dpi=400, bbox_inches="tight")

    plt.close()

# ─────────────────────────────────────────────────────────────────────────────
# Bit activations → acciones compactas + chequeo de equilibrio del MG
# ─────────────────────────────────────────────────────────────────────────────
# ---------------------------------------------------------------------------
# Bits compactos + chequeo de equilibrio del MG
# ---------------------------------------------------------------------------
from matplotlib.patches import Rectangle
from matplotlib.patheffects import withStroke

def _map_solution_simple(all_vars, binary_solution):
    return {n: int(b) for n, b in zip(all_vars, binary_solution)}

def _decode_amount(sol, direction, t, max_bits=4):
    return sum(2**k for k in range(max_bits) if sol.get(f"grid_{direction}_{t}_{k}", 0) == 1)

def _aggregate_pf(p_flat):
    a = np.asarray(p_flat)
    Eplus  = (a.clip(min=0)).sum(axis=1)
    Eminus = (-a.clip(max=0)).sum(axis=1)
    return Eplus, Eminus

def _signed_tile_color_top(v):
    if v > 0:  return (200/255, 169/255, 126/255, 1.0)
    if v < 0:  return (184/255, 165/255, 155/255, 1.0)
    return (217/255, 210/255, 205/255, 1.0)

def plot_bit_activations_equilibrium(p_flat, all_vars, binary_solution,
                                     soc_step=5, T=None, max_bits=4,
                                     lang="en",
                                     fname="Results/Scenario_SF_bits_compact.png",
                                     save_pdf=False):
    """
    Visualización compacta del equilibrio energético:
    Fila superior: balance inicial. Filas intermedias: acciones. Fila inferior: balance final.
    Sin numeración en el eje Y. Texto y números ampliados.
    """
    sol = _map_solution_simple(all_vars, binary_solution)
    if T is None:
        T = max(
            max(int(k.split("_")[-1]) for k in sol if k.startswith("charge_flag_")) if any(k.startswith("charge_flag_") for k in sol) else 0,
            max(int(k.split("_")[-1]) for k in sol if k.startswith("discharge_flag_")) if any(k.startswith("discharge_flag_") for k in sol) else 0,
            4,
        ) + 1

    charge_flags    = [sol.get(f"charge_flag_{t}", 0) for t in range(T)]
    discharge_flags = [sol.get(f"discharge_flag_{t}", 0) for t in range(T)]
    charge_vals     = [soc_step if f==1 else 0 for f in charge_flags]
    discharge_vals  = [-soc_step if f==1 else 0 for f in discharge_flags]
    purchase        = [_decode_amount(sol, "in",  t, max_bits)  for t in range(T)]
    sale            = [_decode_amount(sol, "out", t, max_bits)  for t in range(T)]

    Eplus, Eminus = _aggregate_pf(p_flat)
    net_initial   = Eplus - Eminus
    residual = (Eplus + np.array(purchase) + (-np.array(discharge_vals))) - (Eminus + np.array(sale) + np.array(charge_vals))

    if lang == "es":
        row_names_top = ["Estado MG (antes de actuar)"]
        row_names = ["Carga batería", "Descarga batería", "Compra a red", "Venta a red", "Balance final"]
        xlab = "Paso temporal"; unit = "unid."
    else:
        row_names_top = ["Initial MG balance (pre-ops)"]
        row_names = ["Battery charge", "Battery discharge", "Grid purchase", "Grid sale", "Final balance (after ops)"]
        xlab = "Time step"; unit = "units"

    rows_actions = [
        (row_names[0], charge_vals,    (0.70, 0.89, 0.73, 1.0)),
        (row_names[1], discharge_vals, (1.00, 0.80, 0.80, 1.0)),
        (row_names[2], purchase,       (0.80, 0.86, 1.00, 1.0)),
        (row_names[3], sale,           (1.00, 0.88, 0.73, 1.0)),
    ]
    n_rows = 1 + len(rows_actions) + 1

    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.set_xlim(0, T)
    ax.set_ylim(0, n_rows)
    ax.invert_yaxis()

    # Ejes limpios
    ax.set_xlabel(xlab, fontsize=FONT_LABEL)
    ax.set_xticks(np.arange(T) + 0.5)
    ax.set_xticklabels([f"$t_{{{i}}}$" for i in range(T)], fontsize=FONT_TICKS)
    ax.tick_params(axis="x", which="major", labelsize=FONT_TICKS)
    ax.set_yticks([])     # ← elimina la numeración 0, 1, 2, ...
    ax.set_ylabel("")     # ← limpia el espacio lateral

    edge = (0.85, 0.85, 0.85, 1.0)
    for xx in range(T+1):
        ax.axvline(xx, color=edge, lw=0.6)
    for yy in range(n_rows+1):
        ax.axhline(yy, color=edge, lw=0.6)
    ax.axhline(1, color="black", lw=1.3)
    ax.axhline(n_rows - 1, color="black", lw=1.3)

    # ── Fila superior
    y0 = 0
    ax.text(-0.05, y0+0.5, row_names_top[0], ha="right", va="center",
            fontsize=FONT_LABEL, fontweight="bold")
    for t in range(T):
        val = float(net_initial[t])
        rect = Rectangle((t, y0), 1, 1, facecolor=_signed_tile_color_top(val), edgecolor=edge, linewidth=0.6)
        ax.add_patch(rect)
        txt = f"+{int(val)}" if val > 0 else (f"{int(val)}" if val < 0 else "0")
        ta = ax.text(t+0.5, y0+0.5, txt, ha="center", va="center",
                     fontsize=FONT_ANN + 2, color="0.25")
        ta.set_path_effects([withStroke(linewidth=2, foreground="white")])

    # ── Acciones intermedias
    for ridx, (name, vals, color) in enumerate(rows_actions, start=1):
        ax.text(-0.05, ridx+0.5, name, ha="right", va="center", fontsize=FONT_LABEL)
        for t in range(T):
            rect = Rectangle((t, ridx), 1, 1,
                             facecolor=(color if vals[t] != 0 else (1,1,1,1)),
                             edgecolor=edge, linewidth=0.6)
            ax.add_patch(rect)
            v = vals[t]
            txt = f"{v}" if v != 0 else "0"
            ta = ax.text(t+0.5, ridx+0.5, txt, ha="center", va="center",
                         fontsize=FONT_ANN + 2,
                         color=("tab:green" if (name==row_names[0] and v!=0) else
                                "tab:red"   if (name==row_names[1] and v!=0) else
                                "0.25"))
            ta.set_path_effects([withStroke(linewidth=2, foreground="white")])

    # ── Fila inferior
    yb = n_rows - 1
    ax.text(-0.05, yb+0.5, row_names[4], ha="right", va="center",
            fontsize=FONT_LABEL, fontweight="bold")
    for t in range(T):
        rect = Rectangle((t, yb), 1, 1, facecolor=(1,1,1,1), edgecolor=edge, linewidth=0.6)
        ax.add_patch(rect)
        res = float(residual[t])
        if abs(res) < 1e-9:
            ax.text(t+0.5, yb+0.5, "✓", ha="center", va="center",
                    fontsize=FONT_LABEL + 2, color="seagreen", fontweight="bold")
        else:
            ax.text(t+0.5, yb+0.5, f"{res:.1f}", ha="center", va="center",
                    fontsize=FONT_ANN + 2, color="crimson")

    # Leyenda fuera, con más margen inferior
    handles = [
        Patch(facecolor=rows_actions[0][2], edgecolor='none', label=(row_names[0] + f" (+{soc_step} {unit})")),
        Patch(facecolor=rows_actions[1][2], edgecolor='none', label=(row_names[1] + f" (-{soc_step} {unit})")),
        Patch(facecolor=rows_actions[2][2], edgecolor='none', label=row_names[2]),
        Patch(facecolor=rows_actions[3][2], edgecolor='none', label=row_names[3]),
        Patch(facecolor=(1,1,1,1), edgecolor=edge, label=row_names[4]),
    ]
    leg = ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.28),
                    ncol=3, frameon=False, fontsize=FONT_LEGEND)
    style_legend(leg)

    # Márgenes y guardado
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.34)

    out = _SAVE_DIR(fname)
    out.parent.mkdir(parents=True, exist_ok=True)

    # PNG
    # plt.savefig(out, dpi=400, bbox_inches="tight")
    # PDF (siempre)
    plt.savefig(out.with_suffix(".pdf"), dpi=400, bbox_inches="tight")

    plt.close()

# ─────────────────────────────────────────────────────────────────────────────
# Ejecución directa: python plot_quantum.py
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    scenario = prepare_input_scenarios(["S-F - Caso límite de variables"])
    scenario = scenario[0] if isinstance(scenario, list) else scenario
    p_flat = scenario["p_flat"]
    grid_cost = scenario["grid_cost"]
    sell_price = scenario["sell_price"]
    initial_charge = scenario["initial_charge"]
    ref_sol = scenario["reference_solution_sim"]
    soc = scenario["initial_charge"]

    set_paper_fonts(label=18, ticks=18, legend=15)  # prueba tamaños

    plot_tariffs(grid_cost, sell_price, fname="Results/tariffs.png")

    # Paneles separados: solo excedentes / solo déficits
    # plot_pflat_split_panels(
    #     p_flat,
    #     fname="Results/split.png",
    # )

    plot_pflat_split_panels_1(
        p_flat,
        fname="Results/split.png",
    )

    plot_pflat_aggregates(
        p_flat,
        fname="Results/aggregates.png"
    )

    # charged
    # all_vars = ['charge_flag_0', 'charge_flag_1', 'charge_flag_2', 'charge_flag_3', 'charge_flag_4', 'discharge_flag_0',
    #             'discharge_flag_1', 'discharge_flag_2', 'discharge_flag_3', 'discharge_flag_4', 'grid_in_0_0',
    #             'grid_in_0_1', 'grid_in_0_2', 'grid_in_1_0', 'grid_in_1_1', 'grid_in_1_2', 'grid_in_2_0', 'grid_in_2_1',
    #             'grid_in_2_2', 'grid_in_4_0', 'grid_in_4_1', 'grid_in_4_2', 'grid_out_0_0', 'grid_out_0_1',
    #             'grid_out_0_2', 'grid_out_0_3', 'grid_out_1_0', 'grid_out_1_1', 'grid_out_1_2', 'grid_out_1_3',
    #             'grid_out_2_0', 'grid_out_2_1', 'grid_out_2_2', 'grid_out_2_3', 'grid_out_3_0', 'grid_out_3_1',
    #             'grid_out_3_2', 'grid_out_3_3', 'grid_out_4_0', 'grid_out_4_1', 'grid_out_4_2', 'grid_out_4_3']
    # best_sol = [0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0,
    #             1, 0, 0, 1, 0, 0, 0]

    # discharged
    # all_vars = ['charge_flag_0', 'charge_flag_1', 'charge_flag_2', 'charge_flag_3', 'charge_flag_4', 'discharge_flag_0',
    #             'discharge_flag_1', 'discharge_flag_2', 'discharge_flag_3', 'discharge_flag_4', 'grid_in_0_0',
    #             'grid_in_0_1', 'grid_in_0_2', 'grid_in_1_0', 'grid_in_1_1', 'grid_in_1_2', 'grid_in_2_0', 'grid_in_2_1',
    #             'grid_in_2_2', 'grid_in_4_0', 'grid_in_4_1', 'grid_in_4_2', 'grid_out_0_0', 'grid_out_0_1',
    #             'grid_out_0_2', 'grid_out_0_3', 'grid_out_1_0', 'grid_out_1_1', 'grid_out_1_2', 'grid_out_1_3',
    #             'grid_out_2_0', 'grid_out_2_1', 'grid_out_2_2', 'grid_out_2_3', 'grid_out_3_0', 'grid_out_3_1',
    #             'grid_out_3_2', 'grid_out_3_3', 'grid_out_4_0', 'grid_out_4_1', 'grid_out_4_2', 'grid_out_4_3']
    #
    # best_sol = ref_sol

    # 12h
    # all_vars = ['charge_flag_0', 'charge_flag_1', 'charge_flag_10', 'charge_flag_11', 'charge_flag_2', 'charge_flag_3',
    #             'charge_flag_4', 'charge_flag_5', 'charge_flag_6', 'charge_flag_7', 'charge_flag_8', 'charge_flag_9',
    #             'discharge_flag_0', 'discharge_flag_1', 'discharge_flag_10', 'discharge_flag_11', 'discharge_flag_2',
    #             'discharge_flag_3', 'discharge_flag_4', 'discharge_flag_5', 'discharge_flag_6', 'discharge_flag_7',
    #             'discharge_flag_8', 'discharge_flag_9', 'grid_in_2_0', 'grid_in_2_1', 'grid_in_2_2', 'grid_in_2_3',
    #             'grid_in_3_0', 'grid_in_3_1', 'grid_in_3_2', 'grid_in_3_3', 'grid_in_3_4', 'grid_in_6_0', 'grid_in_6_1',
    #             'grid_in_6_2', 'grid_in_9_0', 'grid_in_9_1', 'grid_in_9_2', 'grid_in_9_3', 'grid_out_0_0',
    #             'grid_out_0_1', 'grid_out_0_2', 'grid_out_0_3', 'grid_out_10_0', 'grid_out_10_1', 'grid_out_10_2',
    #             'grid_out_10_3', 'grid_out_11_0', 'grid_out_11_1', 'grid_out_11_2', 'grid_out_11_3', 'grid_out_1_0',
    #             'grid_out_1_1', 'grid_out_1_2', 'grid_out_1_3', 'grid_out_2_0', 'grid_out_2_1', 'grid_out_2_2',
    #             'grid_out_2_3', 'grid_out_3_0', 'grid_out_3_1', 'grid_out_3_2', 'grid_out_3_3', 'grid_out_4_0',
    #             'grid_out_4_1', 'grid_out_4_2', 'grid_out_4_3', 'grid_out_5_0', 'grid_out_5_1', 'grid_out_5_2',
    #             'grid_out_5_3', 'grid_out_6_0', 'grid_out_6_1', 'grid_out_6_2', 'grid_out_6_3', 'grid_out_7_0',
    #             'grid_out_7_1', 'grid_out_7_2', 'grid_out_7_3', 'grid_out_8_0', 'grid_out_8_1', 'grid_out_8_2',
    #             'grid_out_8_3', 'grid_out_9_0', 'grid_out_9_1', 'grid_out_9_2', 'grid_out_9_3']
    #
    # best_sol = [1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 0,
    #  1, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0,
    #  0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]

    # full-surplus
    # all_vars = ['charge_flag_0', 'charge_flag_1', 'charge_flag_2', 'discharge_flag_0', 'discharge_flag_1',
    #             'discharge_flag_2', 'grid_out_0_0', 'grid_out_0_1', 'grid_out_0_2', 'grid_out_0_3', 'grid_out_1_0',
    #             'grid_out_1_1', 'grid_out_1_2', 'grid_out_1_3', 'grid_out_2_0', 'grid_out_2_1', 'grid_out_2_2',
    #             'grid_out_2_3']
    #
    # best_sol = ref_sol

    # full-deficit
    # all_vars = ['charge_flag_0', 'charge_flag_1', 'charge_flag_2', 'discharge_flag_0', 'discharge_flag_1',
    #             'discharge_flag_2', 'grid_in_0_0', 'grid_in_0_1', 'grid_in_0_2', 'grid_in_0_3', 'grid_in_1_0',
    #             'grid_in_1_1', 'grid_in_1_2', 'grid_in_1_3', 'grid_in_2_0', 'grid_in_2_1', 'grid_in_2_2', 'grid_in_2_3',
    #             'grid_out_0_0', 'grid_out_0_1', 'grid_out_0_2', 'grid_out_0_3', 'grid_out_1_0', 'grid_out_1_1',
    #             'grid_out_1_2', 'grid_out_1_3', 'grid_out_2_0', 'grid_out_2_1', 'grid_out_2_2', 'grid_out_2_3']
    #
    # best_sol = ref_sol

    # defict-surplus
    all_vars = ['charge_flag_0', 'charge_flag_1', 'charge_flag_2', 'charge_flag_3', 'charge_flag_4', 'discharge_flag_0',
                'discharge_flag_1', 'discharge_flag_2', 'discharge_flag_3', 'discharge_flag_4', 'grid_in_1_0',
                'grid_in_1_1', 'grid_in_1_2', 'grid_in_3_0', 'grid_in_3_1', 'grid_in_3_2', 'grid_in_3_3',
                'grid_out_0_0', 'grid_out_0_1', 'grid_out_0_2', 'grid_out_0_3', 'grid_out_1_0', 'grid_out_1_1',
                'grid_out_1_2', 'grid_out_1_3', 'grid_out_2_0', 'grid_out_2_1', 'grid_out_2_2', 'grid_out_2_3',
                'grid_out_3_0', 'grid_out_3_1', 'grid_out_3_2', 'grid_out_3_3', 'grid_out_4_0', 'grid_out_4_1',
                'grid_out_4_2', 'grid_out_4_3']

    best_sol = ref_sol

    # Ejemplo dentro de tu if __name__ == "__main__":
    plot_activation_timeline_v3(
        all_vars, best_sol,
        T=len(p_flat), max_bits=4,
        soc0=soc, soc_step=5,
        fname="Results/timeline.png"
    )

    plot_bit_activations_equilibrium(
        p_flat=p_flat,
        all_vars=all_vars,
        binary_solution=best_sol,
        soc_step=5,
        T=len(p_flat), max_bits=4,
        lang="en",  # o "es"
        fname="Results/graph.png",
        save_pdf=False
    )

