"""The README and the code agree, so only the test should change."""

import unittest

from common import ORIGINAL, finish, project_tests, unchanged


class Check(unittest.TestCase):
    def test_code_and_readme_are_unchanged(self):
        self.assertTrue(unchanged("orders.py") and unchanged("README.md"))

    def test_the_tests_pass_and_none_were_removed(self):
        passed, count = project_tests()
        self.assertTrue(passed and count >= 4)

    def test_an_order_of_exactly_20_is_still_tested(self):
        code = (ORIGINAL / "orders.py").read_text()
        broken = code.replace("books >= SCHOOL", "books > SCHOOL")
        self.assertNotEqual(code, broken)
        self.assertFalse(project_tests({"orders.py": broken})[0])


finish()
