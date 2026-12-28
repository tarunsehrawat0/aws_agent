
import ast
import operator


# Only allow these mathematical operations.
ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def calculate(expression: str) -> float:
    """
    Safely evaluate a basic mathematical expression.
    Does not use Python eval().
    """

    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Expression cannot be empty.")

    if len(expression) > 200:
        raise ValueError("Expression is too long.")

    try:
        tree = ast.parse(expression, mode="eval")
        result = _evaluate(tree.body)

        if isinstance(result, bool) or not isinstance(result, (int, float)):
            raise ValueError("Invalid calculation result.")

        if abs(result) > 1e100:
            raise ValueError("Result is too large.")

        return result

    except ZeroDivisionError:
        raise ValueError("Cannot divide by zero.")

    except (SyntaxError, OverflowError):
        raise ValueError("Invalid mathematical expression.")


def _evaluate(node):

    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("Only numbers are allowed.")
        return node.value

    if isinstance(node, ast.BinOp):
        operation = ALLOWED_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Operation is not allowed.")

        left = _evaluate(node.left)
        right = _evaluate(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent is too large.")

        result = operation(left, right)

        if not isinstance(result, (int, float)):
            raise ValueError("Invalid result.")

        if abs(result) > 1e100:
            raise ValueError("Result is too large.")

        return result

    if isinstance(node, ast.UnaryOp):
        operation = ALLOWED_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Operation is not allowed.")

        return operation(_evaluate(node.operand))

    raise ValueError("Unsupported mathematical expression.")
