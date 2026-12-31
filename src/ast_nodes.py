"""AST node definitions for VERITY V1."""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Program:
    functions: List["FuncDecl"] = field(default_factory=list)


@dataclass
class FuncDecl:
    name: str
    params: List["Param"]
    ret_type: str
    body: List["Stmt"]
    line: int = 0
    col: int = 0


@dataclass
class Param:
    name: str
    type: str
    line: int = 0
    col: int = 0


# ---- Statements ----
@dataclass
class LetStmt:
    name: str
    type: str
    value: "Expr"
    line: int = 0
    col: int = 0


@dataclass
class ReturnStmt:
    value: "Expr"
    line: int = 0
    col: int = 0


@dataclass
class RequireStmt:
    cond: "Expr"
    line: int = 0
    col: int = 0


@dataclass
class AssertStmt:
    cond: "Expr"
    line: int = 0
    col: int = 0


@dataclass
class IfStmt:
    cond: "Expr"
    then_body: List["Stmt"]
    else_body: List["Stmt"]
    line: int = 0
    col: int = 0


@dataclass
class ExprStmt:
    expr: "Expr"
    line: int = 0
    col: int = 0


# ---- Expressions ----
@dataclass
class IntLit:
    value: int
    line: int = 0
    col: int = 0


@dataclass
class BoolLit:
    value: bool
    line: int = 0
    col: int = 0


@dataclass
class Ident:
    name: str
    line: int = 0
    col: int = 0


@dataclass
class UnaryOp:
    op: str
    operand: "Expr"
    line: int = 0
    col: int = 0


@dataclass
class BinOp:
    op: str
    left: "Expr"
    right: "Expr"
    line: int = 0
    col: int = 0


@dataclass
class Call:
    name: str
    args: List["Expr"]
    line: int = 0
    col: int = 0