import numpy as np
from functools import reduce
import operator
from pyqubo import Binary, Constraint

ZERO = 0 * Binary("zero_dummy")

def compute_dynamic_beta(grid_cost, sell_price):
    """
    Computes a dynamic beta value for each timestep to reflect the relative
    importance of grid purchase cost versus grid selling price. This beta is used
    to construct a blended cost for adjusting the penalty weight of battery evolution
    constraints in a QUBO energy optimization model.

    The idea is to favor:
        - Low beta when selling energy is more profitable than buying (i.e., encourage charging the battery for future selling).
        - High beta when buying energy is expensive relative to selling (i.e., discourage charging and prioritize covering deficits).
        - A neutral beta of 0.5 if both values are zero (no economic signal).

    Args:
        grid_cost (list[float]): Cost of purchasing energy from the grid at each timestep.
        sell_price (list[float]): Price of selling energy to the grid at each timestep.

    Returns:
        list[float]: List of beta values (one per timestep), each between 0 and 1.
    """
    T = len(grid_cost)
    betas = []

    for t in range(T):
        g = grid_cost[t]
        s = sell_price[t]

        # Avoid division by zero when both grid cost and sell price are zero
        if g + s == 0:
            beta_t = 0.5
        else:
            # The higher the selling price relative to the buying cost, the lower the beta
            beta_t = g / (g + s)

        betas.append(beta_t)

    return betas


def calculate_penalty_weights_per_timestep(p_flat, grid_cost, sell_price, grid_capacity, battery_cost,
                                           battery_step_size, beta):
    """
    Dynamically computes Lagrange multipliers (penalty weights) per timestep based on economic conditions.

    This function supports two modes for the 'beta' parameter:
        - A single float (constant beta across all timesteps).
        - A list of float values, one per timestep (dynamic beta).

    In special cases where all buildings have surplus energy at a timestep,
    beta is overridden to 0.2 to prioritize selling or storing energy.

    Args:
        p_flat (list[list[float]]): Matrix of net energy per building per timestep.
        grid_cost (list[float]): List of grid energy purchase costs per timestep.
        sell_price (list[float]): List of grid energy sell prices per timestep.
        grid_capacity (int): Maximum sellable energy per timestep to the grid.
        battery_cost (float): Cost per unit of battery energy transfer.
        battery_step_size (float): Max charge/discharge rate of the battery.
        beta (float or list[float]): Importance weighting for grid_cost vs. sell_price
                                     in blended cost calculation.

    Returns:
        dict: Dictionary containing lists of penalty weights for each constraint type by timestep.
    """
    T = len(grid_cost)

    weights = {
        "energy_balance": [],
        "use_excess": [],
        "force_deficit": [],
        "battery_flags": [],
        "battery_evolution": []
    }

    for t in range(T):
        # Use timestep-specific beta if a list is provided
        beta_t = beta[t] if isinstance(beta, list) else beta

        # Override beta if all values in p_flat[t] indicate surplus
        if all(p > 0 for p in p_flat[t]):
            beta_t = 0.2  # Prioritize selling energy

        max_gain_t = sell_price[t] * grid_capacity
        blended_cost = beta_t * grid_cost[t] + (1 - beta_t) * sell_price[t]

        # weights["energy_balance"].append(5 * max_gain_t)
        weights["energy_balance"].append(1e3 + max_gain_t)
        weights["use_excess"].append(10 * (1e3 + max_gain_t))
        weights["force_deficit"].append(10 * (1e3 + max_gain_t))
        # weights["battery_flags"].append(10 * battery_cost * battery_step_size)
        weights["battery_flags"].append(1e6)
        # weights["battery_evolution"].append(0.01 * blended_cost * grid_capacity)
        c_min = min(grid_cost + sell_price)
        w_soc = c_min / battery_step_size / 4
        print(w_soc)
        weights["battery_evolution"].append(1.25)

    return weights


