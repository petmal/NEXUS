"""Stateless exact arithmetic on player-supplied numbers."""

import ast
from fractions import Fraction
from math import floor
import operator

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def calculate(expression: str) -> dict:
    if not isinstance(expression, str) or not expression.strip() or len(expression) > 4096:
        raise ValueError("enter between 1 and 4096 characters of arithmetic")
    try:
        tree = ast.parse(expression.strip())
    except (SyntaxError, RecursionError) as exc:
        raise ValueError("invalid arithmetic syntax") from exc
    if sum(1 for _ in ast.walk(tree)) > 512:
        raise ValueError("calculation is too large")
    names = {}

    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            result = Fraction(node.value)
        elif isinstance(node, ast.Name) and node.id in names:
            result = names[node.id]
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            child = value(node.operand)
            result = -child if isinstance(node.op, ast.USub) else child
        elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
            result = OPS[type(node.op)](value(node.left), value(node.right))
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "floor"
            and len(node.args) == 1
            and not node.keywords
        ):
            result = Fraction(floor(value(node.args[0])))
        else:
            raise ValueError("use integers, local names, +, -, *, /, parentheses and floor(x)")
        if max(result.numerator.bit_length(), result.denominator.bit_length()) > 4096:
            raise ValueError("arithmetic result exceeds 4096 bits")
        return result

    result = None
    for statement in tree.body:
        if (
            isinstance(statement, ast.Assign)
            and len(statement.targets) == 1
            and isinstance(statement.targets[0], ast.Name)
        ):
            name = statement.targets[0].id
            if name == "floor":
                raise ValueError("floor is reserved")
            names[name] = result = value(statement.value)
        elif isinstance(statement, ast.Expr):
            result = value(statement.value)
        else:
            raise ValueError("use an expression or a local assignment")
    if result is None:
        raise ValueError("enter an arithmetic expression")
    return {"result": str(result), "values": {k: str(v) for k, v in names.items()}}
