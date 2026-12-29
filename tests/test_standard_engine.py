from core.exceptions import DivisionByZeroError, InvalidInputError
from core.standard_engine import Operator, StandardEngine


def test_addition_sequence() -> None:
    engine = StandardEngine()
    engine.input_digit("1")
    engine.input_digit("2")
    engine.set_operator(Operator.ADD)
    engine.input_digit("3")
    engine.equals()
    assert engine.display_text == "15"


def test_chained_operations() -> None:
    engine = StandardEngine()
    engine.input_digit("8")
    engine.set_operator(Operator.MUL)
    engine.input_digit("5")
    engine.set_operator(Operator.SUB)
    engine.input_digit("6")
    engine.equals()
    assert engine.display_text == "34"


def test_division_by_zero_raises() -> None:
    engine = StandardEngine()
    engine.input_digit("9")
    engine.set_operator(Operator.DIV)
    engine.input_digit("0")
    try:
        engine.equals()
        assert False, "Expected DivisionByZeroError"
    except DivisionByZeroError:
        assert True


def test_sqrt_negative_raises() -> None:
    engine = StandardEngine()
    engine.input_digit("9")
    engine.toggle_sign()
    try:
        engine.sqrt()
        assert False, "Expected InvalidInputError"
    except InvalidInputError:
        assert True


def test_percent_with_accumulator() -> None:
    engine = StandardEngine()
    engine.input_digit("2")
    engine.input_digit("0")
    engine.set_operator(Operator.ADD)
    engine.input_digit("1")
    engine.input_digit("0")
    engine.percent()
    engine.equals()
    assert engine.display_text == "22"
