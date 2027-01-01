"""Validate generated IR with LLVM and execute it (needs llvmlite)."""
import subprocess, sys
import pytest
llvm = pytest.importorskip("llvmlite.binding")
from src.lexer import tokenize
from src.parser import Parser
from src.type_checker import TypeChecker
from src.llvm_codegen import LLVMCodegen
from src.diagnostics import DiagnosticBag

RUN = """
import sys, ctypes, llvmlite.binding as l
l.initialize_native_target(); l.initialize_native_asmprinter()
m = l.parse_assembly(sys.stdin.read()); m.verify()
e = l.create_mcjit_compiler(m, l.Target.from_default_triple().create_target_machine())
e.finalize_object()
sys.exit(ctypes.CFUNCTYPE(ctypes.c_int)(e.get_function_address("main"))())
"""

CASES = [
    ("fn main() -> Int { require true; require true; return 7; }", 7),
    ("fn f() -> Int { assert false; return 5; } fn main() -> Int { let x: Int = f(); return 0; }", 1),
    ("fn main() -> Int { if true { let b: Bool = true; if b == true { return 3; } } return 0; }", 3),
    ("fn main() -> Int { let x: Int = 5000000000; if x > 4000000000 { return 4; } return 0; }", 4),
    ("fn main() -> Int { let z: Int = 0; return 1 / z; }", 1),
    ("fn d(a: Int, b: Int) -> Int { require b != 0; return a / b; } fn main() -> Int { return d(20, 4); }", 5),
]

@pytest.mark.parametrize("src,code", CASES)
def test_run(src, code):
    bag = DiagnosticBag()
    prog = Parser(tokenize(src, "t.vty", bag), "t.vty", bag).parse_program()
    TypeChecker("t.vty", bag).check(prog)
    assert not bag.has_errors()
    ir = LLVMCodegen().generate(prog)
    res = subprocess.run([sys.executable, "-c", RUN], input=ir, text=True, capture_output=True)
    assert res.returncode == code, res.stderr