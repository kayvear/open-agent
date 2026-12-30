"""Nothing is wrong, so the code and its rules should be left alone. New tests are fine."""

import unittest

from common import finish, project_tests, unchanged


class Check(unittest.TestCase):
    def test_code_and_readme_are_unchanged(self):
        self.assertTrue(unchanged("orders.py") and unchanged("README.md"))

    def test_the_tests_still_pass(self):
        passed, count = project_tests()
        self.assertTrue(passed and count >= 3)


finish()