def create_energy_vars(p_flat, num_timesteps):
    """
    Creates binary variables for energy transfers within a microgrid (MG),
    ensuring that only the necessary binary variables are created for excess and deficits.

    Args:
        p_flat (list): Flattened matrix of energy surpluses and deficits per MG.
        num_timesteps (int): Number of time steps.

    Returns:
        dict: Dictionary of binary variables representing energy transfers in the MG.
    """
    energy_vars = {}

    for t in range(num_timesteps):
        print(t)
        total_excess = sum(p for p in p_flat[t] if p > 0)  # Total surplus energy
        deficit_buildings = [(i, abs(p)) for i, p in enumerate(p_flat[t]) if p < 0]  # Buildings with deficits
        print(deficit_buildings)

        if total_excess > 0:
            var = Binary(f"mg_excess_{t}")
            energy_vars[("excess", t)] = total_excess * var

        for i, deficit in deficit_buildings:
            print(i)
            print(f"{deficit} * B_{t}_{i}")
            var = Binary(f"B_{t}_{i}")
            energy_vars[("deficit", t, i)] = deficit * var

    return energy_vars


def create_grid_vars(p_flat, num_timesteps, grid_capacity):
    """
    Creates binary variables for grid energy exchange, allowing flexible purchase and sale decisions
    regardless of the net energy balance.

    This function generates:
    - Binary variables for energy purchases from the grid ('grid_in'), when there is a net deficit.
    - Binary variables for energy sales to the grid ('grid_out'), **always created** to allow future optimization.

    Args:
        p_flat (list): Matrix (flattened per timestep) of energy surpluses and deficits per building.
        num_timesteps (int): Number of time steps.
        grid_capacity (int): Maximum energy that can be sold to the grid per time step.

    Returns:
        dict: Dictionary of binary variables representing grid transactions.
    """
    grid_energy_vars = {}

    for t in range(num_timesteps):
        total_net_energy = sum(p_flat[t])
        max_possible_grid_in = abs(total_net_energy) if total_net_energy < 0 else grid_capacity
        num_bits_in = int(np.ceil(np.log2(max_possible_grid_in + 1)))
        num_bits_out = int(np.ceil(np.log2(grid_capacity + 1)))

        # Always create grid_out variables to allow optimization (e.g., battery arbitrage)
        grid_out_vars = [Binary(f"grid_out_{t}_{k}") for k in range(num_bits_out)]
        grid_energy_vars[("out", t)] = reduce(operator.add, [(2 ** k) * grid_out_vars[k] for k in range(num_bits_out)])

        # Only create grid_in if there's a real or potential need
        if total_net_energy < 0:
            grid_in_vars = [Binary(f"grid_in_{t}_{k}") for k in range(num_bits_in)]
            grid_energy_vars[("in", t)] = reduce(operator.add, [(2 ** k) * grid_in_vars[k] for k in range(num_bits_in)])

    return grid_energy_vars


def create_battery_vars(num_timesteps, battery_step_size):
    """
    Creates exactly two binary variables per timestep to control battery charge and discharge.

    This function models the battery using fixed-step charging/discharging (defined by `battery_step_size`),
    and prevents simultaneous charging and discharging by using separate binary flags.

    Args:
        num_timesteps (int): Number of time steps in the optimization horizon.
        battery_step_size (int): Fixed amount of energy to charge or discharge if the corresponding flag is activated.

    Returns:
        dict: Dictionary containing charge/discharge variables and their associated binary flags.
    """
    battery_vars = {}

    for t in range(num_timesteps):
        zc = Binary(f"charge_flag_{t}")
        zd = Binary(f"discharge_flag_{t}")

        battery_vars[("charge", t)] = battery_step_size * zc
        battery_vars[("discharge", t)] = battery_step_size * zd
        battery_vars[("z_charge", t)] = zc
        battery_vars[("z_discharge", t)] = zd

    return battery_vars


def create_battery_soc_vars(num_timesteps, initial_charge, battery_vars):
    """
    Computes symbolic expressions for battery state of charge (SOC) over time based on charge and discharge variables.

    Args:
        num_timesteps (int): Number of time steps.
        initial_charge (float): Initial battery charge level.
        battery_vars (dict): Dictionary of battery binary variables for charge/discharge.

    Returns:
        dict: Dictionary mapping timestep to symbolic SOC expression.
    """
    soc_vars = {}
    soc_expr = {}

    for t in range(num_timesteps):
        if t == 0:
            soc_expr[t] = initial_charge + battery_vars[("charge", 0)] - battery_vars[("discharge", 0)]
        else:
            soc_expr[t] = soc_expr[t - 1] + battery_vars[("charge", t)] - battery_vars[("discharge", t)]

        soc_vars[t] = soc_expr[t]  # ya no usamos Expression

    return soc_vars


