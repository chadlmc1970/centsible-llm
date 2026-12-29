import os, shlex, tempfile, unittest
from unittest import mock

import centsible_llm as lc


class Routing(unittest.TestCase):
    def test_add_on_is_found(self):
        with tempfile.TemporaryDirectory(prefix="home with space ") as home:
            base = os.path.join(home, ".local", "share", "centsible-memory")
            python = os.path.join(base, "venv", *(("Scripts", "python.exe") if lc.WINDOWS else ("bin", "python")))
            hook = os.path.join(base, "app", "hooks", "memory_hook.py")
            for path in (python, hook):
                os.makedirs(os.path.dirname(path))
                open(path, "w").close()
            with mock.patch.dict(os.environ, {"HOME": home, "USERPROFILE": home}):
                found = shlex.split(lc.memory_hook())
                # Windows accepts both slashes, so compare the paths and not their spelling.
                self.assertEqual([os.path.normpath(p) for p in found[:2]] + found[2:], [python, hook, "prompt"])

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
