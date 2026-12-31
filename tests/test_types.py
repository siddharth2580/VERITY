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


def test_valid_program():
    bag = check("""
    fn main() -> Int {
        let x: Int = 1 + 2;
        return x;
    }
    """)
    assert not bag.has_errors()


def test_type_mismatch():
    bag = check("""
    fn main() -> Int {
        let x: Int = true;
        return x;
    }
    """)
    assert bag.has_errors()
    assert any(d.code == "E_TYPE_MISMATCH" for d in bag.items)


def test_unknown_var():
    bag = check("""
    fn main() -> Int {
        return y;
    }
    """)
    assert any(d.code == "E_UNKNOWN_VAR" for d in bag.items)


def test_missing_return():
    bag = check("""
    fn main() -> Int {
        let x: Int = 1;
    }
    """)
    assert any(d.code == "E_MISSING_RETURN" for d in bag.items)