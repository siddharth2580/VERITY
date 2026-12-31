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
        self.locals: Dict[str, str] = {}   # name -> alloca reg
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
        self.emit("declare i32 @printf(i8*, ...)")
        self.emit("@.fmt = private unnamed_addr constant [4 x i8] c\"%d\\0A\\00\"")
        for fn in prog.functions:
            self.gen_fn(fn)
        return "\n".join(self.lines) + "\n"

    def gen_fn(self, fn: FuncDecl):
        # map VERITY types -> LLVM
        def ty(t):
            return "i1" if t == "Bool" else "i32"

        ret = ty(fn.ret_type)
        params = ", ".join(f"{ty(p.type)} %{p.name}" for p in fn.params)
        self.emit(f"define {ret} @{fn.name}({params}) {{")
        self.emit("entry:")
        self.locals = {}
        # allocas
        for p in fn.params:
            self.emit(f"  %{p.name}.addr = alloca {ty(p.type)}")
            self.emit(f"  store {ty(p.type)} %{p.name}, {ty(p.type)}* %{p.name}.addr")
            self.locals[p.name] = f"%{p.name}.addr"
        for st in fn.body:
            self.gen_stmt(st, fn)
        # fallback return 0
        self.emit(f"  ret {ret} 0")
        self.emit("}")
        self.emit("")

    def gen_stmt(self, s, fn):
        if isinstance(s, LetStmt):
            val = self.gen_expr(s.value, fn)
            ty = "i1" if s.type == "Bool" else "i32"
            addr = f"%{s.name}.addr"
            self.emit(f"  {addr} = alloca {ty}")
            self.emit(f"  store {ty} {val}, {ty}* {addr}")
            self.locals[s.name] = addr
            return
        if isinstance(s, ReturnStmt):
            val = self.gen_expr(s.value, fn)
            ty = "i1" if fn.ret_type == "Bool" else "i32"
            self.emit(f"  ret {ty} {val}")
            return
        if isinstance(s, (RequireStmt, AssertStmt)):
            cond = self.gen_expr(s.cond, fn)
            ok = self.new_label("ok")
            self.emit(f"  br i1 {cond}, label %{ok}, label %trap")
            self.emit(f"trap:")
            self.emit(f"  call i32 (i8*, ...) @printf(i8* getelementptr inbounds ([4 x i8], [4 x i8]* @.fmt, i32 0, i32 0), i32 -1)")
            self.emit(f"  ret i32 1")
            self.emit(f"{ok}:")
            return
        if isinstance(s, IfStmt):
            cond = self.gen_expr(s.cond, fn)
            then_l = self.new_label("then")
            else_l = self.new_label("else")
            end_l = self.new_label("end")
            self.emit(f"  br i1 {cond}, label %{then_l}, label %{else_l}")
            self.emit(f"{then_l}:")
            for st in s.then_body:
                self.gen_stmt(st, fn)
            self.emit(f"  br label %{end_l}")
            self.emit(f"{else_l}:")
            for st in s.else_body:
                self.gen_stmt(st, fn)
            self.emit(f"  br label %{end_l}")
            self.emit(f"{end_l}:")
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
            addr = self.locals.get(e.name)
            if addr is None:
                return "0"
            ty = self.type_of_var(e.name, fn)
            r = self.new_tmp()
            self.emit(f"  {r} = load {ty}, {ty}* {addr}")
            return r
        if isinstance(e, UnaryOp):
            v = self.gen_expr(e.operand, fn)
            r = self.new_tmp()
            if e.op == "-":
                self.emit(f"  {r} = sub i32 0, {v}")
            else:
                self.emit(f"  {r} = xor i1 {v}, true")
            return r
        if isinstance(e, BinOp):
            l = self.gen_expr(e.left, fn)
            rgt = self.gen_expr(e.right, fn)
            op = e.op
            r = self.new_tmp()
            if op == "+":
                self.emit(f"  {r} = add i32 {l}, {rgt}")
            elif op == "-":
                self.emit(f"  {r} = sub i32 {l}, {rgt}")
            elif op == "*":
                self.emit(f"  {r} = mul i32 {l}, {rgt}")
            elif op == "/":
                self.emit(f"  {r} = sdiv i32 {l}, {rgt}")
            elif op == "<":
                self.emit(f"  {r} = icmp slt i32 {l}, {rgt}")
            elif op == "<=":
                self.emit(f"  {r} = icmp sle i32 {l}, {rgt}")
            elif op == ">":
                self.emit(f"  {r} = icmp sgt i32 {l}, {rgt}")
            elif op == ">=":
                self.emit(f"  {r} = icmp sge i32 {l}, {rgt}")
            elif op == "==":
                self.emit(f"  {r} = icmp eq i32 {l}, {rgt}")
            elif op == "!=":
                self.emit(f"  {r} = icmp ne i32 {l}, {rgt}")
            elif op == "&&":
                self.emit(f"  {r} = and i1 {l}, {rgt}")
            elif op == "||":
                self.emit(f"  {r} = or i1 {l}, {rgt}")
            return r
        if isinstance(e, Call):
            args = [self.gen_expr(a, fn) for a in e.args]
            fdecl = self.funcs.get(e.name)
            ret_ty = "i1" if (fdecl and fdecl.ret_type == "Bool") else "i32"
            arg_types = []
            if fdecl:
                arg_types = ["i1" if p.type == "Bool" else "i32" for p in fdecl.params]
            arg_str = ", ".join(f"{t} {v}" for t, v in zip(arg_types, args))
            r = self.new_tmp()
            self.emit(f"  {r} = call {ret_ty} @{e.name}({arg_str})")
            return r
        return "0"

    def type_of_var(self, name, fn):
        for p in fn.params:
            if p.name == name:
                return "i1" if p.type == "Bool" else "i32"
        # search let statements in body recursively (simple)
        for s in fn.body:
            if isinstance(s, LetStmt) and s.name == name:
                return "i1" if s.type == "Bool" else "i32"
        return "i32"