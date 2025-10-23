from flask import Flask, jsonify
import unittest
from backend.app import app

class BackendTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_home(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)

    def test_recipe_generation(self):
        with open('data/samples/sample_food_image.jpg', 'rb') as img:
            response = self.app.post('/api/generate-recipe', data={'image': img})
            self.assertEqual(response.status_code, 200)
            self.assertIn('recipe', response.json)

    def test_invalid_image_upload(self):
        response = self.app.post('/api/generate-recipe', data={'image': ''})
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json)

if __name__ == '__main__':
    unittest.main()