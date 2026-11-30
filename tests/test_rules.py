import json
import pathlib
import unittest

from ontolint.render import mermaid, stubs
from ontolint.rules import validate

EX = pathlib.Path(__file__).parent.parent / "examples"


def load(n):
    return json.loads((EX / n).read_text())


class T(unittest.TestCase):
    def test_flota_ok(self):
        self.assertEqual([r for r in validate(load("flota.json")) if r[0] == "ERROR"], [])

    def test_roto_falla(self):
        errs = [r for r in validate(load("roto.json")) if r[0] == "ERROR"]
        self.assertGreaterEqual(len(errs), 6)

    def test_render(self):
        m = load("flota.json")
        self.assertIn("Yacht ||--o{ Charter : charters", mermaid(m))
        compile(stubs(m), "stubs", "exec")


if __name__ == "__main__":
    unittest.main()
