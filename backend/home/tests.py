from django.test import TestCase
from django.urls import reverse


class HomeViewTests(TestCase):
    def test_root_returns_backend_health_json(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "message": "Akash Portfolio Backend is running!",
                "status": "success",
            },
        )
        self.assertEqual(response["Content-Type"], "application/json")
