from src.lexer import tokenize
from src.diagnostics import DiagnosticBag


def test_basic_tokens():
    bag = DiagnosticBag()
    toks = tokenize("fn main() -> Int { return 0; }", "t.vty", bag)
    kinds = [t.kind for t in toks]
    assert "fn" in kinds
    assert "IDENT" in kinds
    assert "INT" in kinds
    assert not bag.has_errors()


def test_unknown_char():
    bag = DiagnosticBag()
    tokenize("@", "t.vty", bag)
    assert bag.has_errors()
    assert bag.items[0].code == "E_LEX_UNKNOWN"