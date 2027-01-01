"""LLVM IR generator for VERITY V1 (Int/Bool subset)."""
from typing import Dict, List
from .ast_nodes import (
    Program, FuncDecl, LetStmt, ReturnStmt, RequireStmt, AssertStmt,
    IfStmt, ExprStmt, IntLit, BoolLit, Ident, UnaryOp, BinOp, Call,
)


class LLVMCodegen:
    def __init__(self):
        self.lines: List[str] = []
        self.tmp = 0
        self.label = 0
        self.locals: Dict[str, str] = {}   # name -> (alloca reg, llvm type)
        self.funcs: Dict[str, FuncDecl] = {}

    def new_tmp(self):
        self.tmp += 1
        return f"%t{self.tmp}"

    def new_label(self, p="L"):
        self.label += 1
        return f"{p}{self.label}"

    def emit(self, s):
        self.lines.append(s)

    def generate(self, prog: Program) -> str:
        for fn in prog.functions:
            self.funcs[fn.name] = fn
        self.emit("; VERITY generated LLVM IR")
        self.emit("declare void @exit(i32)")
        self.emit("declare i32 @puts(i8*)")
        self.emit('@.fail = private unnamed_addr constant [21 x i8] c"VERITY: check failed\\00"')
        for fn in prog.functions:
            self.gen_fn(fn)
        # C entry point: Int is 64-bit, the process exit code is 32-bit
        self.emit("define i32 @main() {")
        self.emit("  %r = call i64 @vty.main()")
        self.emit("  %c = trunc i64 %r to i32")
        self.emit("  ret i32 %c")
        self.emit("}")
        return "\n".join(self.lines) + "\n"

    @staticmethod
    def ty(t):
        return "i1" if t == "Bool" else "i64"

    def declare(self, name, ty, value):
        self.tmp += 1
        addr = f"%v.{name}.{self.tmp}"
        self.emit(f"  {addr} = alloca {ty}")
        self.emit(f"  store {ty} {value}, {ty}* {addr}")
        self.locals[name] = (addr, ty)

    def guard(self, cond):
        """Stop the whole program if cond is false."""
        ok, fail = self.new_label("ok"), self.new_label("fail")
        self.emit(f"  br i1 {cond}, label %{ok}, label %{fail}")
        self.emit(f"{fail}:")
        self.emit("  call i32 @puts(i8* getelementptr inbounds ([21 x i8], [21 x i8]* @.fail, i32 0, i32 0))")
        self.emit("  call void @exit(i32 1)")
        self.emit("  unreachable")
        self.emit(f"{ok}:")

    def gen_fn(self, fn: FuncDecl):
        ret = self.ty(fn.ret_type)
        params = ", ".join(f"{self.ty(p.type)} %p.{p.name}" for p in fn.params)
        self.emit(f"define {ret} @vty.{fn.name}({params}) {{")
        self.emit("entry:")
        self.locals = {}
        for p in fn.params:
            self.declare(p.name, self.ty(p.type), f"%p.{p.name}")
        for st in fn.body:
            self.gen_stmt(st, fn)
        self.emit(f"  ret {ret} 0")
        self.emit("}")
        self.emit("")

    def gen_stmt(self, s, fn):
        if isinstance(s, LetStmt):
            self.declare(s.name, self.ty(s.type), self.gen_expr(s.value, fn))
            return
        if isinstance(s, ReturnStmt):
            val = self.gen_expr(s.value, fn)
            ty = self.ty(fn.ret_type)
            self.emit(f"  ret {ty} {val}")
            return
        if isinstance(s, (RequireStmt, AssertStmt)):
            self.guard(self.gen_expr(s.cond, fn))
            return
        if isinstance(s, IfStmt):
            cond = self.gen_expr(s.cond, fn)
            then_l = self.new_label("then")
            else_l = self.new_label("else")
            end_l = self.new_label("end")
            self.emit(f"  br i1 {cond}, label %{then_l}, label %{else_l}")
            self.emit(f"{then_l}:")
            outer = dict(self.locals)
            for st in s.then_body:
                self.gen_stmt(st, fn)
            self.emit(f"  br label %{end_l}")
            self.emit(f"{else_l}:")
            self.locals = dict(outer)
            for st in s.else_body:
                self.gen_stmt(st, fn)
            self.emit(f"  br label %{end_l}")
            self.emit(f"{end_l}:")
            self.locals = outer
            return
        if isinstance(s, ExprStmt):
            self.gen_expr(s.expr, fn)
            return

    def gen_expr(self, e, fn) -> str:
        if isinstance(e, IntLit):
            return str(e.value)
        if isinstance(e, BoolLit):
            return "1" if e.value else "0"
        if isinstance(e, Ident):
            addr, ty = self.locals[e.name]
            r = self.new_tmp()
            self.emit(f"  {r} = load {ty}, {ty}* {addr}")
            return r
        if isinstance(e, UnaryOp):
            v = self.gen_expr(e.operand, fn)
            r = self.new_tmp()
            if e.op == "-":
                self.emit(f"  {r} = sub i64 0, {v}")
            else:
                self.emit(f"  {r} = xor i1 {v}, true")
            return r
        if isinstance(e, BinOp):
            l = self.gen_expr(e.left, fn)
            rgt = self.gen_expr(e.right, fn)
            op = e.op
            if op == "/":
                self.guard_division(l, rgt)
            cmp_ty = "i1" if self.is_bool(e.left) else "i64"
            r = self.new_tmp()
            if op == "+":
                self.emit(f"  {r} = add i64 {l}, {rgt}")
            elif op == "-":
                self.emit(f"  {r} = sub i64 {l}, {rgt}")
            elif op == "*":
                self.emit(f"  {r} = mul i64 {l}, {rgt}")
            elif op == "/":
                self.emit(f"  {r} = sdiv i64 {l}, {rgt}")
            elif op == "<":
                self.emit(f"  {r} = icmp slt i64 {l}, {rgt}")
            elif op == "<=":
                self.emit(f"  {r} = icmp sle i64 {l}, {rgt}")
            elif op == ">":
                self.emit(f"  {r} = icmp sgt i64 {l}, {rgt}")
            elif op == ">=":
                self.emit(f"  {r} = icmp sge i64 {l}, {rgt}")
            elif op == "==":
                self.emit(f"  {r} = icmp eq {cmp_ty} {l}, {rgt}")
            elif op == "!=":
                self.emit(f"  {r} = icmp ne {cmp_ty} {l}, {rgt}")
            elif op == "&&":
                self.emit(f"  {r} = and i1 {l}, {rgt}")
            elif op == "||":
                self.emit(f"  {r} = or i1 {l}, {rgt}")
            return r
        if isinstance(e, Call):
            args = [self.gen_expr(a, fn) for a in e.args]
            fdecl = self.funcs.get(e.name)
            ret_ty = "i1" if (fdecl and fdecl.ret_type == "Bool") else "i64"
            arg_types = []
            if fdecl:
                arg_types = [self.ty(p.type) for p in fdecl.params]
            arg_str = ", ".join(f"{t} {v}" for t, v in zip(arg_types, args))
            r = self.new_tmp()
            self.emit(f"  {r} = call {ret_ty} @vty.{e.name}({arg_str})")
            return r
        return "0"

    def guard_division(self, l, r):
        """Division by zero and MIN / -1 are undefined in LLVM: stop instead."""
        nz, a, b, c, ok = (self.new_tmp() for _ in range(5))
        self.emit(f"  {nz} = icmp ne i64 {r}, 0")
        self.emit(f"  {a} = icmp eq i64 {l}, -9223372036854775808")
        self.emit(f"  {b} = icmp eq i64 {r}, -1")
        self.emit(f"  {c} = and i1 {a}, {b}")
        self.emit(f"  {ok} = xor i1 {c}, true")
        both = self.new_tmp()
        self.emit(f"  {both} = and i1 {nz}, {ok}")
        self.guard(both)

    def is_bool(self, e):
        if isinstance(e, BoolLit):
            return True
        if isinstance(e, Ident):
            return self.locals[e.name][1] == "i1"
        if isinstance(e, Call):
            return self.funcs[e.name].ret_type == "Bool"
        if isinstance(e, UnaryOp):
            return e.op == "!"
        if isinstance(e, BinOp):
            return e.op not in ("+", "-", "*", "/")
        return False