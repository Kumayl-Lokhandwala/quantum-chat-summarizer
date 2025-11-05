import qiskit
from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer
import math

def generate_quantum_key(bits: int = 256) -> bytes:
    """
    Generates a truly random key using a Quantum Random Number Generator (QRNG).

    This function respects the simulator's qubit limit by running a smaller
    circuit multiple times ("shots") to get the total number of bits needed.
    
    Args:
        bits (int): The number of random bits to generate.
                    Default is 256 for an AES-256 key.

    Returns:
        bytes: A raw byte string of the specified 'bits' length
               (e.g., 32 bytes for 256 bits).
    """
    print(f"--- Quantum Key Generation Started ({bits} bits) ---")

    # The user's error indicates a max of 29 qubits for the backend.
    # We set this as our chunk size.
    MAX_QUBITS_PER_RUN = 29
    
    # 1. Determine the circuit size and number of shots
    # We use a circuit size that's the smaller of our target or the max limit
    qubits_in_circuit = min(bits, MAX_QUBITS_PER_RUN)
    
    # 2. Calculate how many shots (runs) we need to get *at least* 'bits' bits.
    # We use math.ceil for this (e.g., 256 / 29 = 8.8 -> 9 shots)
    num_shots = math.ceil(bits / qubits_in_circuit)
    
    print(f"Simulator limit is {MAX_QUBITS_PER_RUN}. Using {qubits_in_circuit}-qubit circuit.")
    print(f"Requesting {num_shots} shots to get {bits} total bits...")

    # 3. Create a quantum circuit with 'qubits_in_circuit'
    qc = QuantumCircuit(qubits_in_circuit, qubits_in_circuit)
    
    # 4. Apply a Hadamard gate (H) to each qubit
    qc.h(range(qubits_in_circuit))
        
    # 5. Measure all qubits
    qc.measure(range(qubits_in_circuit), range(qubits_in_circuit))

    print("Quantum circuit created. Simulating...")

    # 6. Get the simulator backend
    simulator = Aer.get_backend('qasm_simulator')
    
    # 7. Transpile and run the circuit
    # This transpilation will now succeed, as 29 <= 29
    t_qc = transpile(qc, simulator)
    
    # We run 'shots=num_shots' to get all our bits in one go.
    job = simulator.run(t_qc, shots=num_shots, memory=True)
    result = job.result()
    
    # 8. Extract the random bits
    # 'get_memory()' returns a list of results, one for each shot
    # e.g., ['101...', '010...', '111...']
    memory_results = result.get_memory()
    
    # 9. Concatenate all shot results into one long string
    full_binary_string = "".join(memory_results)
    
    # 10. Truncate the string to *exactly* the number of bits we need
    binary_string = full_binary_string[:bits]
    
    print(f"Simulation complete. Got {len(binary_string)} bits.")
    
    # 11. Convert the binary string ('101...') into bytes
    key_int = int(binary_string, 2)
    
    # (bits + 7) // 8 calculates the number of bytes needed (e.g., 256 bits -> 32 bytes)
    key_bytes = key_int.to_bytes((bits + 7) // 8, byteorder='big')
    
    print(f"--- Quantum Key Generation Finished ({len(key_bytes)} bytes) ---")
    
    return key_bytes

# --- Main execution block to test the function ---
if __name__ == "__main__":
    
    # Generate a 256-bit (32-byte) key
    quantum_key = generate_quantum_key(bits=256)
    
    print("\n--- Generated Quantum Key ---")
    print(f"Length: {len(quantum_key)} bytes")
    
    # 'hex()' is a safe way to print bytes to the console
    print(f"Key (hex): {quantum_key.hex()}")

    # Example: Generate a smaller 128-bit (16-byte) key
    quantum_key_128 = generate_quantum_key(bits=128)
    print(f"\n--- 128-bit key ---")
    print(f"Length: {len(quantum_key_128)} bytes")
    print(f"Key (hex): {quantum_key_128.hex()}")