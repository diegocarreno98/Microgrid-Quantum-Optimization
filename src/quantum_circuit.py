import math
from qiskit.circuit import QuantumCircuit, ParameterVector
from diagonal_gates import DiagUGate

def create_quantum_circuit(n_vars):
    """
    Creates a quantum circuit for a given n_vars of a QUBO model using a diagonal unitary gate.

    Args:
        n_vars (int): Number of variables of the QUBO formulation.

    Returns:
        QuantumCircuit: A quantum circuit with Hadamard gates and a diagonal unitary gate.
    """
    n_qubits = math.ceil(math.log2(2 * n_vars))  # Compute the required number of qubits
    thetas = ParameterVector('theta', n_vars)  # Define the parameter vector

    # Create the diagonal unitary gate
    diag_gate = DiagUGate(num_qubits=n_qubits, params=thetas)

    # Initialize the quantum circuit
    qc = QuantumCircuit(n_qubits)

    # Apply Hadamard gates to all qubits
    for i in range(n_qubits):
        qc.h(i)

    # Append the diagonal unitary gate
    qc.append(diag_gate, range(n_qubits))

    return qc  # Return the quantum circuit
