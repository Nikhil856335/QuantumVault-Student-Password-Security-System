from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def quantum_random_bytes(length=32):

    if not isinstance(length, int) or not 1 <= length <= 256:
        raise ValueError("Length must be between 1 and 256")

    simulator = AerSimulator()

    qubit_count = length * 8

    circuit = QuantumCircuit(
        qubit_count,
        qubit_count
    )

    # Hadamard gates create quantum superposition
    circuit.h(range(qubit_count))

    # Measure all qubits
    circuit.measure(
        range(qubit_count),
        range(qubit_count)
    )

    compiled = transpile(
        circuit,
        simulator
    )

    result = simulator.run(
        compiled,
        shots=1
    ).result()

    bit_string = next(
        iter(result.get_counts())
    ).replace(" ", "")

    # Qiskit displays classical bits in reverse order
    bit_string = bit_string[::-1]

    random_bytes = bytes(
        int(bit_string[i:i + 8], 2)
        for i in range(0, len(bit_string), 8)
    )

    return random_bytes


def quantum_random_number():

    return quantum_random_bytes(1)[0]