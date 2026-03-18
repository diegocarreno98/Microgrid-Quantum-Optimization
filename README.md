# Scheduling Microgrid Energy Flows with Few Qubits

This repository contains a hybrid quantum-classical solver for microgrid energy scheduling. It models grid exchange, battery operation, and local energy flows as a compact QUBO problem, then applies logarithmic qubit reduction to compress medium-scale scheduling instances into only a few qubits. 

The optimization loop combines a classical Differential Evolution search with a variational quantum evaluation. Before any quantum call, each candidate is reconstructed as a physical dispatch and passed through a feasibility filter that rejects invalid schedules, including energy imbalance, battery SoC violations, and simultaneous charge/discharge.

The goal is not to outperform mature classical solvers in raw speed, but to explore qubit-efficient quantum optimization for realistic energy-management problems. The framework has been tested on multi-building, multi-period scenarios, including cases with up to 88 binary variables encoded in only 7–8 qubits while maintaining physically consistent and near-optimal solutions.

## Features

* Hybrid quantum-classical microgrid scheduling
* Compact QUBO formulation
* Logarithmic qubit reduction
* Feasibility filtering before quantum evaluation
* Battery-aware and physically consistent dispatch
* Designed for NISQ-friendly experimentation on realistic scenarios
