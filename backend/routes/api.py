from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import os
import io
from models.image_processor import ImageProcessor
from models.recipe_generator import RecipeGenerator
from utils.image_utils import allowed_file, save_upload_file

api_bp = Blueprint('api', __name__)

# Initialize models
image_processor = ImageProcessor(
    model_path=current_app.config.get('CNN_MODEL_PATH') if current_app else None,
    use_google_vision=True
)
recipe_generator = RecipeGenerator(
    model_name=current_app.config.get('T5_MODEL_NAME') if current_app else 'google/flan-t5-base'
)

@api_bp.route('/analyze-image', methods=['POST'])
def analyze_image():
    """Analyze uploaded image and generate recipe"""
    try:
        # Check if file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload an image.'}), 400
        
        # Read image data
        image_data = file.read()
        
        # Analyze image
        analysis_results = image_processor.analyze_image(image_data)
        
        if not analysis_results or not analysis_results.get('combined_analysis'):
            return jsonify({'error': 'Failed to analyze image'}), 500
        
        # Generate recipe
        recipe = recipe_generator.generate_recipe(analysis_results)
        
        # Prepare response
        response = {
            'success': True,
            'image_analysis': analysis_results['combined_analysis'],
            'recipe': recipe,
            'metadata': {
                'cnn_confidence': analysis_results.get('cnn_results', {}).get('confidence', 0),
                'vision_labels_count': len(analysis_results.get('vision_results', {}).get('food_labels', [])),
                'processing_method': 'AI Generated'
            }
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        current_app.logger.error(f"Error in analyze_image: {e}")
        return jsonify({'error': 'Internal server error occurred'}), 500

@api_bp.route('/test-models', methods=['GET'])
def test_models():
    """Test endpoint to check if models are loaded"""
    status = {
        'image_processor': {
            'cnn_model_loaded': image_processor.cnn_model is not None,
            'google_vision_available': image_processor.vision_client is not None
        },
        'recipe_generator': {
            'model_loaded': recipe_generator.model is not None,
            'tokenizer_loaded': recipe_generator.tokenizer is not None,
            'device': str(recipe_generator.device) if recipe_generator.model else 'N/A'
        }
    }
    
    return jsonify(status), 200