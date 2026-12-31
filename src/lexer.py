"""Lexer for VERITY V1."""
from dataclasses import dataclass
from typing import List
from .diagnostics import DiagnosticBag

KEYWORDS = {"fn", "let", "return", "require", "assert", "if", "else", "true", "false", "Int", "Bool"}
SYMBOLS = {"+", "-", "*", "/", "<", ">", "=", "!", "&", "|", "(", ")", "{", "}", ",", ":", ";", "->"}
TWO_CHAR = {"==", "!=", "<=", ">=", "&&", "||", "->"}


@dataclass
class Token:
    kind: str
    value: str
    line: int
    col: int


def tokenize(src: str, filename: str = "", bag: DiagnosticBag = None) -> List[Token]:
    tokens: List[Token] = []
    i = 0
    line = 1
    col = 1
    n = len(src)

    while i < n:
        ch = src[i]

        if ch in " \t\r":
            i += 1
            col += 1
            continue

        if ch == "\n":
            i += 1
            line += 1
            col = 1
            continue

        # comment //
        if ch == "/" and i + 1 < n and src[i + 1] == "/":
            while i < n and src[i] != "\n":
                i += 1
            continue

        start_col = col

        # two-char operators
        if i + 1 < n and src[i:i + 2] in TWO_CHAR:
            op = src[i:i + 2]
            tokens.append(Token(op, op, line, start_col))
            i += 2
            col += 2
            continue

        # identifiers / keywords
        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            word = src[i:j]
            kind = word if word in KEYWORDS else "IDENT"
            tokens.append(Token(kind, word, line, start_col))
            col += j - i
            i = j
            continue

        # numbers
        if ch.isdigit():
            j = i
            while j < n and src[j].isdigit():
                j += 1
            tokens.append(Token("INT", src[i:j], line, start_col))
            col += j - i
            i = j
            continue

        # single symbols
        if ch in SYMBOLS:
            kind = ch
            tokens.append(Token(kind, ch, line, start_col))
            i += 1
            col += 1
            continue

        # unknown character
        if bag is not None:
            bag.add("E_LEX_UNKNOWN", f"Unexpected character: {ch!r}",
                    line, start_col, filename, "Remove or fix this character.")
        i += 1
        col += 1

    tokens.append(Token("EOF", "", line, col))
    return tokens