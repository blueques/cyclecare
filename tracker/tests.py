import json

from django.test import Client, TestCase


class TrackerPageTests(TestCase):
    def test_home_page_renders_auth_forms(self):
        response = self.client.get("/", HTTP_HOST="localhost")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="login-form"')
        self.assertContains(response, 'id="register-form"')

    def test_tracker_education_and_nutrition_have_separate_pages(self):
        tracker = self.client.get("/tracker/", HTTP_HOST="localhost")
        endometriosis = self.client.get("/endometriosis/", HTTP_HOST="localhost")
        nutrition = self.client.get("/nutrition/", HTTP_HOST="localhost")

        self.assertContains(tracker, 'id="app-root"')
        self.assertContains(tracker, 'id="ovulation-date"')
        self.assertContains(tracker, 'id="next-period-date"')
        self.assertNotContains(tracker, "Django + Python + JavaScript + CSS + SQLite implementation.")
        self.assertContains(tracker, "😣 Cramps")
        self.assertContains(endometriosis, "Adenomyosis")
        self.assertContains(endometriosis, "Uterine fibroids")
        self.assertContains(nutrition, "lentil-bowl.jpg")
        self.assertContains(nutrition, "ginger-tea.jpg")
        self.assertContains(nutrition, "oatmeal-bowl.jpg")
        self.assertContains(nutrition, "Lentils and leafy greens provide iron.")
        self.assertContains(nutrition, "A warm drink and heating pad")
        self.assertContains(nutrition, "<figcaption>")
        self.assertNotContains(nutrition, "Ella Olsson")
        self.assertNotContains(nutrition, "Bhuvana Meenakshi")
        self.assertNotContains(endometriosis, 'id="app-root"')
        self.assertNotContains(nutrition, 'id="app-root"')


class TrackerApiTests(TestCase):
    def test_dashboard_returns_json_unauthorized_when_signed_out(self):
        response = self.client.get("/api/dashboard/", HTTP_HOST="localhost")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {"error": "Authentication required."})

    def test_user_can_register_and_log_a_period(self):
        client = Client(enforce_csrf_checks=True)
        client.get("/", HTTP_HOST="localhost")
        initial_csrf_token = client.cookies["csrftoken"].value
        response = client.post(
            "/api/auth/register/",
            data=json.dumps({
                "name": "Cycle User",
                "email": "cycle@example.com",
                "password": "secure-password-123",
            }),
            content_type="application/json",
            HTTP_HOST="localhost",
            HTTP_X_CSRFTOKEN=initial_csrf_token,
        )

        self.assertEqual(response.status_code, 201)
        refreshed_csrf_token = client.cookies["csrftoken"].value
        self.assertNotEqual(initial_csrf_token, refreshed_csrf_token)
        response = client.post(
            "/api/periods/",
            data=json.dumps({"startDate": "2026-11-01", "flowIntensity": "medium"}),
            content_type="application/json",
            HTTP_HOST="localhost",
            HTTP_X_CSRFTOKEN=refreshed_csrf_token,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["periods"][0]["startDate"], "2026-11-01")
