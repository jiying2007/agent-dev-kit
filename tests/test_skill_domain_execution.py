"""Execute domain formulas published in Skills against independent examples."""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class RegisterResetExpressionTests(unittest.TestCase):
    def test_published_reset_formula_distinguishes_defined_and_undefined_bits(self):
        compiler = shutil.which("cc")
        if compiler is None:
            if os.environ.get("GITHUB_ACTIONS") == "true":
                self.fail("native C compiler required for domain expression validation")
            self.skipTest("native C compiler unavailable")
        text = (ROOT / "skills/adk-register-map-design/SKILL.md").read_text()
        expressions = [value for value in re.findall(r"`([^`\n]+)`", text)
                       if all(name in value for name in ("observed", "expected", "known_mask"))]
        self.assertEqual(1, len(expressions), expressions)
        code = r"""
#include <stdint.h>
#include <stdio.h>
int main(void) {
    const uint32_t cases[][4] = {
        /* observed, expected, defined-bit mask, expected comparison */
        {0x0503u, 0x0503u, 0x0f0fu, 1u},
        {0x8503u, 0x0503u, 0x0f0fu, 1u},
        {0x850bu, 0x0503u, 0x0f0fu, 0u},
        {0x80000000u, 0u, 0x80000000u, 0u},
        {0x7fffffffu, 0u, 0x80000000u, 1u},
        {0xffffffffu, 0xffffffffu, 0xffffffffu, 1u},
    };
    unsigned int index;
    for (index = 0; index < sizeof cases / sizeof cases[0]; ++index) {
        uint32_t observed = cases[index][0];
        uint32_t expected = cases[index][1];
        uint32_t known_mask = cases[index][2];
        int actual = EXPRESSION;
        if (actual != (int)cases[index][3]) {
            fprintf(stderr, "case %u: actual=%d expected=%u\n", index, actual, cases[index][3]);
            return 1;
        }
    }
    puts("six defined-bit comparisons passed; no hardware access");
    return 0;
}
""".replace("EXPRESSION", expressions[0])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, binary = root / "reset.c", root / "reset"
            source.write_text(code)
            built = subprocess.run([compiler, "-std=c99", "-Wall", "-Wextra", "-pedantic",
                                    str(source), "-o", str(binary)],
                                   capture_output=True, text=True, timeout=10)
            self.assertEqual(0, built.returncode, built.stdout + built.stderr)
            result = subprocess.run([str(binary)], capture_output=True, text=True, timeout=5)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("six defined-bit comparisons passed", result.stdout)


class PlatformSymbolEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ref = ROOT / "skills/adk-systematic-debugging/references/platform-symbol-evidence.md"
        block = re.search(r"<!-- adk-example: platform-symbol-identity -->\s*```python\n(.*?)\n```",
                          ref.read_text(encoding="utf-8"), re.DOTALL)
        if block is None:
            raise AssertionError("published symbol identity method missing")
        cls.method = {}
        exec(compile(block.group(1), str(ref), "exec"), cls.method)

    def test_build_id_missing_mismatch_and_ambiguous_are_not_identity(self):
        parse, match = self.method["observed_build_id"], self.method["match_build_id"]
        identity = "a1" * 20
        output = "    Build ID: " + identity + "\n"
        self.assertTrue(match(identity.upper(), parse(output, 0)))
        for evidence, status in [("", 0), (output, 1), (output + output, 0),
                                 ("Build ID: 123\n", 0), ("Build ID: " + "a" * 17, 0)]:
            self.assertFalse(match(identity, parse(evidence, status)))
        self.assertFalse(match(None, None))
        self.assertFalse(match(identity, "b2" * 20))

    def test_kaslr_and_module_offset_fail_closed(self):
        kernel, module = self.method["kernel_link_address"], self.method["module_symbol_address"]
        self.assertEqual("0xffffffff81000010", kernel("0xffffffff83000010", "0x2000000"))
        self.assertEqual("0x100", kernel("0x100", explicit_slide="0x0"))
        for args in [("0x100",), ("0x100", "0x200"), ("0x100", "0x10", "0x20"),
                     ("-0x1", "0x0"), ("0x10000000000000000", "0x0")]:
            with self.assertRaises(ValueError):
                kernel(*args)
        identity = "a1" * 20
        self.assertEqual("0x24", module(identity, identity, "0x20", "0x4", "0x10"))
        for args in [(identity, None, "0x20", "0x4", "0x10"),
                     (identity, "b2" * 20, "0x20", "0x4", "0x10"),
                     (identity, identity, "0x20", "0x10", "0x10"),
                     (identity, identity, "0xffffffffffffffff", "0x1", "0x2")]:
            with self.assertRaises(ValueError):
                module(*args)

    @unittest.skipUnless(os.name == "posix" and shutil.which("readelf") and shutil.which("cc"),
                         "native ELF fixture requires cc and readelf")
    def test_actual_native_elf_build_id(self):
        parse, match = self.method["observed_build_id"], self.method["match_build_id"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, binary = root / "example.c", root / "example"
            source.write_text("int main(void) {return 0;}\n", encoding="utf-8")
            built = subprocess.run(["cc", "-g", "-Wl,--build-id=sha1", str(source), "-o", str(binary)],
                                   capture_output=True, text=True, timeout=15)
            self.assertEqual(0, built.returncode, built.stderr)
            observation = subprocess.run(["readelf", "-n", str(binary)], capture_output=True,
                                         text=True, timeout=5)
            observed = parse(observation.stdout, observation.returncode)
            self.assertIsNotNone(observed)
            self.assertTrue(match(observed, observed))
            different = ("b" if observed[0] != "b" else "a") + observed[1:]
            self.assertFalse(match(different, observed))


if __name__ == "__main__":
    unittest.main()
