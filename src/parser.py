"""Recursive-descent parser for VERITY V1."""
from typing import List
from .lexer import Token
from .ast_nodes import (
    Program, FuncDecl, Param, LetStmt, ReturnStmt, RequireStmt,
    AssertStmt, IfStmt, ExprStmt, IntLit, BoolLit, Ident,
    UnaryOp, BinOp, Call,
)
from .diagnostics import DiagnosticBag


class Parser:
    def __init__(self, tokens: List[Token], filename="", bag: DiagnosticBag = None):
        self.toks = tokens
        self.i = 0
        self.file = filename
        self.bag = bag

    def cur(self) -> Token:
        return self.toks[self.i]

    def peek(self, k=1) -> Token:
        j = self.i + k
        return self.toks[j] if j < len(self.toks) else self.toks[-1]

    def eat(self, kind=None):
        t = self.cur()
        if kind is not None and t.kind != kind:
            self.err(f"Expected {kind!r} but got {t.kind!r}", t)
            return t
        self.i += 1
        return t

    def err(self, msg, tok: Token, code="E_PARSE"):
        if self.bag is not None:
            self.bag.add(code, msg, tok.line, tok.col, self.file,
                         "Check syntax near this token.")

    def parse_program(self) -> Program:
        prog = Program()
        while self.cur().kind != "EOF":
            if self.cur().kind != "fn":
                self.err("Expected 'fn' at top level", self.cur())
                self.i += 1
                continue
            prog.functions.append(self.parse_fn())
        return prog

    def parse_fn(self) -> FuncDecl:
        t = self.eat("fn")
        name = self.eat("IDENT").value
        self.eat("(")
        params = []
        if self.cur().kind != ")":
            params.append(self.parse_param())
            while self.cur().kind == ",":
                self.eat(",")
                params.append(self.parse_param())
        self.eat(")")
        self.eat("->")
        ret = self.eat().value  # Int / Bool
        body = self.parse_block()
        return FuncDecl(name, params, ret, body, t.line, t.col)

    def parse_param(self) -> Param:
        name_t = self.eat("IDENT")
        self.eat(":")
        ty = self.eat().value
        return Param(name_t.value, ty, name_t.line, name_t.col)

    def parse_block(self) -> List:
        self.eat("{")
        stmts = []
        while self.cur().kind not in ("}", "EOF"):
            stmts.append(self.parse_stmt())
        self.eat("}")
        return stmts

    def parse_stmt(self):
        k = self.cur().kind
        if k == "let":
            t = self.eat("let")
            name = self.eat("IDENT").value
            self.eat(":")
            ty = self.eat().value
            self.eat("=")
            val = self.parse_expr()
            self.eat(";")
            return LetStmt(name, ty, val, t.line, t.col)
        if k == "return":
            t = self.eat("return")
            val = self.parse_expr()
            self.eat(";")
            return ReturnStmt(val, t.line, t.col)
        if k == "require":
            t = self.eat("require")
            c = self.parse_expr()
            self.eat(";")
            return RequireStmt(c, t.line, t.col)
        if k == "assert":
            t = self.eat("assert")
            c = self.parse_expr()
            self.eat(";")
            return AssertStmt(c, t.line, t.col)
        if k == "if":
            t = self.eat("if")
            c = self.parse_expr()
            then_b = self.parse_block()
            else_b = []
            if self.cur().kind == "else":
                self.eat("else")
                else_b = self.parse_block()
            return IfStmt(c, then_b, else_b, t.line, t.col)
        # expression statement
        t = self.cur()
        e = self.parse_expr()
        self.eat(";")
        return ExprStmt(e, t.line, t.col)

    # ---- expressions: precedence climbing ----
    def parse_expr(self):
        return self.parse_or()

    def parse_or(self):
        left = self.parse_and()
        while self.cur().kind == "||":
            op = self.eat().value
            right = self.parse_and()
            left = BinOp(op, left, right, left.line, left.col)
        return left

    def parse_and(self):
        left = self.parse_cmp()
        while self.cur().kind == "&&":
            op = self.eat().value
            right = self.parse_cmp()
            left = BinOp(op, left, right, left.line, left.col)
        return left

    def parse_cmp(self):
        left = self.parse_add()
        while self.cur().kind in ("==", "!=", "<", "<=", ">", ">="):
            op = self.eat().value
            right = self.parse_add()
            left = BinOp(op, left, right, left.line, left.col)
        return left

    def parse_add(self):
        left = self.parse_mul()
        while self.cur().kind in ("+", "-"):
            op = self.eat().value
            right = self.parse_mul()
            left = BinOp(op, left, right, left.line, left.col)
        return left

    def parse_mul(self):
        left = self.parse_unary()
        while self.cur().kind in ("*", "/"):
            op = self.eat().value
            right = self.parse_unary()
            left = BinOp(op, left, right, left.line, left.col)
        return left

    def parse_unary(self):
        if self.cur().kind in ("-", "!"):
            t = self.eat()
            op = t.value
            operand = self.parse_unary()
            return UnaryOp(op, operand, t.line, t.col)
        return self.parse_primary()

    def parse_primary(self):
        t = self.cur()
        if t.kind == "INT":
            self.i += 1
            return IntLit(int(t.value), t.line, t.col)
        if t.kind == "true":
            self.i += 1
            return BoolLit(True, t.line, t.col)
        if t.kind == "false":
            self.i += 1
            return BoolLit(False, t.line, t.col)
        if t.kind == "IDENT":
            self.i += 1
            if self.cur().kind == "(":
                self.eat("(")
                args = []
                if self.cur().kind != ")":
                    args.append(self.parse_expr())
                    while self.cur().kind == ",":
                        self.eat(",")
                        args.append(self.parse_expr())
                self.eat(")")
                return Call(t.value, args, t.line, t.col)
            return Ident(t.value, t.line, t.col)
        if t.kind == "(":
            self.eat("(")
            e = self.parse_expr()
            self.eat(")")
            return e
        self.err(f"Unexpected token {t.kind!r} in expression", t)
        self.i += 1
        return IntLit(0, t.line, t.col)