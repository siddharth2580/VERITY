"""Strict type + rule checker for VERITY V1."""
from typing import Dict, List, Optional
from .ast_nodes import (
    Program, FuncDecl, LetStmt, ReturnStmt, RequireStmt, AssertStmt,
    IfStmt, ExprStmt, IntLit, BoolLit, Ident, UnaryOp, BinOp, Call,
)
from .diagnostics import DiagnosticBag

INT = "Int"
BOOL = "Bool"


class TypeChecker:
    def __init__(self, filename="", bag: DiagnosticBag = None):
        self.file = filename
        self.bag = bag
        self.funcs: Dict[str, FuncDecl] = {}
        self.scopes: List[Dict[str, str]] = []
        self.current_ret: Optional[str] = None

    def err(self, code, msg, node, hint=""):
        if self.bag is not None:
            self.bag.add(code, msg, getattr(node, "line", 0),
                         getattr(node, "col", 0), self.file, hint)

    def check(self, prog: Program):
        # collect signatures
        for fn in prog.functions:
            if fn.name in self.funcs:
                self.err("E_DUP_FUNC", f"Duplicate function '{fn.name}'", fn)
            self.funcs[fn.name] = fn
            for p in fn.params:
                if p.type not in (INT, BOOL):
                    self.err("E_UNKNOWN_TYPE", f"Unknown type '{p.type}'", p)
            if fn.ret_type not in (INT, BOOL):
                self.err("E_UNKNOWN_TYPE", f"Unknown return type '{fn.ret_type}'", fn)
        # check bodies
        for fn in prog.functions:
            self.check_fn(fn)
        if "main" not in self.funcs:
            self.err("E_NO_MAIN", "Program must define 'fn main() -> Int'", prog)
        elif self.funcs["main"].ret_type != INT:
            self.err("E_MAIN_TYPE", "main must return Int", self.funcs["main"])

    def check_fn(self, fn: FuncDecl):
        self.current_ret = fn.ret_type
        self.scopes = [{}]
        for p in fn.params:
            if p.name in self.scopes[-1]:
                self.err("E_DUP_PARAM", f"Duplicate parameter '{p.name}'", p)
            self.scopes[-1][p.name] = p.type
        for s in fn.body:
            self.check_stmt(s)
        # ensure function ends with return (simple check)
        if not fn.body or not isinstance(fn.body[-1], ReturnStmt):
            self.err("E_MISSING_RETURN",
                     f"Function '{fn.name}' must end with a return", fn)
        self.scopes = []

    def lookup(self, name) -> Optional[str]:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def check_stmt(self, s):
        if isinstance(s, LetStmt):
            if s.type not in (INT, BOOL):
                self.err("E_UNKNOWN_TYPE", f"Unknown type '{s.type}'", s)
            vt = self.check_expr(s.value)
            if vt is not None and vt != s.type:
                self.err("E_TYPE_MISMATCH",
                         f"Expected {s.type} but got {vt}", s,
                         f"Check the expression assigned to `{s.name}`.")
            if s.name in self.scopes[-1]:
                self.err("E_DUP_LET", f"Variable '{s.name}' already declared", s)
            self.scopes[-1][s.name] = s.type
            return
        if isinstance(s, ReturnStmt):
            rt = self.check_expr(s.value)
            if rt is not None and self.current_ret and rt != self.current_ret:
                self.err("E_RETURN_TYPE",
                         f"Expected return {self.current_ret} but got {rt}", s)
            return
        if isinstance(s, (RequireStmt, AssertStmt)):
            ct = self.check_expr(s.cond)
            if ct is not None and ct != BOOL:
                self.err("E_TYPE_MISMATCH",
                         f"Condition must be Bool but got {ct}", s)
            return
        if isinstance(s, IfStmt):
            ct = self.check_expr(s.cond)
            if ct is not None and ct != BOOL:
                self.err("E_TYPE_MISMATCH",
                         f"if condition must be Bool but got {ct}", s)
            self.scopes.append({})
            for st in s.then_body:
                self.check_stmt(st)
            self.scopes.pop()
            self.scopes.append({})
            for st in s.else_body:
                self.check_stmt(st)
            self.scopes.pop()
            return
        if isinstance(s, ExprStmt):
            self.check_expr(s.expr)
            return
        self.err("E_UNKNOWN_STMT", f"Unknown statement {type(s).__name__}", s)

    def check_expr(self, e) -> Optional[str]:
        if isinstance(e, IntLit):
            if e.value > 2**63 - 1:
                self.err("E_INT_RANGE", "Integer does not fit in 64 bits", e)
            return INT
        if isinstance(e, BoolLit):
            return BOOL
        if isinstance(e, Ident):
            t = self.lookup(e.name)
            if t is None:
                self.err("E_UNKNOWN_VAR", f"Unknown variable '{e.name}'", e,
                         "Declare it with 'let' before use.")
            return t
        if isinstance(e, UnaryOp):
            ot = self.check_expr(e.operand)
            if e.op == "-":
                if ot is not None and ot != INT:
                    self.err("E_TYPE_MISMATCH", f"Unary '-' expects Int, got {ot}", e)
                return INT
            if e.op == "!":
                if ot is not None and ot != BOOL:
                    self.err("E_TYPE_MISMATCH", f"Unary '!' expects Bool, got {ot}", e)
                return BOOL
            self.err("E_UNKNOWN_OP", f"Unknown unary op '{e.op}'", e)
            return None
        if isinstance(e, BinOp):
            lt = self.check_expr(e.left)
            rt = self.check_expr(e.right)
            if e.op in ("+", "-", "*", "/"):
                if lt not in (None, INT) or rt not in (None, INT):
                    self.err("E_TYPE_MISMATCH",
                             f"'{e.op}' expects Int operands, got {lt} and {rt}", e)
                return INT
            if e.op in ("<", "<=", ">", ">="):
                if lt not in (None, INT) or rt not in (None, INT):
                    self.err("E_TYPE_MISMATCH",
                             f"'{e.op}' expects Int operands, got {lt} and {rt}", e)
                return BOOL
            if e.op in ("==", "!="):
                if lt is not None and rt is not None and lt != rt:
                    self.err("E_TYPE_MISMATCH",
                             f"'{e.op}' compares different types {lt} and {rt}", e)
                return BOOL
            if e.op in ("&&", "||"):
                if lt not in (None, BOOL) or rt not in (None, BOOL):
                    self.err("E_TYPE_MISMATCH",
                             f"'{e.op}' expects Bool operands, got {lt} and {rt}", e)
                return BOOL
            self.err("E_UNKNOWN_OP", f"Unknown binary op '{e.op}'", e)
            return None
        if isinstance(e, Call):
            fn = self.funcs.get(e.name)
            if fn is None:
                self.err("E_UNKNOWN_FUNC", f"Unknown function '{e.name}'", e)
                return None
            if len(e.args) != len(fn.params):
                self.err("E_ARITY",
                         f"'{e.name}' expects {len(fn.params)} args, got {len(e.args)}", e)
            for i, (a, p) in enumerate(zip(e.args, fn.params)):
                at = self.check_expr(a)
                if at is not None and at != p.type:
                    self.err("E_ARG_TYPE",
                             f"Arg {i+1} of '{e.name}': expected {p.type}, got {at}", a)
            return fn.ret_type
        self.err("E_UNKNOWN_EXPR", f"Unknown expression {type(e).__name__}", e)
        return None