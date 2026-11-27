import os
import unittest

os.environ["DATABASE_URL"] = "sqlite://"
os.environ.setdefault("SECRET_KEY", "test-secret-key")

from app import app, db


class AppApiTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
        self.app_context = app.app_context()
        self.app_context.push()
        db.drop_all()
        db.create_all()
        self.client = app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def register_and_login(self):
        registration = self.client.post(
            "/api/register",
            json={"email": "player@example.com", "password": "password123"},
        )
        self.assertEqual(registration.status_code, 201)
        login = self.client.post(
            "/api/login",
            json={"email": "player@example.com", "password": "password123"},
        )
        self.assertEqual(login.status_code, 200)

    def test_registration_login_and_logout(self):
        registration = self.client.post(
            "/api/register",
            json={"email": "player@example.com", "password": "password123"},
        )
        self.assertEqual(registration.status_code, 201)

        login = self.client.post(
            "/api/login",
            json={"email": "player@example.com", "password": "password123"},
        )
        self.assertEqual(login.status_code, 200)
        self.assertEqual(self.client.get("/home").status_code, 200)

        logout = self.client.post("/api/logout")
        self.assertEqual(logout.status_code, 200)
        self.assertEqual(self.client.get("/home").status_code, 302)

    def test_progress_can_be_saved_loaded_and_deleted(self):
        self.register_and_login()
        grid = [[0 for _ in range(9)] for _ in range(9)]
        solution = [[1 for _ in range(9)] for _ in range(9)]
        initial = [[0 for _ in range(9)] for _ in range(9)]

        saved = self.client.post(
            "/api/save-progress",
            json={
                "level": "easy",
                "puzzle_state": grid,
                "solution_state": solution,
                "initial_state": initial,
                "time_spent": 42,
            },
        )
        self.assertEqual(saved.status_code, 200)

        loaded = self.client.get("/api/load-progress/easy")
        self.assertEqual(loaded.status_code, 200)
        self.assertEqual(loaded.json["puzzle_state"], grid)
        self.assertEqual(loaded.json["time_spent"], 42)

        deleted = self.client.delete("/api/delete-progress/easy")
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(self.client.get("/api/load-progress/easy").status_code, 404)

    def test_completion_is_recorded(self):
        self.register_and_login()
        completion = self.client.post(
            "/api/complete-level",
            json={"level": "medium", "completion_time": 125},
        )
        self.assertEqual(completion.status_code, 200)

        completed_levels = self.client.get("/api/get-completed-levels")
        self.assertEqual(completed_levels.status_code, 200)
        self.assertEqual(
            completed_levels.json["completed_levels"],
            [{"level": "medium", "time": 125}],
        )

    def test_puzzle_generation_requires_login_and_returns_a_grid(self):
        self.assertEqual(
            self.client.get("/api/generate-puzzle/easy").status_code, 302
        )
        self.register_and_login()

        response = self.client.get("/api/generate-puzzle/easy")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json["puzzle"]), 9)
        self.assertEqual(len(response.json["solution"]), 9)


if __name__ == "__main__":
    unittest.main()
