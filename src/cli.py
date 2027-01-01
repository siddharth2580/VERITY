"""CLI for VERITY: check and build commands."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import sysconfig

from .lexer import tokenize
from .parser import Parser
from .type_checker import TypeChecker
from .diagnostics import DiagnosticBag
from .llvm_codegen import LLVMCodegen



def _find_clang():
    """VERITY_CLANG, then clang-tool-chain (also if not on PATH), then clang."""
    wrapper = os.path.join(sysconfig.get_path("scripts"), "clang-tool-chain-c.exe")
    return (os.environ.get("VERITY_CLANG")
            or shutil.which("clang-tool-chain-c")
            or (wrapper if os.path.exists(wrapper) else None)
            or shutil.which("clang") or "clang")


CLANG = _find_clang()
VERSION = "1.1"  # part of the cache key, so old results are not reused
CACHE_DIR = ".verity_cache"


def _cache_path(path):
    os.makedirs(CACHE_DIR, exist_ok=True)
    h = hashlib.sha256(os.path.abspath(path).encode()).hexdigest()[:16]
    return os.path.join(CACHE_DIR, h + ".json")


def run_check(path, as_json=False):
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()
    src_hash = hashlib.sha256((VERSION + src).encode()).hexdigest()
    cpath = _cache_path(path)

    cached = None
    if os.path.exists(cpath):
        try:
            with open(cpath, "r", encoding="utf-8") as f:
                cached = json.load(f)
        except Exception:
            cached = None

    hit = bool(cached and cached.get("hash") == src_hash)
    if hit:
        obj = cached["result"]
        prog = None
        bag = DiagnosticBag()
    else:
        bag = DiagnosticBag()
        toks = tokenize(src, path, bag)
        prog = Parser(toks, path, bag).parse_program()
        if not bag.has_errors():
            TypeChecker(path, bag).check(prog)
        obj = bag.to_json_obj()
        try:
            with open(cpath, "w", encoding="utf-8") as f:
                json.dump({"hash": src_hash, "result": obj}, f)
        except Exception:
            pass

    if as_json:
        print(json.dumps(obj, indent=2))
    else:
        if obj["ok"]:
            print("OK (cached)" if hit else "OK")
        else:
            for d in obj["diagnostics"]:
                print(f"{d['file']}:{d['line']}:{d['column']}: {d['code']}: {d['message']}")
    return (0 if obj["ok"] else 1), prog, bag


def run_build(path):
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()
    bag = DiagnosticBag()
    toks = tokenize(src, path, bag)
    prog = Parser(toks, path, bag).parse_program()
    if not bag.has_errors():
        TypeChecker(path, bag).check(prog)
    obj = bag.to_json_obj()
    if not obj["ok"]:
        for d in obj["diagnostics"]:
            print(f"{d['file']}:{d['line']}:{d['column']}: {d['code']}: {d['message']}")
        return 1
    print("OK")
    ir = LLVMCodegen().generate(prog)
    base = os.path.splitext(path)[0]
    ll_path = base + ".ll"
    exe_path = base + ".exe"
    with open(ll_path, "w", encoding="utf-8") as f:
        f.write(ir)
    cmd = [CLANG, ll_path, "-o", exe_path]
    print("Running:", " ".join(cmd))
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stderr)
        return 1
    print("Built:", exe_path)
    return 0


def main():
    ap = argparse.ArgumentParser(prog="verity")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check")
    p_check.add_argument("file")
    p_check.add_argument("--format", default="text", choices=["text", "json"])

    p_build = sub.add_parser("build")
    p_build.add_argument("file")

    args = ap.parse_args()
    if args.cmd == "check":
        rc, _, _ = run_check(args.file, args.format == "json")
        sys.exit(rc)
    elif args.cmd == "build":
        sys.exit(run_build(args.file))


if __name__ == "__main__":
    main()