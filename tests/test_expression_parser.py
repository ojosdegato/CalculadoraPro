from core.exceptions import InvalidInputError
from core.expression_parser import AngleMode, SafeExpressionParser


def test_parser_simple_expression() -> None:
    parser = SafeExpressionParser()
    result = parser.evaluate("(2 + 3) * 4")
    assert str(result) == "20"


def test_parser_rejects_function_calls() -> None:
    parser = SafeExpressionParser()
    try:
        parser.evaluate("__import__('os').system('echo hacked')")
        assert False, "Expected InvalidInputError"
    except InvalidInputError:
        assert True


def test_parser_allows_scientific_expression() -> None:
    parser = SafeExpressionParser()
    result = parser.evaluate("sin(pi/2) + 2^3")
    assert str(result).startswith("9")


def test_parser_rejects_non_integer_power() -> None:
    parser = SafeExpressionParser()
    try:
        parser.evaluate("9^0.5")
        assert False, "Expected InvalidInputError"
    except InvalidInputError:
        assert True


def test_parser_degree_mode_trigonometry() -> None:
    parser = SafeExpressionParser()
    result = parser.evaluate("sin(90)", angle_mode=AngleMode.DEG)
    assert str(result).startswith("1")


def test_parser_factorial_and_mod() -> None:
    parser = SafeExpressionParser()
    result = parser.evaluate("fact(5) % 7")
    assert str(result) == "1"


def test_parser_inverse_trigonometry_in_degrees() -> None:
    parser = SafeExpressionParser()
    result = parser.evaluate("asin(1)", angle_mode=AngleMode.DEG)
    assert str(result).startswith("90")


def test_parser_hyperbolic_functions() -> None:
    parser = SafeExpressionParser()
    result = parser.evaluate("cosh(0)+tanh(0)")
    assert str(result).startswith("1")


def test_parser_supports_ans_variable() -> None:
    parser = SafeExpressionParser()
    result = parser.evaluate("ans + 2", variables={"ans": parser.evaluate("5")})
    assert str(result) == "7"


def test_parser_inverse_hyperbolic_functions() -> None:
    parser = SafeExpressionParser()
    result = parser.evaluate("asinh(0)+acosh(1)+atanh(0)")
    assert str(result).startswith("0")


def test_parser_scientific_notation_literal() -> None:
    parser = SafeExpressionParser()
    result = parser.evaluate("1e3 + 2")
    assert str(result) == "1002.0"