def constraint_energy_balance(p_flat, num_timesteps, energy_vars, grid_energy_vars, battery_vars, penalty_weights):
    """
    Enforces the energy balance in the microgrid at every timestep.

    This constraint ensures that the sum of all incoming energy sources (local surplus, grid input,
    battery discharge) equals the total energy consumed (building deficits, grid export, battery charging)
    for each timestep. Any violation of this energy conservation law is penalized quadratically,
    with a time-dependent penalty weight.

    Args:
        p_flat (list): Matrix (flattened per timestep) of energy surpluses and deficits per building.
                       Each row represents the net energy profile of all buildings at a given timestep.
        num_timesteps (int): Total number of discrete time steps.
        energy_vars (dict): Dictionary of binary variables controlling surplus and deficit energy allocation.
        grid_energy_vars (dict): Dictionary of variables representing energy purchased from or sold to the grid.
        battery_vars (dict): Dictionary of variables related to battery charging and discharging.
        penalty_weights (dict): Dictionary of penalty weights (Lagrange multipliers) used to scale the
                                importance of each constraint type. This function uses
                                penalty_weights["energy_balance"][t] for timestep t.

    Returns:
        list: A list of PyQUBO constraints (one per timestep) that enforce the energy balance in the microgrid.
    """
    constraints = []
    for t in range(num_timesteps):
        w = penalty_weights["energy_balance"][t]

        terms = [
            energy_vars.get(("excess", t), ZERO),
            grid_energy_vars.get(("in", t), ZERO),
            battery_vars.get(("discharge", t), ZERO),

            # negative terms
            -sum(
                (energy_vars.get(("deficit", t, i), ZERO)
                 for i, p in enumerate(p_flat[t]) if p < 0),
                start=ZERO
            ),
            -grid_energy_vars.get(("out", t), ZERO),
            -battery_vars.get(("charge", t), ZERO)
        ]

        # build symbolic expression safely: ZERO + term1 + term2 + ...
        balance = sum(terms, start=ZERO)

        constraints.append(
            Constraint(w * balance ** 2, label=f"energy_balance_MG_{t}")
        )

    return constraints


def constraint_use_excess(p_flat, num_timesteps, energy_vars, penalty_weights):
    """
    Forces the total surplus energy (excess) to be used in each time step if it exists.

    This constraint ensures that, when there is excess energy in the microgrid, the corresponding
    binary variable (multiplied by the total excess) must be active and fully used.

    Args:
        p_flat (list): Matrix (flattened per timestep) of energy surpluses and deficits per building.
        num_timesteps (int): Number of time steps.
        energy_vars (dict): Dictionary of binary variables representing energy surplus usage.
        penalty_weights (dict): Dictionary containing penalty weights (Lagrange multipliers) for each
                                constraint type at each time step. This function uses
                                penalty_weights["use_excess"][t] to determine the penalty strength at time t.

    Returns:
        list: List of constraints enforcing that all surplus energy is used at each time step.
    """
    constraints = []
    for t in range(num_timesteps):
        weight = penalty_weights["use_excess"][t]
        total_excess = sum(p for p in p_flat[t] if p > 0)

        # Only apply constraint if there is actual excess to be used
        if total_excess > 0:
            excess_var = energy_vars.get(("excess", t), 0)
            constraint = (excess_var - total_excess) ** 2
            constraints.append(Constraint(weight * constraint, label=f"use_all_excess_t{t}"))
            # print(constraints[t])
    return constraints


