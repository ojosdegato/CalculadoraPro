from __future__ import annotations

import ast
import math
from decimal import DivisionByZero
from decimal import Decimal
from enum import Enum
from typing import Mapping

from core.exceptions import DivisionByZeroError, InvalidInputError
from core.precision import DECIMAL_CONTEXT

ALLOWED_BIN_OPS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod)
ALLOWED_UNARY_OPS = (ast.UAdd, ast.USub)
ALLOWED_FUNCTIONS = {
    "ln": math.log,
    "log": math.log10,
    "sqrt": math.sqrt,
    "fact": math.factorial,
    "abs": abs,
    "floor": math.floor,
    "ceil": math.ceil,
    "deg": math.degrees,
    "sinh": math.sinh,
    "cosh": math.cosh,
    "tanh": math.tanh,
    "asinh": math.asinh,
    "acosh": math.acosh,
    "atanh": math.atanh,
}
ALLOWED_CONSTANTS = {
    "pi": Decimal(str(math.pi)),
    "e": Decimal(str(math.e)),
}


class AngleMode(str, Enum):
    RAD = "rad"
    DEG = "deg"


class SafeExpressionParser:
    def evaluate(
        self,
        expression: str,
        *,
        angle_mode: AngleMode = AngleMode.RAD,
        variables: Mapping[str, Decimal] | None = None,
    ) -> Decimal:
        normalized = (
            expression.replace("×", "*")
            .replace("÷", "/")
            .replace("^", "**")
            .replace("π", "pi")
            .strip()
        )
        if not normalized:
            raise InvalidInputError("La expresión está vacía.")
        try:
            tree = ast.parse(normalized, mode="eval")
        except SyntaxError as exc:
            raise InvalidInputError("La expresión no es válida.") from exc
        try:
            return self._eval_node(tree.body, angle_mode, variables or {})
        except DivisionByZero as exc:
            raise DivisionByZeroError("No se puede dividir entre cero.") from exc
        except (ArithmeticError, ValueError, RecursionError) as exc:
            raise InvalidInputError("Resultado fuera de rango o no definido.") from exc

    def _eval_node(self, node: ast.AST, angle_mode: AngleMode, variables: Mapping[str, Decimal]) -> Decimal:
        if isinstance(node, ast.BinOp):
            if not isinstance(node.op, ALLOWED_BIN_OPS):
                raise InvalidInputError("Operación no permitida.")
            left = self._eval_node(node.left, angle_mode, variables)
            right = self._eval_node(node.right, angle_mode, variables)
            if isinstance(node.op, ast.Add):
                return DECIMAL_CONTEXT.add(left, right)
            if isinstance(node.op, ast.Sub):
                return DECIMAL_CONTEXT.subtract(left, right)
            if isinstance(node.op, ast.Mult):
                return DECIMAL_CONTEXT.multiply(left, right)
            if isinstance(node.op, ast.Pow):
                if right != right.to_integral_value():
                    raise InvalidInputError("El exponente debe ser un entero.")
                return DECIMAL_CONTEXT.power(left, int(right))
            if isinstance(node.op, ast.Mod):
                return DECIMAL_CONTEXT.remainder(left, right)
            return DECIMAL_CONTEXT.divide(left, right)

        if isinstance(node, ast.UnaryOp):
            if not isinstance(node.op, ALLOWED_UNARY_OPS):
                raise InvalidInputError("Operación unaria no permitida.")
            value = self._eval_node(node.operand, angle_mode, variables)
            if isinstance(node.op, ast.UAdd):
                return value
            return DECIMAL_CONTEXT.multiply(value, Decimal("-1"))

        if isinstance(node, ast.Constant) and isinstance(node.value, int | float) and not isinstance(node.value, bool):
            return DECIMAL_CONTEXT.create_decimal(str(node.value))

        if isinstance(node, ast.Name):
            if node.id in ALLOWED_CONSTANTS:
                return ALLOWED_CONSTANTS[node.id]
            if node.id in variables:
                return variables[node.id]
            raise InvalidInputError("Constante no permitida.")

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            function_name = node.func.id
            if function_name in {"sin", "cos", "tan", "sec", "csc", "cot"}:
                if len(node.args) != 1 or node.keywords:
                    raise InvalidInputError("Formato de función no válido.")
                argument = self._eval_node(node.args[0], angle_mode, variables)
                trig_input = float(argument)
                if angle_mode == AngleMode.DEG:
                    trig_input = math.radians(trig_input)
                if function_name in {"sec", "csc", "cot"}:
                    base = {
                        "sec": math.cos(trig_input),
                        "csc": math.sin(trig_input),
                        "cot": math.tan(trig_input),
                    }[function_name]
                    if base == 0:
                        raise InvalidInputError("Error de dominio matemático.")
                    value = 1 / base
                else:
                    trig_function = getattr(math, function_name)
                    value = trig_function(trig_input)
                return DECIMAL_CONTEXT.create_decimal(str(value))
            if function_name in {"asin", "acos", "atan"}:
                if len(node.args) != 1 or node.keywords:
                    raise InvalidInputError("Formato de función no válido.")
                argument = self._eval_node(node.args[0], angle_mode, variables)
                try:
                    trig_function = getattr(math, function_name)
                    value = trig_function(float(argument))
                except ValueError as exc:
                    raise InvalidInputError("Error de dominio matemático.") from exc
                if angle_mode == AngleMode.DEG:
                    value = math.degrees(value)
                return DECIMAL_CONTEXT.create_decimal(str(value))

            if function_name not in ALLOWED_FUNCTIONS:
                raise InvalidInputError("Función no permitida.")
            if len(node.args) != 1 or node.keywords:
                raise InvalidInputError("Formato de función no válido.")
            argument = self._eval_node(node.args[0], angle_mode, variables)
            try:
                if function_name == "fact":
                    if argument != argument.to_integral_value() or argument < 0:
                        raise InvalidInputError("El factorial requiere un entero no negativo.")
                    value = ALLOWED_FUNCTIONS[function_name](int(argument))
                else:
                    value = ALLOWED_FUNCTIONS[function_name](float(argument))
            except ValueError as exc:
                raise InvalidInputError("Error de dominio matemático.") from exc
            return DECIMAL_CONTEXT.create_decimal(str(value))

        raise InvalidInputError("Se detectó una construcción no permitida.")
