# Copyright 2025 qBraid
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Module containing unit tests for Cirq to QIR conversion functions.

"""

import os
from pathlib import Path

import cirq
import pyqir
import pytest

from qbraid_qir._pyqir_compat import pyqir_uses_opaque_pointers
from qbraid_qir.cirq import cirq_to_qir
from tests.cirq_qir.fixtures.basic_gates import (
    double_op_tests,
    measurement_tests,
    rotation_tests,
    single_op_tests,
    triple_op_tests,
)
from tests.qir_utils import (
    assert_equal_qir,
    check_attributes,
    check_measure_op,
    check_single_qubit_gate_op,
    double_op_call_string,
    generic_op_call_string,
    get_entry_point_body,
    initialize_call_string,
    measure_call_string,
    result_record_output_string,
    return_string,
    rotation_call_string,
    single_op_call_string,
)

RESOURCES_DIR = os.path.join(os.path.dirname(__file__), "resources")


def resources_file(filename: str) -> str:
    return os.path.join(RESOURCES_DIR, f"{filename}.ll")


def version_specific_ll_path(base_name: str) -> str:
    """Path to typed or opaque fixture based on installed pyqir version."""
    suffix = "opaque" if pyqir_uses_opaque_pointers() else "typed"
    return os.path.join(RESOURCES_DIR, f"{base_name}_{suffix}.ll")


def compare_reference_ir(generated_bitcode: bytes, name: str) -> None:
    module = pyqir.Module.from_bitcode(pyqir.Context(), generated_bitcode, f"{name}")
    ir = str(module)
    file = version_specific_ll_path(name)
    expected = Path(file).read_text(encoding="utf-8")
    assert ir == expected


def test_cirq_to_qir_type_error():
    """Test raising exception for bad input type."""
    with pytest.raises(TypeError):
        cirq_to_qir(None)


def test_cirq_qir_conversion_error():
    with pytest.raises(TypeError):
        cirq_to_qir(None)


@pytest.mark.parametrize("circuit_name", single_op_tests)
def test_single_qubit_gates(circuit_name, request):
    qir_op, circuit = request.getfixturevalue(circuit_name)
    qir_module = cirq_to_qir(circuit, record_output=False)
    qir_str = str(qir_module).splitlines()
    func = get_entry_point_body(qir_str)
    assert func[0] == initialize_call_string()
    assert func[1] == single_op_call_string(qir_op, 0)
    assert func[2] == return_string()
    assert len(func) == 3


def test_conditional_gates():
    qubits = [cirq.LineQubit(i) for i in range(3)]
    circuit = cirq.Circuit()

    circuit.append([cirq.H(qubits[0]), cirq.H(qubits[1])])

    circuit.append(cirq.measure(qubits[0]))
    circuit.append(cirq.measure(qubits[1]))

    sub_operation = cirq.Z(qubits[2])
    sub_operation_2 = cirq.rz(0.5).on(qubits[2])

    # This Z gate on qubit 2 will only be executed if the measurement on 0 and 1 qubit is True
    controlled_op_1 = cirq.ClassicallyControlledOperation(sub_operation, conditions=["0", "1"])
    controlled_op_2 = cirq.ClassicallyControlledOperation(sub_operation_2, conditions=["0", "1"])

    circuit.append(controlled_op_1)
    circuit.append(controlled_op_2)

    new_circuit = cirq_to_qir(circuit)
    compare_reference_ir(new_circuit.bitcode, "test_conditional_gates")


@pytest.mark.parametrize("circuit_name", rotation_tests)
def test_rotation_gates(circuit_name, request):
    qir_op, circuit = request.getfixturevalue(circuit_name)
    generated_qir = str(cirq_to_qir(circuit)).splitlines()
    check_attributes(generated_qir, 1, 1)
    func = get_entry_point_body(generated_qir)
    assert func[0] == initialize_call_string()
    assert func[1] == rotation_call_string(qir_op, 0.5, 0)
    assert func[2] == return_string()  # nothing measured, so nothing is recorded
    assert len(func) == 3


@pytest.mark.parametrize("circuit_name", double_op_tests)
def test_double_qubit_gates(circuit_name, request):
    qir_op, circuit = request.getfixturevalue(circuit_name)
    generated_qir = str(cirq_to_qir(circuit)).splitlines()
    check_attributes(generated_qir, 2, 2)
    func = get_entry_point_body(generated_qir)
    assert func[0] == initialize_call_string()
    assert func[1] == double_op_call_string(qir_op, 0, 1)
    assert func[2] == return_string()  # nothing measured, so nothing is recorded
    assert len(func) == 3


@pytest.mark.parametrize("circuit_name", triple_op_tests)
def test_triple_qubit_gates(circuit_name, request):
    qir_op, circuit = request.getfixturevalue(circuit_name)
    generated_qir = str(cirq_to_qir(circuit)).splitlines()
    check_attributes(generated_qir, 3, 3)
    func = get_entry_point_body(generated_qir)
    assert func[0] == initialize_call_string()
    assert func[1] == generic_op_call_string(qir_op, [], [0, 1, 2])
    assert func[2] == return_string()  # nothing measured, so nothing is recorded
    assert len(func) == 3


@pytest.mark.parametrize("circuit_name", measurement_tests)
def test_measurement(circuit_name, request):
    qir_op, circuit = request.getfixturevalue(circuit_name)
    module = cirq_to_qir(circuit)
    generated_qir = str(module).splitlines()
    check_attributes(generated_qir, 1, 1)
    func = get_entry_point_body(generated_qir)

    assert func[0] == initialize_call_string()
    assert func[1] == measure_call_string(qir_op, 0, 0)
    assert func[2] == result_record_output_string(0)
    assert func[3] == return_string()
    assert len(func) == 4


def _recorded_results(generated_qir: list[str], num_results: int) -> list[int]:
    """Result ids that the entry point records, in program order."""
    func = get_entry_point_body(generated_qir)
    return [
        i for line in func for i in range(num_results) if line == result_record_output_string(i)
    ]


def test_records_only_measured_qubits():
    """Measuring two of three qubits records two results, not one per qubit.

    Recording by qubit read result 2, which no measurement wrote, so the counts gained a
    spurious third bit and qir-runner reported its uninitialised state as an outcome.
    """
    qubits = cirq.LineQubit.range(3)
    circuit = cirq.Circuit(
        cirq.X(qubits[2]), cirq.measure(qubits[0], key="a"), cirq.measure(qubits[1], key="b")
    )

    generated_qir = str(cirq_to_qir(circuit)).splitlines()

    assert _recorded_results(generated_qir, 3) == [0, 1]


def test_records_nothing_without_measurement():
    """A circuit with no measurement must not record any result."""
    qubits = cirq.LineQubit.range(2)
    circuit = cirq.Circuit(cirq.H(qubits[0]), cirq.CNOT(qubits[0], qubits[1]))

    generated_qir = str(cirq_to_qir(circuit)).splitlines()

    assert _recorded_results(generated_qir, 2) == []


def test_records_measured_qubit_that_is_not_first():
    """Recording follows the qubit that was measured, not a prefix of the qubit range."""
    qubits = cirq.LineQubit.range(3)
    circuit = cirq.Circuit(
        cirq.H(qubits[0]), cirq.CNOT(qubits[0], qubits[1]), cirq.measure(qubits[2], key="m")
    )

    generated_qir = str(cirq_to_qir(circuit)).splitlines()

    assert _recorded_results(generated_qir, 3) == [2]


def test_single_pauli_measurement():
    # single Pauli gate
    qubit = cirq.LineQubit.range(1)
    circuit = cirq.Circuit()
    ps = cirq.X(qubit[0])
    meas_gates = cirq.measure_single_paulistring(ps)
    circuit.append(meas_gates)

    qir_module = cirq_to_qir(circuit, record_output=False)
    generated_qir = str(qir_module).splitlines()

    check_attributes(generated_qir, 1, 1)
    check_single_qubit_gate_op(generated_qir, 1, [0], "h")
    check_measure_op(generated_qir, 1, [0], [0])


def test_pauli_term_measurements():
    # single terms
    qubits = cirq.LineQubit.range(3)
    circuit = cirq.Circuit()
    ps = cirq.X(qubits[0]) * cirq.Y(qubits[1]) * cirq.X(qubits[2])
    meas_gates = cirq.measure_paulistring_terms(ps)
    for gate in meas_gates:
        circuit.append(gate)

    qir_module = cirq_to_qir(circuit, record_output=False)
    generated_qir = str(qir_module).splitlines()

    check_attributes(generated_qir, 3, 3)
    check_single_qubit_gate_op(generated_qir, 1, [1], "sdg")
    check_single_qubit_gate_op(generated_qir, 3, [0, 1, 2], "h")
    check_measure_op(generated_qir, 3, [0, 1, 2], [0, 1, 2])


def test_verify_qir_bell_fixture(pyqir_bell):
    """Test that pyqir fixture generates code equal to test_qir_bell.ll file."""
    filepath = version_specific_ll_path("test_qir_bell")
    assert_equal_qir(pyqir_bell.ir(), filepath)


def test_entry_point_name(cirq_bell):
    """Test that entry point name is consistent with module ID."""
    name = "quantum_123"
    module = cirq_to_qir(cirq_bell, name=name)
    assert module.source_filename == name


def test_convert_bell_compare_file(cirq_bell):
    """Test converting Cirq bell circuit to QIR."""
    test_name = "test_qir_bell"
    filepath = version_specific_ll_path("test_qir_bell_cirq")
    module = cirq_to_qir(cirq_bell, name=test_name, initialize_runtime=False, record_output=False)
    assert_equal_qir(str(module), filepath)


@pytest.mark.skip(reason="Test case incomplete")
def test_qft():
    """Test converting Cirq QFT circuit to QIR."""
    for n in range(2, 5):  # Test for different numbers of qubits
        circuit = cirq.Circuit()
        qubits = [cirq.NamedQubit(f"q{i}") for i in range(n)]
        circuit.append(cirq.qft(*qubits))
        # TODO Add assertions or checks here
