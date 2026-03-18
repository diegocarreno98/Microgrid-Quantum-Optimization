import numpy as np
import math
from qiskit_optimization import QuadraticProgram
from qiskit.quantum_info import Operator
from qiskit.quantum_info import SparsePauliOp

def extract_qubo_terms(qubo):
    """
    Extracts the linear and quadratic terms from a QUBO model.

    Args:
        qubo (dict): The QUBO model represented as a dictionary.

    Returns:
        tuple: A tuple containing the set of variables, the linear coefficients (dict),
               and the quadratic coefficients (dict).
    """
    qupo = QuadraticProgram()
    variables, linear, quadratic = set(), {}, {}

    for (var1, var2), value in qubo.items():
        variables.add(var1)
        variables.add(var2)
        if var1 == var2:  # Those variables are the vertexes.
            linear[var1] = value
        else:
            quadratic[(var1, var2)] = value

    for var in variables:
        qupo.binary_var(name=var)

    qupo.minimize(linear=linear, quadratic=quadratic)

    return variables, linear, quadratic


def qubo_to_matrix(linear, quadratic, variables):
    """
    Convert the given input into a QUBO matrix representation.

    Args:
        linear (dict): Linear terms as a dictionary with variable names as keys and coefficients as values.
        quadratic (dict): Quadratic terms as a dictionary with variable pairs as keys and coefficients as values.
        variables (set): Set of all variable names.

    Returns:
        tuple: A tuple containing:
            - Q (ndarray): The quadratic coefficients matrix.
            - variable_names (list): The ordered list of variable names.
    """
    # Sort the variable names to define a consistent order
    variable_names = sorted(variables)
    num_vars = len(variable_names)

    # Create a mapping from variable names to indices
    var_index = {var: idx for idx, var in enumerate(variable_names)}

    # Initialize the q matrix
    q = np.zeros((num_vars, num_vars))

    # Fill in the diagonal with linear terms
    for var, coeff in linear.items():
        if var in var_index:  # Ensure the variable exists in the mapping
            idx = var_index[var]
            q[idx, idx] = coeff

    # Fill in the off-diagonal with quadratic terms
    for (var1, var2), coeff in quadratic.items():
        if var1 in var_index and var2 in var_index:  # Ensure both variables exist in the mapping
            i, j = var_index[var1], var_index[var2]
            q[i, j] = coeff / 2
            q[j, i] += coeff / 2

    return q, variable_names


def create_squbo_matrix(q):
    """
    Compute both terms of equation (23): Transport linear terms from diagonal
    to off-diagonal blocks and add quadratic interactions between original
    and auxiliary variables.

    Args:
        q (numpy.ndarray): The original QUBO matrix (n x n).

    Returns:
        numpy.ndarray: The extended matrix representing both terms of equation (23).
    """
    n = q.shape[0]  # Size of the original matrix
    q_extended = np.zeros((2 * n, 2 * n))  # Initialize the extended matrix with zeros
    q_no_diag = q.copy()
    np.fill_diagonal(q_no_diag, 0)

    # First term: Transport the linear terms (diagonal elements of q)
    for i in range(n):
        q_extended[i, i + n] = -0.5 * q[i, i]  # Move linear term to O1
        q_extended[i, i] = 0  # Clear the original diagonal

    # q_extended[:n, :n] = q_no_diag

    # Second term: Add quadratic interactions between original and auxiliary variables
    for i in range(n):
        for j in range(n):
            if i != j:  # Only consider off-diagonal elements (i != j)
                a_ij = q_no_diag[i, j]  # Interaction coefficient
                q_extended[i, i + n] += -0.25 * a_ij  # -z_i * z_{i+n}
                q_extended[j, j + n] += -0.25 * a_ij  # -z_j * z_{j+n}
                q_extended[i, j] = 0.25 * a_ij  # z_i * z_j

    # The q1 must be saved and not used in the next loop as it has a symmetry
    q1 = q_extended[:n, :n].copy()

    # Forcing the symmetry on the squbo matrix
    for i in range(2 * n):
        for j in range(i + 1, 2 * n):  # Only reflect upper triangle to lower
            q_extended[j, i] = q_extended[i, j]/2
            q_extended[i, j] = q_extended[i, j]/2

    q_extended[:n, :n] = q1

    return q_extended

