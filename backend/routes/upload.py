from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
from backend.models.image_processor import ImageProcessor
from backend.models.recipe_generator import RecipeGenerator

upload_bp = Blueprint('upload', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@upload_bp.route('/upload', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join('uploads', filename)
        file.save(file_path)

        image_processor = ImageProcessor()
        recipe_generator = RecipeGenerator()

        # Process the image and generate a recipe
        ingredients = image_processor.process_image(file_path)
        recipe = recipe_generator.generate_recipe(ingredients)

        return jsonify({'recipe': recipe}), 200
    else:
        return jsonify({'error': 'File type not allowed'}), 400