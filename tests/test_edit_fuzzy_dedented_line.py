"""Fuzzy edits keep the indentation of lines shallower than the first one."""

import pytest

from agent.tools.edit.edit import Edit


CASES = {
    "python": (
        "a.py",
        "class A:\n    def f(self):\n        for x in self.y:\n            a(x)\n        b()\n",
        "        a(x)\n    b()",
        "        a(x)\n    c()",
        "class A:\n    def f(self):\n        for x in self.y:\n            a(x)\n        c()\n",
    ),
    "braces": (
        "a.js",
        "function f() {\n    if (x) {\n        a();\n    }\n}\n",
        "    a();\n}",
        "    b();\n}",
        "function f() {\n    if (x) {\n        b();\n    }\n}\n",
    ),
    "tabs_in_file": (
        "a.go",
        "func f() {\n\tif ok {\n\t\ta()\n\t}\n}\n",
        "        a()\n    }",
        "        b()\n    }",
        "func f() {\n\tif ok {\n\t\tb()\n\t}\n}\n",
    ),
    "file_is_shallower": (
        "b.js",
        "if (x) {\n  a();\n}\n",
        "      a();\n    }",
        "      b();\n    }",
        "if (x) {\n  b();\n}\n",
    ),
    "new_text_already_has_the_file_indentation": (
        "d.py",
        "def f():\n    if x:\n        a()\n    b()\n",
        "            a()\n        b()",
        "        a()\n    c()",
        "def f():\n    if x:\n        a()\n    c()\n",
    ),
    "only_the_first_line_was_off": (
        "c.js",
        "function f() {\n    if (x) {\n        a();\n    }\n}\n",
        "      a();\n    }",
        "      b();\n    }",
        "function f() {\n    if (x) {\n        b();\n    }\n}\n",
    ),
}


@pytest.mark.parametrize("name,before,old,new,after", CASES.values(), ids=CASES.keys())
def test_shallower_lines_keep_the_file_indentation(tmp_path, name, before, old, new, after):
    path = tmp_path / name
    path.write_bytes(before.encode())
    result = Edit({"cwd": str(tmp_path)}).execute({"path": name, "oldText": old, "newText": new})
    assert result.status == "success", result.result
    assert path.read_bytes().decode() == after