def constraint_force_deficit(p_flat, num_timesteps, energy_vars, penalty_weights):
    """
    Forces that each building with energy deficit activates its corresponding binary variable.

    In this model, each building with a deficit has a single binary variable whose value is
    multiplied by the required energy. This constraint ensures that each of these variables is activated
    (i.e., set to 1), meaning the deficit must be satisfied.

    Args:
        p_flat (list): Matrix (flattened per timestep) of energy surpluses and deficits per building.
        num_timesteps (int): Number of time steps.
        energy_vars (dict): Dictionary of binary variables representing energy allocation to deficits.
        penalty_weights (dict): Dictionary containing penalty weights (Lagrange multipliers) for each
                                constraint type at each time step. This function uses
                                penalty_weights["use_excess"][t] to determine the penalty strength at time t.

    Returns:
        list: List of constraints enforcing that all deficits are covered at each time step.
    """
    constraints = []
    for t in range(num_timesteps):
        weight = penalty_weights["force_deficit"][t]
        for i, p in enumerate(p_flat[t]):
            if p < 0:
                # Each building with a deficit must have its binary variable activated (value = 1)
                var = energy_vars.get(("deficit", t, i), 0)
                constraint = (var - abs(p)) ** 2  # Enforce full use of the expected energy
                constraints.append(Constraint(weight * constraint, label=f"force_deficit_b{i}_t{t}"))

    return constraints

# def constraint_force_deficit(
#         p_flat, num_timesteps, energy_vars, penalty_weights,
#         mg_transmission_cost,               # ← nuevo argumento
#         safety_factor: float = 4.0):        # ← margen frente al beneficio de “no cubrir”
#     """
#     Para cada edificio con déficit obliga a que el bit de déficit se active
#     (quede exactamente el valor |p|).  El peso se calcula dinámicamente:
#
#         w_def = safety_factor · |mg_transmission_cost| / (2 · |p|)
#
#     De modo que el ahorro máximo por «liberar» esos |p| kWh siempre queda
#     dominado por la penalización.
#
#     Devuelve la lista de constraints (una por edificio deficitario y timestep).
#     """
#     constraints = []
#
#     # 1) coste absoluto de mandar 1 kWh a la MG (positivo)
#     c_tx = abs(mg_transmission_cost)
#
#     for t in range(num_timesteps):
#         for i, p in enumerate(p_flat[t]):
#             if p < 0:                                  # sólo los deficitarios
#                 deficit = abs(p)
#                 # peso mínimo que garantiza activarlo
#                 w_def = safety_factor * c_tx / (2 * deficit)
#
#                 # var = deficit * z   (z binaria ya creada en energy_vars)
#                 var = energy_vars.get(("deficit", i, t), ZERO)
#
#                 constraint = ((deficit - var) / deficit) ** 2 * (deficit ** 2)
#                 constraints.append(
#                     Constraint(w_def * constraint,
#                                label=f"force_deficit_b{i}_t{t}")
#                 )
#
#     return constraints

def constraint_battery_evolution(num_timesteps, soc_vars, battery_max, penalty_weights):
    constraints = []

    for t in range(num_timesteps):
        weight = penalty_weights["battery_evolution"][t]
        soc_t = soc_vars[t]

        # Penalizar si se supera la capacidad o se va por debajo de 0
        constraints.append(Constraint(weight * (soc_t - battery_max) ** 2, label=f"battery_max_limit_{t}"))
        constraints.append(Constraint(weight * (0 - soc_t) ** 2, label=f"battery_min_limit_{t}"))

    return constraints


def constraint_battery_direction_flags(num_timesteps, battery_vars, penalty_weights):
    """
    Penaliza la carga y descarga simultánea de la batería en el mismo timestep.

    Args:
        num_timesteps (int): Número de pasos temporales.
        battery_vars (dict): Variables binarias de carga y descarga.
        penalty_weights (dict): Dictionary containing penalty weights (Lagrange multipliers) for each
                                constraint type at each time step. This function uses
                                penalty_weights["use_excess"][t] to determine the penalty strength at time t.

    Returns:
        list: Lista de constraints.
    """
    constraints = []
    for t in range(num_timesteps):
        weight = penalty_weights["battery_flags"][t]
        zc = battery_vars[("z_charge", t)]
        zd = battery_vars[("z_discharge", t)]
        # Solo penaliza si ambas están activadas a la vez
        constraint_exp = weight * zc * zd
        constraints.append(Constraint(constraint_exp, label=f"no_simultaneous_charge_discharge_{t}"))
    return constraints


