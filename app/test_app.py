import json
import threading
import unittest
import urllib.request

from app import AppHandler, VOTES, create_server


class TestCatsVsDogsApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_healthz_endpoint(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/healthz") as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode())
            self.assertEqual(data["status"], "ok")
            self.assertIn("version", data)

    def test_homepage_renders(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/") as resp:
            self.assertEqual(resp.status, 200)
            html = resp.read().decode()
            self.assertIn("Cats vs Dogs", html)
            self.assertIn("Vote Cats", html)
            self.assertIn("Vote Dogs", html)

    def test_vote_post_increments(self):
        initial_cats = VOTES["cats"]
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/vote?choice=cats",
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode())
            self.assertEqual(data["cats"], initial_cats + 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
