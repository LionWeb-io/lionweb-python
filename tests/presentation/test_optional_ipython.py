import os
import subprocess
import sys
import unittest

SRC_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "src"
)

# Makes `import IPython` fail even when it is installed.
BLOCK_IPYTHON = "import sys; sys.modules['IPython'] = None; sys.modules['IPython.display'] = None; "


def _run(code: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-c", BLOCK_IPYTHON + code],
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONPATH": SRC_DIR},
    )


class OptionalIPythonTest(unittest.TestCase):
    def test_presentation_imports_with_ipython(self):
        import lionweb.presentation.show_nodes as show_nodes

        self.assertTrue(callable(show_nodes.display))

    def test_lionweb_imports_without_ipython(self):
        result = _run("import lionweb, lionweb.model, lionweb.serialization")
        self.assertEqual(0, result.returncode, result.stderr)

    def test_presentation_explains_missing_ipython(self):
        result = _run("import lionweb.presentation")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("lionweb[notebook]", result.stderr)


if __name__ == "__main__":
    unittest.main()
