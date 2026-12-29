"""Qiskit + QUBO-to-Ising readiness check."""
import qiskit
from qiskit.circuit.library import QAOAAnsatz
from qiskit.primitives import StatevectorSampler
from qiskit_addon_opt_mapper import OptimizationProblem
from qiskit_addon_opt_mapper.converters import OptimizationProblemToQubo


def main() -> None:
    print("Qiskit version:", qiskit.__version__)

    problem = OptimizationProblem("tiny")
    problem.binary_var("x0")
    problem.binary_var("x1")
    problem.binary_var("x2")
    problem.minimize(linear={"x0": -1, "x1": -2, "x2": -1}, quadratic={("x0", "x1"): 2, ("x1", "x2"): 2})

    qubo = OptimizationProblemToQubo().convert(problem)
    hamiltonian, offset = qubo.to_ising()
    print("Hamiltonian:", hamiltonian)
    print("Offset:", offset)

    ansatz = QAOAAnsatz(cost_operator=hamiltonian, reps=1)
    ansatz.measure_all()
    bound = ansatz.assign_parameters([0.4] * ansatz.num_parameters)

    result = StatevectorSampler(seed=7).run([bound], shots=1024).result()[0]
    counts = result.data.meas.get_counts()
    top = max(counts, key=counts.get)
    print("Top bitstring:", top, f"({counts[top]}/1024 shots)")


if __name__ == "__main__":
    main()
