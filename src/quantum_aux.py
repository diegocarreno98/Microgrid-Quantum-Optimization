from typing import List, Union, Iterable

_SCENARIOS: List[dict] = [
        {
            "name": "Escenario 1 - Exceso total, venta barata",
            "p_flat": [[5, 3, 2], [4, 2, 1]],  # all excess
            "grid_cost": [20, 25],
            "sell_price": [5, 5],
            "initial_charge": 2,
            "reference_solution": [0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 0, 1, 1],
            "worst_reference_solution": [1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
            "reference_solution_sim": [0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 0],
            "worst_reference_solution_sim": [1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        },
        {
            "name": "Escenario 2 - Déficit total, compra cara",
            "p_flat": [[-2, -1, 0], [0, -1, -1]],
            "grid_cost": [100, 120],
            "sell_price": [15, 10],
            "initial_charge": 8,
            "reference_solution": [1, 1, 1, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0],
            "reference_solution_sim": [0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0]
        },
        {
             "name": "Escenario 3 - Mezcla, arbitraje potencial",
             "p_flat": [[5, -2, -1], [-3, 6, -2]],
             "grid_cost": [15, 10],
             "sell_price": [30, 50],
             "initial_charge": 5,
             "reference_solution": [1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 1],
             "reference_solution_sim": [0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 1, 0]
        },
        {
             "name": "Escenario 4 - Energía balanceada, sin grid",
             "p_flat": [[2, -1, -1], [1, -1, 0]],
             "grid_cost": [50, 50],
             "sell_price": [50, 50],
             "initial_charge": 4,
             "reference_solution": [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1],
             "reference_solution_sim": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        },
        {
             "name": "Escenario 5 - Alta variabilidad y batería clave",
             "p_flat": [[6, -4, -3], [-2, 5, -4]],
             "grid_cost": [60, 70],
             "sell_price": [10, 90],
             "initial_charge": 0,
             "reference_solution": [1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1],
             "reference_solution_sim": [0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0]
        },
        {
             "name": "Escenario 6 - Perfecto para venta",
             "p_flat": [[5, 0, -6], [0, 0, 0]],
             "grid_cost": [10, 100],
             "sell_price": [20, 80],
             "initial_charge": 6,
             "reference_solution": [1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0, 1],
             "reference_solution_sim": [0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0]
        },
        {
             "name": "Escenario 7 - Déficit total, batería cargada",
             "p_flat": [[-3, -2, -1], [-2, -1, -2]],
             "grid_cost": [50, 60],
             "sell_price": [10, 10],
             "initial_charge": 10,
             "reference_solution": [1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
             "reference_solution_sim": [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        },
        {
             "name": "Escenario 8 - Arbitraje puro",
             "p_flat": [[0, 0, 0], [0, 0, 0]],
             "grid_cost": [10, 100],
             "sell_price": [5, 80],
             "initial_charge": 0,
             "reference_solution": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
             "reference_solution_sim": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        },
        {
             "name": "Escenario 9 - Exceso seguido de déficit",
             "p_flat": [[5, 3, 2], [-3, -2, -1]],
             "grid_cost": [30, 30],
             "sell_price": [10, 10],
             "initial_charge": 0,
             "reference_solution": [1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1],
             "reference_solution_sim": [1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0]
        },
        {
             "name": "Escenario 10 - Déficit leve, grid muy caro",
             "p_flat": [[-1, -1, 0], [0, 0, -1]],
             "grid_cost": [120, 150],
             "sell_price": [20, 20],
             "initial_charge": 3,
             "reference_solution": [1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0],
             "reference_solution_sim": [0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0]
        },
        {
             "name": "Escenario 11 - all in zero",
             "p_flat": [[0, 0, 0], [0, 0, 0]],
             "grid_cost": [50, 50],
             "sell_price": [50, 50],
             "initial_charge": 5,
             "reference_solution": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
             "reference_solution_sim": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        }
]

NEW_SCENARIOS: list[dict] = [
# ─────────────────────────────────────────────────────────────────────────
# 1) Pure surplus – must sell everything to the grid
# ─────────────────────────────────────────────────────────────────────────
    {
        "name": "S‑A - Full surplus, cheap sell",  # 21 classical - 6 qubits
        #  4 buildings × 3 timesteps
        "p_flat": [
            [ 7,  6,  4,  3],   # t0 : +20 total
            [ 5,  4,  2,  2],   # t1 : +13 total
            [ 8,  4,  3,  1]    # t2 : +16 total
        ],
        "grid_cost"      : [30, 30, 30],   # high ⇒ never buy
        "sell_price"     : [8,  8,  8],   # low ⇒ just dump energy
        "initial_charge" : 0,
        # reference uses *only* mg_excess_t + grid_out bits
        "reference_solution": [1, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1],
        "worst_reference_solution": [1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "reference_solution_sim": [1, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
        "worst_reference_solution_sim": [1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1],
        "n_runs": None
    },
    {
        "name": "S‑A-1 - Full surplus, arbitrage opportunity",  # 21 classical - 6 qubits
        #  4 buildings × 3 timesteps
        "p_flat": [
            [ 5,  3,  4,  3],   # t0 : +15 total
            [ 3,  3,  2,  2],   # t1 : +10 total
            [ 8,  4,  3,  1]    # t2 : +16 total
        ],
        "grid_cost"      : [20, 30, 30],   # high ⇒ never buy
        "sell_price"     : [10,  25,  15],   # low ⇒ just dump energy
        "initial_charge" : 0,
        # reference uses *only* mg_excess_t + grid_out bits
        "reference_solution": [1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1],
        "worst_reference_solution": [1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "reference_solution_sim": [1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1],
        "worst_reference_solution_sim": [1, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1],
        "n_runs": None
    },

    # ─────────────────────────────────────────────────────────────────────────
    # 2) Pure deficit – must buy from grid (battery already charged)
    # ─────────────────────────────────────────────────────────────────────────
    {
        "name": "S‑B - Full deficit, expensive buy",  # 42 classical - 7 Qubits
        "p_flat": [
            [-4, -3, -2, -1],   # −10
            [-5, -4, -3, -2],   # −14
            [-3, -3, -2, -2]    # −10
        ],
        "grid_cost"      : [120, 110, 100], # very expensive
        "sell_price"     : [15,  15,  15],
        "initial_charge" : 10,              # battery supplies part of demand
        "reference_solution": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 1, 0,
                               0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "worst_reference_solution": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                                     1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0],
        "reference_solution_sim": [0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "worst_reference_solution_sim": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0],
        "n_runs": None
    },
    {
        "name": "S‑B-1 - Full deficit, price+deficit",  # 42 classical - 7 Qubits
        "p_flat": [
            [-4, -3, -2, -1],   # −10
            [-5, -4, -3, -2],   # −14
            [-3, -3, -2, -2]    # −10
        ],
        "grid_cost"      : [120, 70, 100], # very expensive
        "sell_price"     : [15,  15,  15],
        "initial_charge" : 10,              # battery supplies part of demand
        "reference_solution": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 1, 0, 1, 0, 0,
                               0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "worst_reference_solution": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                                     1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0],
        "reference_solution_sim": [0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "worst_reference_solution_sim": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0],
        "n_runs": None
    },
    {
        "name": "S-F - Caso límite de variables",  # 53 classical - 7 Qubits
        # 5 timesteps  ×  4 buildings  → da juego para muchos bits
        "p_flat": [
            [ 7,  3, -4, -6],   # t0  mezcla, saldo 0
            [ 6, -5, -4, -3],   # t1  déficit neto
            [ 8,  4,  2, -5],   # t2  exceso neto
            [-4, -3, -2, -4],   # t3  all déficit
            [ 5,  5, -6, -4]    # t4  mezcla, saldo 0
        ],
        # precios variados para provocar arbitraje y uso de batería
        "grid_cost":  [40, 100, 25, 90, 30],
        "sell_price": [15, 80, 20, 70, 25],
        "initial_charge": 5,
        # pon aquí la referencia si la conoces; de lo contrario, deja un placeholder
        "reference_solution": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0,
                               0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1],
        "worst_reference_solution": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                                     1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1],
        "reference_solution_sim": [0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0,
                                   0, 0, 0, 0, 0, 0, 0],
        "worst_reference_solution_sim": [1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0,
                                         1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        # (opcional) cuántas ejecuciones quieres lanzar desde main.py
        "n_runs": None
    },
    {
        "name": "S-G - Caso Real, bat cargada",  # 53 classical - 7 Qubits
        # 5 timesteps  ×  4 buildings  → da juego para muchos bits
        "p_flat": [
            [-6, 2, 2, 2, -7],   # t0 = -7
            [-7, 1, 2, 0, -1],   # t1 = -5
            [-6, 2, 4, 2, -6],   # t2 = -4
            [0, -3, 7, 1, 2],    # t3 = 7
            [-7, 1, 1, 3, -2]    # t4 = -4
        ],
        # precios variados para provocar arbitraje y uso de batería
        "grid_cost":  [90.48, 90.24, 66.91, 86.44, 98.5],
        "sell_price": [60, 60, 60, 60, 60],
        "initial_charge": 10,
        # pon aquí la referencia si la conoces; de lo contrario, deja un placeholder
        "reference_solution": [1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0,
                               0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1],
        "worst_reference_solution": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                                     1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 0, 1, 0],
        "reference_solution_sim": [0, 0, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                                   0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0],
        "worst_reference_solution_sim": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0,
                                         1, 0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0],
        # (opcional) cuántas ejecuciones quieres lanzar desde main.py
        "n_runs": 1
    },
    {
        "name": "S-G-1 - Caso Real, bat descargada",  # 53 classical - 7 Qubits
        # 5 timesteps  ×  4 buildings  → da juego para muchos bits
        "p_flat": [
            [-6, 2, 2, 2, -7],  # t0  mezcla, saldo 0
            [-7, 1, 2, 0, -1],
            [-6, 2, 4, 2, -6],
            [0, -3, 7, 1, 2],
            [-7, 1, 1, 3, -2]
        ],
        # precios variados para provocar arbitraje y uso de batería
        "grid_cost": [90.48, 90.24, 66.91, 86.44, 98.5],
        "sell_price": [60, 60, 60, 60, 60],
        "initial_charge": 0,
        # pon aquí la referencia si la conoces; de lo contrario, deja un placeholder
        "reference_solution": [1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0,
                               0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1],
        "worst_reference_solution": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                                     1, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 1, 1, 1, 0],
        "reference_solution_sim": [0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                                   0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0],
        "worst_reference_solution_sim": [1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0,
                                         1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0],
        # (opcional) cuántas ejecuciones quieres lanzar desde main.py
        "n_runs": 1
    },
    {
        "name": "S-H12 - 5 buildings, 12 timesteps",
        # 5 buildings × 12 timesteps  → tamaño medio (≈ 80-90 bits → 7 qubits)
        "p_flat": [
            #  b0  b1  b2  b3  b4       comentario
            [  6,  4,  3,  2,  1],   # t0  +16  (gran superávit)
            [  5,  2, -4, -2, -1],   # t1   +0  (balanceado)
            [ -3, -3, -2, -2,  1],   # t2   -9  (déficit moderado)
            [ -6, -4, -3, -2, -1],   # t3  -16  (déficit fuerte)
            [  4,  3,  3,  2,  1],   # t4  +13  (exceso medio)
            [  2,  1, -2, -1,  0],   # t5    0  (mixto)
            [ -2, -2, -1, -1, -1],   # t6   -7  (déficit suave)
            [  7,  5,  4,  3,  1],   # t7  +20  (superávit grande)
            [  5,  3,  2, -5, -4],   # t8   +1  (casi equilibrado)
            [ -5, -4, -3, -2, -1],   # t9  -15  (déficit fuerte)
            [  3,  2,  1, -3, -2],   # t10   1  (casi 0)
            [  6,  4,  2,  1, -3]    # t11 +10  (exceso)
        ],
        "grid_cost"  : [ 60,  65, 110,  95,  55,  45,  70,  80,  75, 100,  90,  85 ],
        "sell_price" : [ 25,  25,  35,  35,  30,  30,  40,  75,  50,  25,  60,  60 ],
        "initial_charge": 5,          # batería a medio nivel
        # Aún no tenemos la referencia óptima – se calculará con Pyomo/HiGHS
        "reference_solution"        : None,
        "worst_reference_solution"  : None,
        "reference_solution_sim"    : [1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1,
                                       0, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0,
                                       0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1,
                                       0, 0, 0, 0, 0, 0, 0],
        "worst_reference_solution_sim": [1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 0, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1,
                                         1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 0,
                                         1, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1,
                                         1, 1, 1, 0, 0, 0, 1, 0, 1, 0],
        "n_runs": 1
    },
    {
        "name": "S-H24 — 5 buildings, 24 timesteps", # 5 buildings × 24 timesteps   (kWh  positivos = exceso, negativos = déficit)
        "p_flat": [
            [-4, -3, -2, -2, -1],   # t00  Σ = -12   → déficit nocturno
            [-4, -3, -2, -2,  0],   # t01  Σ = -11   → déficit
            [-3, -3, -2, -1,  0],   # t02  Σ = -9    → déficit
            [-3, -2, -2, -1,  0],   # t03  Σ = -8    → déficit
            [-2, -2, -1,  0,  0],   # t04  Σ = -5    → déficit
            [-2, -1, -1,  0,  1],   # t05  Σ = -3    → déficit
            [ 0, -1,  0,  1,  2],   # t06  Σ =  +2   → pequeño excedente
            [ 2,  1,  1,  2,  1],   # t07  Σ =  +7   → excedente
            [ 2,  1,  2,  2,  1],   # t08  Σ =  +8  → excedente
            [ 2,  2,  2,  1,  2],   # t09  Σ =  +9  → excedente
            [ 3,  3,  2,  2,  2],   # t10  Σ =  +12  → excedente
            [ 4,  3,  3,  2,  3],   # t11  Σ =  +15  → excedente
            [ 6,  5,  5,  3,  1],   # t12  Σ =  +20  → excedente (pico FV)
            [ 3,  2,  4,  2,  1],   # t13  Σ =  +12  → excedente
            [ 5,  4,  3,  2,  1],   # t14  Σ =  +15  → excedente
            [ 4,  3,  2,  1,  0],   # t15  Σ =  +10  → hora de **venta premium**
            [ 2,  4, -3, -1, -2],   # t16  Σ =  0    → equilibrio
            [ 2,  2,  3, -3, -4],   # t17  Σ =  0    → equilibrio
            [-1, -2,  1, -2, -3],   # t18  Σ = -7   → déficit fuerte
            [-3, -2, -4, -1, -2],   # t19  Σ = -12   → déficit fuerte
            [-2, -4, -4, -4, -1],   # t20  Σ = -15   → déficit máximo
            [ -1,  0, 0, -1, -1],   # t21  Σ = -3   → casi equilibrio
            [-2, -2, -2, -2, -2],   # t22  Σ = -10   → **venta premium** posible
            [ 3,  2,  1, -3, -3]    # t23  Σ =  0    → equilibrio noche
        ],

        # precios de compra de la red  (€/MWh)
        "grid_cost": [
             50,  60,  70,  50,  50,  55,   # 00-05 h   off-peak
             60,  70,  80,  90,  95, 100,   # 06-11 h
             90,  80,  75,  70,             # 12-15 h
             80,  95, 110, 120, 120, 110,   # 16-21 h   pico tarde
             60,  50                        # 22-23 h
        ],

        # precios de venta al grid  (€/MWh)
        "sell_price": [
            25, 25, 25, 25, 25, 25,         # 00-05 h
            30, 35, 40, 45, 50, 55,         # 06-11 h
            60, 60, 60, 75,                 # 12-15 h  hora premium en t15
            55, 50, 40, 35, 75, 60,         # 16-21 h  otra premium en t22
            30, 25                          # 22-23 h
        ],

        "initial_charge": 10,   # kWh en la batería al iniciar el día

        "reference_solution":        None,
        "worst_reference_solution":  None,
        "reference_solution_sim":    [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0, 0,
                                      0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1,
                                      1, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1,
                                      1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 0, 1,
                                      0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
                                      0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1,
                                      0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1, 1, 1],
        "worst_reference_solution_sim": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1,
                                         1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                                         1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                                         1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1,
                                         1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0, 0,
                                         0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1, 1, 0, 0, 1, 0, 0,
                                         1, 0, 1, 0, 0, 1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1]
,

        "n_runs": 1
    },
    {
        "name": "S1 - IELTS Conference",
        # 6 timesteps × 5 buildings
        "p_flat": [
            [  3, -2,  1,  0, -4],   # t0 = -2
            [ -5,  2,  0,  1, -1],   # t1 = -3
            [  4,  3, -6,  0,  1],   # t2 =  2
            [ -2, -1,  5,  2, -3],   # t3 =  1
            [  0,  2, -4,  3, -1],   # t4 =  0
            [ -6,  1,  2,  0,  0]    # t5 = -3
        ],
        # precios compra/venta variados (Δt = 1 h)
        "grid_cost":  [88.7, 92.1, 65.3, 83.5, 97.0, 79.6],
        "sell_price": [52.3, 61.0, 48.7, 73.5, 55.2, 66.4],
        "initial_charge": 5,
        # Referencias: deja placeholder si no las conoces
        "reference_solution": [],
        "worst_reference_solution": [],
        "reference_solution_sim": [0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0,
                                   0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
,
        "worst_reference_solution_sim": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0,
                                         1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
,
        "n_runs": 1
    },
    {
        "name": "S2 - IELTS Conference",
        # 12 timesteps × 5 buildings
        "p_flat": [
            [ -4,  2,  1,  0, -3],   # t0 = -4
            [  5, -1, -2,  0,  1],   # t1 =  3
            [  0,  3, -5,  2,  1],   # t2 =  1
            [ -6,  2,  0,  1, -1],   # t3 = -4
            [  4,  0,  2, -3, -1],   # t4 =  2
            [ -2, -2,  6,  1, -1],   # t5 =  2
            [  3,  1, -4,  0,  0],   # t6 =  0
            [  0, -3,  5,  2, -2],   # t7 =  2
            [ -7,  2,  0,  1, -1],   # t8 = -5
            [  2,  4, -3, -1,  0],   # t9 =  2
            [ -5,  1,  2,  0, -1],   # t10 = -3
            [  0,  3, -2,  1, -1]    # t11 =  1
        ],
        "grid_cost":  [91.2, 88.9, 63.5, 95.0, 72.4, 84.6, 69.3, 87.1, 99.8, 58.2, 93.7, 76.0],
        "sell_price": [57.1, 62.8, 49.0, 70.2, 54.3, 65.6, 59.9, 52.7, 68.4, 46.1, 60.3, 55.0],
        "initial_charge": 10,
        "reference_solution": [],
        "worst_reference_solution": [],
        "reference_solution_sim": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 1,
                                   0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0,
                                   0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0]
,
        "worst_reference_solution_sim": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
                                         1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 0, 1, 0, 0,
                                         0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1,
                                         0, 0]
,
        "n_runs": 1
    }
]
_SCENARIOS.extend(NEW_SCENARIOS)

