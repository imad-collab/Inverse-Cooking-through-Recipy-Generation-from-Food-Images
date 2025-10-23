import tensorflow as tf
from tensorflow import keras
import numpy as np
from PIL import Image
import io
import logging
from google.cloud import vision
import os

class ImageProcessor:
    def __init__(self, model_path=None, use_google_vision=True):
        self.logger = logging.getLogger(__name__)
        self.use_google_vision = use_google_vision
        
        # Initialize Google Vision client if API key is available
        if use_google_vision and os.getenv('GOOGLE_VISION_API_KEY'):
            self.vision_client = vision.ImageAnnotatorClient()
        else:
            self.vision_client = None
            
        # Load CNN model for food classification
        if model_path and os.path.exists(model_path):
            try:
                self.cnn_model = keras.models.load_model(model_path)
                self.logger.info(f"Loaded CNN model from {model_path}")
            except Exception as e:
                self.logger.warning(f"Failed to load CNN model: {e}")
                self.cnn_model = None
        else:
            self.cnn_model = None
            
        # Food categories for classification
        self.food_categories = [
            'pizza', 'burger', 'pasta', 'salad', 'soup', 'sandwich',
            'chicken', 'fish', 'beef', 'rice', 'noodles', 'bread',
            'cake', 'cookies', 'fruit', 'vegetables', 'curry', 'stir_fry'
        ]
    
    def preprocess_image(self, image_data):
        """Preprocess image for model input"""
        try:
            # Convert bytes to PIL Image
            if isinstance(image_data, bytes):
                image = Image.open(io.BytesIO(image_data))
            else:
                image = image_data
                
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
                
            # Resize to model input size
            image = image.resize((224, 224))
            
            # Convert to numpy array and normalize
            image_array = np.array(image) / 255.0
            image_array = np.expand_dims(image_array, axis=0)
            
            return image_array
            
        except Exception as e:
            self.logger.error(f"Error preprocessing image: {e}")
            return None
    
    def extract_features_cnn(self, image_data):
        """Extract features using CNN model"""
        if not self.cnn_model:
            return None
            
        try:
            processed_image = self.preprocess_image(image_data)
            if processed_image is None:
                return None
                
            # Get predictions
            predictions = self.cnn_model.predict(processed_image)
            
            # Get top prediction
            top_prediction_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][top_prediction_idx])
            
            food_category = self.food_categories[top_prediction_idx] if top_prediction_idx < len(self.food_categories) else "unknown"
            
            return {
                'food_category': food_category,
                'confidence': confidence,
                'all_predictions': predictions[0].tolist()
            }
            
        except Exception as e:
            self.logger.error(f"Error in CNN feature extraction: {e}")
            return None
    
    def extract_features_google_vision(self, image_data):
        """Extract features using Google Vision API"""
        if not self.vision_client:
            return None
            
        try:
            # Convert to Google Vision Image format
            if isinstance(image_data, bytes):
                vision_image = vision.Image(content=image_data)
            else:
                # Convert PIL Image to bytes
                img_byte_arr = io.BytesIO()
                image_data.save(img_byte_arr, format='JPEG')
                vision_image = vision.Image(content=img_byte_arr.getvalue())
            
            # Detect labels
            response = self.vision_client.label_detection(image=vision_image)
            labels = response.label_annotations
            
            # Extract food-related labels
            food_labels = []
            for label in labels:
                if label.score > 0.5:  # Only high confidence labels
                    food_labels.append({
                        'description': label.description.lower(),
                        'score': float(label.score)
                    })
            
            # Detect text in image (for menu items, etc.)
            text_response = self.vision_client.text_detection(image=vision_image)
            texts = text_response.text_annotations
            
            detected_text = []
            if texts:
                for text in texts[1:]:  # Skip the first one (full text)
                    detected_text.append(text.description)
            
            return {
                'food_labels': food_labels,
                'detected_text': detected_text
            }
            
        except Exception as e:
            self.logger.error(f"Error in Google Vision API: {e}")
            return None
    
    def analyze_image(self, image_data):
        """Complete image analysis combining both methods"""
        results = {
            'cnn_results': None,
            'vision_results': None,
            'combined_analysis': None
        }
        
        # CNN analysis
        cnn_results = self.extract_features_cnn(image_data)
        if cnn_results:
            results['cnn_results'] = cnn_results
        
        # Google Vision analysis
        vision_results = self.extract_features_google_vision(image_data)
        if vision_results:
            results['vision_results'] = vision_results
        
        # Combine results
        combined_analysis = self._combine_analyses(cnn_results, vision_results)
        results['combined_analysis'] = combined_analysis
        
        return results
    
    def _combine_analyses(self, cnn_results, vision_results):
        """Combine CNN and Google Vision results"""
        combined = {
            'primary_food_type': 'unknown',
            'confidence': 0.0,
            'ingredients': [],
            'cooking_method': 'unknown'
        }
        
        try:
            # Primary food type from CNN
            if cnn_results and cnn_results.get('confidence', 0) > 0.6:
                combined['primary_food_type'] = cnn_results['food_category']
                combined['confidence'] = cnn_results['confidence']
            
            # Enhance with Google Vision labels
            if vision_results and vision_results.get('food_labels'):
                for label in vision_results['food_labels']:
                    if label['score'] > 0.7:
                        # Update primary food type if Google Vision has higher confidence
                        if label['score'] > combined['confidence']:
                            combined['primary_food_type'] = label['description']
                            combined['confidence'] = label['score']
                        
                        # Add to ingredients if it's a known ingredient
                        if self._is_ingredient(label['description']):
                            combined['ingredients'].append(label['description'])
            
            # Infer cooking method
            combined['cooking_method'] = self._infer_cooking_method(combined['primary_food_type'])
            
        except Exception as e:
            self.logger.error(f"Error combining analyses: {e}")
        
        return combined
    
    def _is_ingredient(self, label):
        """Check if a label represents an ingredient"""
        ingredients_keywords = [
            'tomato', 'onion', 'garlic', 'cheese', 'chicken', 'beef', 'fish',
            'rice', 'pasta', 'bread', 'lettuce', 'carrot', 'potato', 'mushroom',
            'pepper', 'herb', 'spice', 'oil', 'butter', 'egg', 'milk'
        ]
        return any(keyword in label.lower() for keyword in ingredients_keywords)
    
    def _infer_cooking_method(self, food_type):
        """Infer cooking method from food type"""
        cooking_methods = {
            'pizza': 'baked',
            'burger': 'grilled',
            'pasta': 'boiled',
            'salad': 'raw',
            'soup': 'boiled',
            'sandwich': 'assembled',
            'chicken': 'roasted',
            'fish': 'grilled',
            'curry': 'simmered',
            'stir_fry': 'stir_fried'
        }
        return cooking_methods.get(food_type, 'cooked')