"""Type checker for MiniLang (Task 3).

This follows the attribute grammar in Appendix A of the report.

    env   inherited attribute: passed DOWN as the second argument.
          It maps each name in scope to its type.
    type  synthesised attribute: passed UP as the return value.

A type is one of three strings: "int", "bool" or "int -> int".
The last one is only ever attached to a function name.
"""
from .ast_nodes import (BinOp, Bool, Call, FunDef, If, Let, Max, Node, Not,
                        Num, Var)
from .errors import TypeCheckError

INT, BOOL, FUN = "int", "bool", "int -> int"

# operator -> (type both operands must have, type of the result)
BINARY_RULES = {
    "+": (INT, INT), "-": (INT, INT), "*": (INT, INT), "/": (INT, INT),
    "^": (INT, INT),
    "%": (INT, INT),                      # construct A
    "<": (INT, BOOL), "==": (INT, BOOL),
    "and": (BOOL, BOOL), "or": (BOOL, BOOL),
}


def type_of(node: Node, env: dict[str, str]) -> str:
    match node:
        case Num():
            return INT

        case Bool():
            return BOOL

        case Var(name):
            if name not in env:
                raise TypeCheckError(f"undeclared variable '{name}'")
            if env[name] == FUN:
                raise TypeCheckError(
                    f"function '{name}' is used as a value; it must be called")
            return env[name]

        case BinOp(op, left, right):
            operand, result = BINARY_RULES[op]
            left_type = type_of(left, env)
            right_type = type_of(right, env)
            if left_type != operand or right_type != operand:
                raise TypeCheckError(
                    f"'{op}' needs {operand} operands, "
                    f"found {left_type} and {right_type}")
            return result

        case Not(expr):
            found = type_of(expr, env)
            if found != BOOL:
                raise TypeCheckError(f"'not' needs a bool operand, found {found}")
            return BOOL

        case Max(left, right):                # construct B
            left_type = type_of(left, env)
            right_type = type_of(right, env)
            if left_type != INT or right_type != INT:
                raise TypeCheckError(
                    f"'max' needs int arguments, "
                    f"found {left_type} and {right_type}")
            return INT

        case Let(name, value, body):
            # x is visible only in the body, not in its own value
            value_type = type_of(value, env)
            return type_of(body, {**env, name: value_type})

        case If(cond, then_branch, else_branch):
            cond_type = type_of(cond, env)
            if cond_type != BOOL:
                raise TypeCheckError(
                    f"condition of 'if' must be bool, found {cond_type}")
            then_type = type_of(then_branch, env)
            else_type = type_of(else_branch, env)
            if then_type != else_type:
                raise TypeCheckError(
                    f"branches of 'if' have different types: "
                    f"{then_type} and {else_type}")
            return then_type

        case FunDef(name, param, body, rest):
            # The body sees the parameter as an int. The function's own name
            # is NOT added here, which is what makes functions non-recursive.
            body_type = type_of(body, {**env, param: INT})
            if body_type != INT:
                raise TypeCheckError(
                    f"body of function '{name}' must be int, found {body_type}")
            return type_of(rest, {**env, name: FUN})

        case Call(name, arg):
            if name not in env:
                raise TypeCheckError(f"undeclared function '{name}'")
            if env[name] != FUN:
                raise TypeCheckError(f"'{name}' is not a function")
            arg_type = type_of(arg, env)
            if arg_type != INT:
                raise TypeCheckError(
                    f"argument of '{name}' must be int, found {arg_type}")
            return INT

    raise TypeCheckError(f"unknown node {type(node).__name__}")


def check(node: Node) -> str:
    return type_of(node, {})
