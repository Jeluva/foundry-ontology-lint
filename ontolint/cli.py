import argparse
import json
import sys

from . import __version__
from .render import mermaid, stats, stubs
from .rules import validate


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"error leyendo {path}: {e}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ontolint",
                                 description="Linter de modelos de ontologia estilo Foundry")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, h in (("validate", "valida el modelo"), ("diagram", "imprime diagrama Mermaid"),
                    ("stubs", "genera dataclasses Python"), ("stats", "conteos del modelo")):
        s = sub.add_parser(name, help=h)
        s.add_argument("file")
    a = ap.parse_args(argv)
    model = load(a.file)
    if a.cmd == "validate":
        res = validate(model)
        for lvl, path, msg in res:
            print(f"{lvl:5} {path}: {msg}")
        errs = sum(1 for r in res if r[0] == "ERROR")
        print(f"{errs} errores, {len(res) - errs} avisos")
        return 1 if errs else 0
    if any(r[0] == "ERROR" for r in validate(model)):
        sys.exit("el modelo tiene errores; corre `validate` primero")
    if a.cmd == "diagram":
        print(mermaid(model), end="")
    elif a.cmd == "stubs":
        print(stubs(model), end="")
    else:
        print(json.dumps(stats(model), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
