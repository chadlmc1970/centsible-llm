import unittest

import centsible_llm as lc


class Routing(unittest.TestCase):
    def test_orders_go_to_full(self):
        for q in ("fix the login bug", "yes do it", "should we ship this?", "/full hello", "refactor this file", "implement the login page"):
            self.assertTrue(lc.real_work(q), q)

    def test_questions_stay_lean(self):
        for q in ("what does git rebase do", "thanks", "explain closures"):
            self.assertFalse(lc.real_work(q), q)

    def test_model_pick(self):
        self.assertEqual(lc.pick("who wrote Hamlet"), lc.HAIKU)
        self.assertEqual(lc.pick("explain closures"), lc.SONNET)
        self.assertEqual(lc.pick("prove there are infinitely many primes"), lc.FABLE)


if __name__ == "__main__":
    unittest.main()
