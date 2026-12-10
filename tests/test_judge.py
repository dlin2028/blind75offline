import contextlib
import io
import textwrap
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import leetoffline
from judge_cases import SUITES


TWO_SUM = """
class Solution:
    def twoSum(self, nums, target):
        seen = {}
        for index, value in enumerate(nums):
            if target - value in seen:
                return [seen[target - value], index]
            seen[value] = index
"""


class JudgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = leetoffline.load_catalog()

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.workspace = Path(temp.name)
        self.source = self.workspace / "solution.py"

    def submit(self, problem_id, source, examples_only=False):
        self.source.write_text(textwrap.dedent(source), encoding="utf-8")
        return leetoffline.judge(self.catalog[problem_id], self.source, examples_only)

    def test_every_problem_has_a_generated_suite(self):
        self.assertEqual(set(self.catalog), set(SUITES))
        for problem_id, cases in SUITES.items():
            with self.subTest(problem=problem_id):
                self.assertIsNotNone(next(iter(cases()), None))

    def test_generated_cases_are_used_only_on_submit(self):
        limited = TWO_SUM.replace("        seen = {}", "        if len(nums) > 1000:\n"
                                  "            return []\n        seen = {}")
        run = self.submit(1, limited, examples_only=True)
        self.assertEqual([case["passed"] for case in run["results"]], [True, True])
        judged = self.submit(1, limited)
        self.assertGreater(len(judged["results"]), len(self.catalog[1]["cases"]))
        self.assertFalse(judged["results"][-1]["passed"])
        self.assertEqual(judged["results"][-1]["actual"], "[]")

    def test_slow_but_correct_solution_times_out_at_scale(self):
        brute_force = """
            class Solution:
                def maxArea(self, height):
                    best = 0
                    for left in range(len(height)):
                        for right in range(left + 1, len(height)):
                            best = max(best, (right - left) * min(height[left], height[right]))
                    return best
        """
        examples = self.submit(11, brute_force, examples_only=True)
        self.assertTrue(all(case["passed"] for case in examples["results"]))
        judged = self.submit(11, brute_force)
        self.assertIn("Time limit exceeded", judged["error"])

    def test_short_lived_allocation_exceeds_memory_limit(self):
        allocation = """
            class Solution:
                def containsDuplicate(self, nums):
                    if len(nums) >= 10_000:
                        bytearray(b"x") * (300 * 1024**2)
                    return len(nums) != len(set(nums))
        """
        examples = self.submit(217, allocation, examples_only=True)
        self.assertTrue(all(case["passed"] for case in examples["results"]))
        self.assertEqual(self.submit(217, allocation), {"error": leetoffline.MEMORY_ERROR})

    def test_in_place_reorder_rejects_value_swaps(self):
        replacement = """
            class Solution:
                def reorderList(self, head):
                    nodes = []
                    while head is not None:
                        nodes.append(head)
                        head = head.next
                    values = [node.val for node in nodes]
                    reordered = [value for pair in zip(values, reversed(values)) for value in pair]
                    for node, value in zip(nodes, reordered):
                        node.val = value
        """
        judged = self.submit(143, replacement)
        self.assertFalse(judged["results"][0]["passed"])
        self.assertIn("original nodes", judged["results"][0]["error"])

    def test_cli_records_only_accepted_submissions(self):
        practice = self.workspace / "practice"
        database = self.workspace / ".leetoffline" / "progress.sqlite3"
        with patch.multiple(leetoffline, PRACTICE=practice, DATABASE=database):
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(leetoffline.main(["init"]), 0)
                source = leetoffline.solution_path(self.catalog[1])
                source.write_text(TWO_SUM, encoding="utf-8")
                self.assertEqual(leetoffline.main(["run", "1"]), 0)
                self.assertFalse(database.exists())

                source.write_text(TWO_SUM.replace("return [seen[target - value], index]", "return []"),
                                  encoding="utf-8")
                self.assertEqual(leetoffline.main(["submit", "1"]), 1)
                self.assertFalse(database.exists())

                source.write_text(TWO_SUM, encoding="utf-8")
                self.assertEqual(leetoffline.main(["submit", "1"]), 0)
                self.assertEqual(leetoffline.accepted_problems(), {1})
        self.assertIn("Accepted.", output.getvalue())


if __name__ == "__main__":
    unittest.main()
