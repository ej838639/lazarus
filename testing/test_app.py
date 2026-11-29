import unittest

from werkzeug.test import Client

from server.app import app


class AppSmokeTests(unittest.TestCase):
    def setUp(self):
        # Flask 2.2's test client expects a version attribute removed in Werkzeug 3.1.
        self.client = Client(app)

    def test_home_page_loads(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Create a quiz", response.get_data(as_text=True))

    def test_submit_page_shows_the_quiz_form(self):
        response = self.client.get("/submit")

        self.assertEqual(response.status_code, 200)
        self.assertIn('name="input1"', response.get_data(as_text=True))

    def test_result_page_shows_the_correct_sample_answer(self):
        response = self.client.get("/result")

        self.assertEqual(response.status_code, 200)
        page = " ".join(response.get_data(as_text=True).split())
        self.assertIn("Correct Answer: Merge Sort", page)

    def test_submitting_the_form_redirects_to_the_result_page(self):
        response = self.client.post(
            "/submit", data={"input1": "Example input"}, follow_redirects=True
        )

        self.assertEqual([item.status_code for item in response.history], [302])
        self.assertEqual(response.request.path, "/result")
        self.assertEqual(response.request.args.get("input1"), "Example input")
        self.assertEqual(response.status_code, 200)
