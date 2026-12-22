"""Run the skill's tests when unittest discovery starts at the product root."""

import unittest
from pathlib import Path


def load_tests(loader, standard_tests, pattern):
    skill_tests = Path(__file__).resolve().parents[1] / "chef-yield" / "tests"
    return unittest.TestLoader().discover(str(skill_tests), pattern=pattern)
