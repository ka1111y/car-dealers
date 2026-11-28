from rest_framework.test import APITestCase
from rest_framework import status


class EmptyCollectionTests(APITestCase):
    def test_empty_cars_list(self):
        response = self.client.get("/api/cars/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_empty_dealers_list(self):
        response = self.client.get("/api/dealers/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])