def prepare_input_scenarios(
        which: Union[None, int, str, Iterable[str]] = None
) -> List[dict]:
    """
    Return a list of scenario dictionaries.

    Parameters
    ----------
    which
        * None  – all scenarios
        * int   – 0‑based index
        * str   – scenario name (contains / startswith)
        * iterable[str] – several names

    Examples
    --------
    >>> prepare_input_scenarios(2)            # just the 3.º
    >>> prepare_input_scenarios("Escenario 5")  # by name
    >>> prepare_input_scenarios(["Escenario 3", "Escenario 7"])
    >>> prepare_input_scenarios(11)                                     # el 1.º escenario nuevo ("S‑A - Full surplus, cheap sell")
    >>> prepare_input_scenarios("S-A - Full surplus, cheap sell")      # por nombre de nuevo
    >>> prepare_input_scenarios("S-B")
    >>> prepare_input_scenarios(["S-C", "S-E  - High variance, battery critical"])  # varios nuevos
    """
    if which is None:
        return _SCENARIOS.copy()

    # normalizar a lista de nombres / índices
    if isinstance(which, int):
        return [_SCENARIOS[which]]
    if isinstance(which, str):
        which = [which]

    selected: List[dict] = []
    for w in which:
        for sc in _SCENARIOS:
            name = sc["name"]
            if w == name or name.startswith(w):
                selected.append(sc)
                break
        else:
            raise ValueError(f"Scenario '{w}' not found.")
    return selected

