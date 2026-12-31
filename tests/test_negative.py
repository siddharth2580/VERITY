from src.lexer import tokenize
from src.parser import Parser
from src.type_checker import TypeChecker
from src.diagnostics import DiagnosticBag


def check(src):
    bag = DiagnosticBag()
    toks = tokenize(src, "t.vty", bag)
    prog = Parser(toks, "t.vty", bag).parse_program()
    if not bag.has_errors():
        TypeChecker("t.vty", bag).check(prog)
    return bag


def test_unknown_variable():
    bag = check("fn main() -> Int { return zzz; }")
    assert any(d.code == "E_UNKNOWN_VAR" for d in bag.items)


def test_wrong_return_type():
    bag = check("fn main() -> Int { return true; }")
    assert any(d.code in ("E_RETURN_TYPE", "E_TYPE_MISMATCH") for d in bag.items)


def test_condition_not_bool():
    bag = check("fn main() -> Int { if 1 { return 1; } return 0; }")
    assert any(d.code == "E_TYPE_MISMATCH" for d in bag.items)


def test_unknown_function():
    bag = check("fn main() -> Int { return foo(1); }")
    assert any(d.code == "E_UNKNOWN_FUNC" for d in bag.items)


def test_arity_mismatch():
    bag = check("fn f(a: Int) -> Int { return a; } fn main() -> Int { return f(1, 2); }")
    assert any(d.code == "E_ARITY" for d in bag.items)


def test_malformed_syntax():
    bag = check("fn main( -> Int { }")
    assert bag.has_errors()