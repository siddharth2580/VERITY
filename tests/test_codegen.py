from src.lexer import tokenize
from src.parser import Parser
from src.llvm_codegen import LLVMCodegen
from src.diagnostics import DiagnosticBag


def gen(src):
    bag = DiagnosticBag()
    toks = tokenize(src, "t.vty", bag)
    prog = Parser(toks, "t.vty", bag).parse_program()
    return LLVMCodegen().generate(prog)


def test_codegen_has_main():
    ir = gen("fn main() -> Int { return 42; }")
    assert "define i32 @main" in ir
    assert "define i64 @vty.main" in ir
    assert "ret i64 42" in ir


def test_codegen_add():
    ir = gen("fn main() -> Int { let x: Int = 1 + 2; return x; }")
    assert "add i64" in ir