def create_squbo_matrix1(q: np.ndarray) -> np.ndarray:
    """
    Compute the extended sQUBO matrix according to Eq. (23) in the paper:
    P = -1/2 sum_i a_{ii} z_i z_{i+n} + 1/4 sum_{i!=j} a_{ij} (-z_i z_{i+n} - z_j z_{j+n} + z_i z_j)

    Args:
        q (np.ndarray): Original QUBO matrix (n x n).

    Returns:
        np.ndarray: Extended sQUBO matrix (2n x 2n).
    """
    n = q.shape[0]
    # Initialize extended matrix
    q_ext = np.zeros((2 * n, 2 * n))

    # 1) Diagonal terms: -1/2 * a_{ii} * z_i z_{i+n}
    for i in range(n):
        aii = q[i, i]
        if aii != 0:
            coeff = -0.5 * aii
            q_ext[i, i + n] += coeff
            q_ext[i + n, i] += coeff

    # 2) Off-diagonal interactions: 1/4 * a_{ij} * (z_i z_j - z_i z_{i+n} - z_j z_{j+n})
    for i in range(n):
        for j in range(i + 1, n):
            aij = q[i, j]
            if aij != 0:
                # z_i z_j term
                pair_coeff = 0.25 * aij
                q_ext[i, j] += pair_coeff
                q_ext[j, i] += pair_coeff
                # -z_i z_{i+n} term
                aux_i_coeff = -0.25 * aij
                q_ext[i, i + n] += aux_i_coeff
                q_ext[i + n, i] += aux_i_coeff
                # -z_j z_{j+n} term
                aux_j_coeff = -0.25 * aij
                q_ext[j, j + n] += aux_j_coeff
                q_ext[j + n, j] += aux_j_coeff

    # 3) Symmetrize to guard against numerical drift
    q_ext = (q_ext + q_ext.T) / 2

    return q_ext


def squbo_to_hamiltonian(qubo, squbo):
    """
    Extends a QUBO matrix to the nearest power of two and converts it into a Hamiltonian.

    Args:
        qubo (np.ndarray): The original QUBO matrix.
        squbo (np.ndarray): The transformed QUBO matrix.

    Returns:
        SparsePauliOp: The QUBO model represented as a quantum operator.
    """
    n_var = qubo.shape[0]
    n_qubits = math.ceil(math.log2(2 * n_var))  # Compute the number of qubits needed

    _extended = np.zeros(((2 ** n_qubits) - 2 * n_var, (2 ** n_qubits) - 2 * n_var))

    if _extended.shape[0] == 0:
        hamiltonian = SparsePauliOp.from_operator(Operator(squbo))
        final_squbo = squbo
        print(f"\nPower of two already achieved: {squbo.shape}")
    else:
        print(f"\nNot a power of two, extending initial matrix size: {squbo.shape}")
        dim = _extended.shape[0] + squbo.shape[0]
        final_squbo = np.zeros((dim, dim))
        final_squbo[:2 * n_var, :2 * n_var] = squbo
        print(f"Final shape: {final_squbo.shape}")
        hamiltonian = SparsePauliOp.from_operator(Operator(final_squbo))
        # hamiltonian = SparsePauliOp.from_operator(Operator(final_squbo)).chop(1e-5)

    return hamiltonian, final_squbo


def from_qubo_to_squbo(qubo):
    """
    Converts a QUBO model into its corresponding sQUBO Hamiltonian representation.

    This function extracts the linear and quadratic terms from the given QUBO model,
    transforms them into a matrix representation, constructs the corresponding sQUBO matrix,
    and finally converts it into a quantum Hamiltonian.

    Args:
        qubo (dict): The QUBO model represented as a dictionary.

    Returns:
        SparsePauliOp: The Hamiltonian representation of the sQUBO model.
    """
    variables, linear, quadratic = extract_qubo_terms(qubo)
    matrix_qubo, var_names = qubo_to_matrix(linear, quadratic, variables)
    squbo = create_squbo_matrix(matrix_qubo)
    hamiltonian, final_squbo = squbo_to_hamiltonian(matrix_qubo, squbo)

    return matrix_qubo, final_squbo, variables, hamiltonian

