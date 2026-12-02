import ast
import unittest
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent / "ovos_date_parser"


class TestNoPrivateNumberParserImports(unittest.TestCase):
    def test_no_underscore_imports_from_number_parser(self):
        found = []
        for path in sorted(PKG.rglob("*.py")):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if (isinstance(node, ast.ImportFrom)
                        and (node.module or "").startswith("ovos_number_parser")):
                    found += [f"{path.name}:{node.lineno} {a.name}"
                              for a in node.names if a.name.startswith("_")]
        self.assertEqual(found, [])
