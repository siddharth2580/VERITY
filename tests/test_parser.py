from src.lexer import tokenize
from src.parser import Parser
from src.diagnostics import DiagnosticBag


def parse(src):
    bag = DiagnosticBag()
    toks = tokenize(src, "t.vty", bag)
    prog = Parser(toks, "t.vty", bag).parse_program()
    return prog, bag


def test_parse_fn():
    prog, bag = parse("fn main() -> Int { return 0; }")
    assert not bag.has_errors()
    assert len(prog.functions) == 1
    assert prog.functions[0].name == "main"


def test_parse_error():
    prog, bag = parse("fn main( -> Int { }")
    assert bag.has_errors()