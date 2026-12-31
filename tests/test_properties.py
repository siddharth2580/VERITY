"""Property-based tests (lightweight, no external library needed)."""
import random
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


def test_random_int_programs_typecheck():
    rng = random.Random(12345)
    for _ in range(50):
        a = rng.randint(-100, 100)
        b = rng.randint(-100, 100)
        src = f"""
        fn main() -> Int {{
            let x: Int = {a} + {b};
            return x;
        }}
        """
        bag = check(src)
        assert not bag.has_errors(), f"Failed for a={a}, b={b}: {bag.items}"


def test_random_type_mismatch_caught():
    rng = random.Random(999)
    for _ in range(50):
        a = rng.randint(0, 100)
        src = f"""
        fn main() -> Int {{
            let x: Int = true;
            return {a};
        }}
        """
        bag = check(src)
        assert any(d.code == "E_TYPE_MISMATCH" for d in bag.items)