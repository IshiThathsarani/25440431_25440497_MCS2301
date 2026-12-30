"""Recursive-descent parser for MiniLang (Task 2).

Group variant: d1 = 1, d2 = 7
    - '^' is left-associative
    - construct A: modulo '%', same level as '*' and '/'
    - construct B: built-in max(e1, e2), written like a function call

There is one parse_... method for each nonterminal in grammar.ebnf.
The grammar file uses left recursion to show left associativity
(for example  Add = Add "+" Mul | Mul).  A recursive-descent method
cannot call itself first without consuming a token, so each of those
rules is written here as a loop:

    Add = Mul { ("+" | "-") Mul }

The loop builds the tree to the left as it goes, so the AST still has
the same shape as the left-recursive rule.
"""
from .ast_nodes import (BinOp, Bool, Call, FunDef, If, Let, Max, Node, Not,
                        Num, Var)
from .errors import ParseError
from .lexer import Token, tokenize

# How a token kind is named in an error message.
KIND_NAMES = {"IDENT": "identifier", "INT": "integer", "EOF": "end of input"}


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ---- helpers ----

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def check(self, kind: str, value: str | None = None) -> bool:
        tok = self.peek()
        return tok.kind == kind and (value is None or tok.value == value)

    def match(self, kind: str, value: str | None = None) -> bool:
        """Consume the next token if it matches; return whether it did."""
        if self.check(kind, value):
            self.advance()
            return True
        return False

    def expect(self, kind: str, value: str | None = None) -> Token:
        """Consume the next token, or raise a parse error at its position."""
        if self.check(kind, value):
            return self.advance()
        tok = self.peek()
        wanted = value if value is not None else KIND_NAMES.get(kind, kind.lower())
        raise ParseError(tok.line, tok.col, wanted)

    def match_op(self, *ops: str) -> str | None:
        """If the next token is one of the given operators, consume it and
        return its text. Otherwise leave it alone and return None."""
        tok = self.peek()
        if tok.kind == "OP" and tok.value in ops:
            self.advance()
            return tok.value
        return None

    # ---- grammar ----

    def parse_program(self) -> Node:
        # Program = Expr
        node = self.parse_expr()
        self.expect("EOF")          # the whole input must be one expression
        return node

    def parse_expr(self) -> Node:
        # Expr = Let | If | Or
        # let and if are the lowest level. Each starts with its own keyword,
        # so one token is enough to choose.
        if self.check("KEYWORD", "let"):
            return self.parse_let()
        if self.check("KEYWORD", "if"):
            return self.parse_if()
        return self.parse_or()

    def parse_let(self) -> Node:
        # Let = "let" IDENT "=" Expr "in" Expr
        #     | "let" "fun" IDENT "(" IDENT ")" "=" Expr "in" Expr
        # Both forms begin with "let", so we read it once and then look
        # for "fun" to decide which one it is.
        self.expect("KEYWORD", "let")
        if self.match("KEYWORD", "fun"):
            name = self.expect("IDENT").value
            self.expect("OP", "(")
            param = self.expect("IDENT").value
            self.expect("OP", ")")
            self.expect("OP", "=")
            body = self.parse_expr()
            self.expect("KEYWORD", "in")
            rest = self.parse_expr()
            return FunDef(name, param, body, rest)
        name = self.expect("IDENT").value
        self.expect("OP", "=")
        value = self.parse_expr()
        self.expect("KEYWORD", "in")
        body = self.parse_expr()
        return Let(name, value, body)

    def parse_if(self) -> Node:
        # If = "if" Expr "then" Expr "else" Expr     (else is compulsory)
        self.expect("KEYWORD", "if")
        cond = self.parse_expr()
        self.expect("KEYWORD", "then")
        then_branch = self.parse_expr()
        self.expect("KEYWORD", "else")
        else_branch = self.parse_expr()
        return If(cond, then_branch, else_branch)

    def parse_or(self) -> Node:
        # Or = And { "or" And }                      left-associative
        left = self.parse_and()
        while self.match("KEYWORD", "or"):
            right = self.parse_and()
            left = BinOp("or", left, right)
        return left

    def parse_and(self) -> Node:
        # And = Not { "and" Not }                    left-associative
        left = self.parse_not()
        while self.match("KEYWORD", "and"):
            right = self.parse_not()
            left = BinOp("and", left, right)
        return left

    def parse_not(self) -> Node:
        # Not = "not" Not | Cmp                      prefix, so right recursion
        if self.match("KEYWORD", "not"):
            return Not(self.parse_not())
        return self.parse_cmp()

    def parse_cmp(self) -> Node:
        # Cmp = Add [ ("<" | "==") Add ]             non-associative
        # There is no loop here, so "1 < 2 < 3" stops after "1 < 2" and the
        # second "<" is reported as a parse error by whoever called us.
        left = self.parse_add()
        op = self.match_op("<", "==")
        if op is not None:
            right = self.parse_add()
            return BinOp(op, left, right)
        return left

    def parse_add(self) -> Node:
        # Add = Mul { ("+" | "-") Mul }              left-associative
        left = self.parse_mul()
        while (op := self.match_op("+", "-")) is not None:
            right = self.parse_mul()
            left = BinOp(op, left, right)
        return left

    def parse_mul(self) -> Node:
        # Mul = Pow { ("*" | "/" | "%") Pow }        left-associative
        # '%' is construct A. It sits in the same loop as '*' and '/', which
        # gives it the same precedence and associativity.
        left = self.parse_pow()
        while (op := self.match_op("*", "/", "%")) is not None:
            right = self.parse_pow()
            left = BinOp(op, left, right)
        return left

    def parse_pow(self) -> Node:
        # Pow = Atom { "^" Atom }                    left-associative (d1 odd)
        # 2 ^ 3 ^ 2 becomes (^ (^ 2 3) 2) = 64. For a right-associative '^'
        # this would have been  Atom [ "^" Pow ]  with a recursive call.
        left = self.parse_atom()
        while self.match("OP", "^"):
            right = self.parse_atom()
            left = BinOp("^", left, right)
        return left

    def parse_atom(self) -> Node:
        # Atom = INT | "true" | "false"
        #      | IDENT | IDENT "(" Expr ")"
        #      | "max" "(" Expr "," Expr ")"
        #      | "(" Expr ")"
        tok = self.peek()
        if tok.kind == "INT":
            self.advance()
            return Num(int(tok.value))
        if self.match("KEYWORD", "true"):
            return Bool(True)
        if self.match("KEYWORD", "false"):
            return Bool(False)
        if self.match("KEYWORD", "max"):          # construct B
            self.expect("OP", "(")
            first = self.parse_expr()
            self.expect("OP", ",")
            second = self.parse_expr()
            self.expect("OP", ")")
            return Max(first, second)
        if tok.kind == "IDENT":
            self.advance()
            if self.match("OP", "("):             # f(e) is a call
                arg = self.parse_expr()
                self.expect("OP", ")")
                return Call(tok.value, arg)
            return Var(tok.value)                 # otherwise a variable
        if self.match("OP", "("):
            inner = self.parse_expr()
            self.expect("OP", ")")
            return inner                          # brackets leave no node
        raise ParseError(tok.line, tok.col, "expression")


def parse(source: str) -> Node:
    return Parser(tokenize(source)).parse_program()
