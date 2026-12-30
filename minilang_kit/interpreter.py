"""Interpreter for MiniLang (Task 4).

evaluate(node, env, scope) is a direct coding of the big-step rules in
Appendix B of the report:  env |- e => v.

env maps a name to its value: a Python int, a Python bool, or a Closure
for a function. Environments are never changed in place; a new binding
makes a new dict, so going back to an outer scope needs no clean-up.

scope is 'static' or 'dynamic'. The only place it matters is Call.
"""
from dataclasses import dataclass

from .ast_nodes import (BinOp, Bool, Call, FunDef, If, Let, Max, Node, Not,
                        Num, Var)
from .errors import RuntimeErrorML


@dataclass
class Closure:
    """A function value: the parameter, the body, and the environment that
    existed where the function was defined."""
    param: str
    body: Node
    env: dict


# ---- helpers for values ----

def _int(value, where: str) -> int:
    # bool is a subclass of int in Python, so isinstance() is not enough.
    if type(value) is not int:
        raise RuntimeErrorML(f"{where} needs an integer")
    return value


def _bool(value, where: str) -> bool:
    if type(value) is not bool:
        raise RuntimeErrorML(f"{where} needs a boolean")
    return value


def _divide(a: int, b: int) -> int:
    """Integer division rounding toward zero: (0 - 7) / 2 is -3."""
    if b == 0:
        raise RuntimeErrorML("division by zero")
    quotient = abs(a) // abs(b)
    return quotient if (a < 0) == (b < 0) else -quotient


def _modulo(a: int, b: int) -> int:
    """Remainder of the division above. It takes the sign of a."""
    if b == 0:
        raise RuntimeErrorML("modulo by zero")
    return a - b * _divide(a, b)


def _power(a: int, b: int) -> int:
    if b < 0:
        raise RuntimeErrorML("negative exponent")
    return a ** b


# ---- the evaluator ----

def evaluate(node: Node, env: dict, scope: str):
    match node:
        case Num(value) | Bool(value):
            return value

        case Var(name):
            if name not in env:
                raise RuntimeErrorML(f"unbound variable '{name}'")
            return env[name]

        case BinOp("and", left, right):
            # short-circuit: the right side is skipped if the left is false
            if not _bool(evaluate(left, env, scope), "'and'"):
                return False
            return _bool(evaluate(right, env, scope), "'and'")

        case BinOp("or", left, right):
            if _bool(evaluate(left, env, scope), "'or'"):
                return True
            return _bool(evaluate(right, env, scope), "'or'")

        case BinOp(op, left, right):
            a = _int(evaluate(left, env, scope), f"'{op}'")
            b = _int(evaluate(right, env, scope), f"'{op}'")
            if op == "+":
                return a + b
            if op == "-":
                return a - b
            if op == "*":
                return a * b
            if op == "/":
                return _divide(a, b)
            if op == "%":
                return _modulo(a, b)
            if op == "^":
                return _power(a, b)
            if op == "<":
                return a < b
            if op == "==":
                return a == b
            raise RuntimeErrorML(f"unknown operator '{op}'")

        case Not(expr):
            return not _bool(evaluate(expr, env, scope), "'not'")

        case Max(left, right):
            a = _int(evaluate(left, env, scope), "'max'")
            b = _int(evaluate(right, env, scope), "'max'")
            return a if a >= b else b

        case Let(name, value, body):
            bound = evaluate(value, env, scope)
            return evaluate(body, {**env, name: bound}, scope)

        case If(cond, then_branch, else_branch):
            if _bool(evaluate(cond, env, scope), "condition of 'if'"):
                return evaluate(then_branch, env, scope)
            return evaluate(else_branch, env, scope)

        case FunDef(name, param, body, rest):
            # Save the current environment inside the function value.
            # The closure does not contain 'name' itself: no recursion.
            closure = Closure(param, body, env)
            return evaluate(rest, {**env, name: closure}, scope)

        case Call(name, arg):
            function = env.get(name)
            if not isinstance(function, Closure):
                raise RuntimeErrorML(f"'{name}' is not a function")
            argument = _int(evaluate(arg, env, scope), f"argument of '{name}'")
            if scope == "static":
                # body runs in the environment of the DEFINITION
                call_env = {**function.env, function.param: argument}
            else:
                # body runs in the environment of the CALL
                call_env = {**env, function.param: argument}
            return evaluate(function.body, call_env, scope)

    raise RuntimeErrorML(f"cannot evaluate {type(node).__name__}")


def format_value(value) -> str:
    """Print values as required: 7, true or false."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
