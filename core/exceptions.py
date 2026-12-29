class CalculatorError(Exception):
    """Error base del dominio de la calculadora."""


class InvalidInputError(CalculatorError):
    """Entrada inválida."""


class DivisionByZeroError(CalculatorError):
    """División por cero."""


class UnsupportedFeatureError(CalculatorError):
    """Funcionalidad aún no disponible."""
