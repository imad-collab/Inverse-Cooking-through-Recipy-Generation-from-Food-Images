from backend.models.image_processor import ImageProcessor
from backend.models.recipe_generator import RecipeGenerator
import unittest

class TestImageProcessor(unittest.TestCase):
    def setUp(self):
        self.image_processor = ImageProcessor()

    def test_process_image(self):
        # Add a test for image processing
        result = self.image_processor.process_image('path/to/test/image.jpg')
        self.assertIsNotNone(result)

class TestRecipeGenerator(unittest.TestCase):
    def setUp(self):
        self.recipe_generator = RecipeGenerator()

    def test_generate_recipe(self):
        # Add a test for recipe generation
        ingredients = ['tomato', 'basil', 'mozzarella']
        recipe = self.recipe_generator.generate_recipe(ingredients)
        self.assertIsInstance(recipe, str)
        self.assertGreater(len(recipe), 0)

if __name__ == '__main__':
    unittest.main()