def calculate_cost_matrix(p_flat, num_buildings):
    """
    Calculate the cost of energy transfer between buildings.

    Args:
        num_buildings (int): Total number of buildings.
        p_flat (list): Flattened matrix of energy surpluses and deficits.

    Returns:
        dict: A dictionary representing the cost matrix where keys are pairs (i, j) and values are costs.
    """
    cost_matrix = { (i, j): abs(i - j) for i in range(num_buildings) for j in range(num_buildings) if p_flat[i] > 0 > p_flat[j] }

    return cost_matrix


def parse_quantum_solution(result):
    """
    Parse the quantum optimization result into a dictionary with variable names as keys and their values (0 or 1).

    Args:
        result (MinimumEigenOptimizationResult): Result object returned by `solve_standard_quantum`.

    Returns:
        dict: Dictionary where keys are variable names and values are 0 or 1.
    """
    solution_dict = {}

    # Iterate over variables and their corresponding values
    for var, value in result.variables_dict.items():
        solution_dict[var] = int(round(value))  # Round and convert to int (0 or 1)

    return solution_dict

def create_solution_dict_from_bitstring(reversed_bit_str, var):
    """
    Create a solution dictionary from a reversed bitstring and variables.

    Args:
        reversed_bit_str (str): Bitstring representing the solution, reversed for compatibility.
        var (set): Set of variable names corresponding to the bitstring.

    Returns:
        dict: Dictionary where keys are variable names and values are 0 or 1.
    """
    # Create the dictionary mapping variables to bitstring values
    solution_dict = {variable: int(reversed_bit_str[i]) for i, variable in enumerate(var)}

    return solution_dict

def calculate_energy_balance(p_flat, best_solution, num_mgs, num_bits):
    """
    Calculate the energy balance for each microgrid.

    Args:
        p_flat (list): Flattened matrix of surpluses and deficits.
        best_solution (dict): Solution obtained from the QUBO solver.
        num_mgs (int): Total number of microgrids.
        num_bits (int): Number of bits required for binary representation.

    Returns:
        list: A list of energy balances for each microgrid.
    """
    balances = []
    for i in range(num_mgs):
        balance = 0
        for j in range(num_mgs):
            if i != j:
                for k in range(num_bits):
                    try:
                        sign = -1 if p_flat[i] > 0 > p_flat[j] else 1
                        balance += sign * best_solution[f"x[{min(i, j)}][{max(i, j)}][{k}]"] * (2 ** k)
                    except KeyError:
                        continue
        balance += p_flat[i]
        balances.append(balance)
    return balances