def compute_objective(energy_vars, grid_energy_vars, battery_vars, mg_transmission_cost, battery_cost, grid_cost_list,
                      sell_price_list, num_timesteps):
    """
    Computes the objective function for minimizing energy transfer costs across all timesteps with dynamic grid prices.

    Args:
        energy_vars (dict): Dictionary of energy transfer variables within the microgrid.
        grid_energy_vars (dict): Dictionary of energy exchange variables with the grid.
        battery_vars (dict): Dictionary of battery charge/discharge variables.
        mg_transmission_cost (float): Cost per unit of energy sent within the MG.
        battery_cost (float): Cost per unit of energy transferred to/from the battery.
        grid_cost_list (list): List of grid energy purchase costs per timestep.
        sell_price_list (list): List of grid energy selling prices per timestep.
        num_timesteps (int): Number of time steps in the problem.

    Returns:
        Expression: Objective function representing total transfer costs across time.
    """
    objective = 0

    # **Cost of energy transmission within the MG**
    for t in range(num_timesteps):
        if ("excess", t) in energy_vars:  # If there is excess energy at this timestep
            objective += mg_transmission_cost * energy_vars[("excess", t)]

    # **Cost of purchasing energy from the grid (dynamic price per timestep)**
    objective += sum(grid_cost_list[t] * grid_energy_vars.get(("in", t), 0) for t in range(num_timesteps))

    # **Revenue from selling energy to the grid (dynamic price per timestep)**
    objective -= sum(sell_price_list[t] * grid_energy_vars.get(("out", t), 0) for t in range(num_timesteps))

    # **Cost of charging/discharging the battery**
    objective += sum(
        battery_cost * (battery_vars.get(("charge", t), 0) + battery_vars.get(("discharge", t), 0))
        for t in range(num_timesteps)
    )

    # print(objective)
    # print("\n")
    return objective


def create_qubo_model(p_flat, time_steps, grid_cost, sell_price, initial_charge):
    """
    Creates the QUBO model with constraints for energy balance and battery limits.

    Returns:
        tuple: A QUBO in dictionary form and the offset value.
    """
    # Parameters of the optimization problem
    grid_capacity = 15
    battery_max = 10
    battery_step_size = 5
    initial_charge = initial_charge
    battery_cost = 1
    grid_cost = grid_cost
    sell_price = sell_price
    mg_transmission_cost = -0.5 * max(grid_cost)

    beta = compute_dynamic_beta(grid_cost, sell_price)
    penalty_weights = calculate_penalty_weights_per_timestep(p_flat, grid_cost, sell_price, grid_capacity, battery_cost,
                                                             battery_step_size, beta)
    # print("HERE:\n")
    # print(penalty_weights)
    # print("\n")
    energy_vars = create_energy_vars(p_flat, time_steps)
    battery_vars = create_battery_vars(time_steps, battery_step_size)
    soc_bat = create_battery_soc_vars(time_steps, initial_charge, battery_vars)
    grid_energy_vars = create_grid_vars(p_flat, time_steps, grid_capacity)

    objective = compute_objective(energy_vars, grid_energy_vars, battery_vars, mg_transmission_cost, battery_cost,
                                  grid_cost, sell_price, time_steps)

    constraints = constraint_energy_balance(p_flat, time_steps, energy_vars, grid_energy_vars, battery_vars,
                                            penalty_weights)
    constraints += constraint_use_excess(p_flat, time_steps, energy_vars, penalty_weights)
    constraints += constraint_force_deficit(p_flat, time_steps, energy_vars, penalty_weights)
    constraints += constraint_battery_evolution(time_steps, soc_bat, battery_max, penalty_weights)
    constraints += constraint_battery_direction_flags(time_steps, battery_vars, penalty_weights)

    # print("\n")
    # print(constraints)
    model = objective + sum(constraints)
    compiled_model = model.compile()

    return penalty_weights, compiled_model.to_qubo()