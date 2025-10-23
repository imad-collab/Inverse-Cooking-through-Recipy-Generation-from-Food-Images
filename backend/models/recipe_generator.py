from transformers import T5ForConditionalGeneration, T5Tokenizer
import torch
import logging
import re

class RecipeGenerator:
    def __init__(self, model_name='google/flan-t5-base'):
        self.logger = logging.getLogger(__name__)
        self.model_name = model_name
        
        try:
            # Load T5 model and tokenizer
            self.tokenizer = T5Tokenizer.from_pretrained(model_name)
            self.model = T5ForConditionalGeneration.from_pretrained(model_name)
            
            # Set device
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
            self.model.to(self.device)
            
            self.logger.info(f"Loaded T5 model: {model_name} on device: {self.device}")
            
        except Exception as e:
            self.logger.error(f"Error loading T5 model: {e}")
            self.model = None
            self.tokenizer = None
    
    def generate_recipe(self, image_analysis, max_length=512):
        """Generate recipe from image analysis"""
        if not self.model or not self.tokenizer:
            return self._fallback_recipe(image_analysis)
        
        try:
            # Create prompt from image analysis
            prompt = self._create_prompt(image_analysis)
            
            # Tokenize input
            inputs = self.tokenizer.encode(prompt, return_tensors='pt', max_length=512, truncation=True)
            inputs = inputs.to(self.device)
            
            # Generate recipe
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs,
                    max_length=max_length,
                    num_beams=4,
                    temperature=0.8,
                    do_sample=True,
                    early_stopping=True,
                    pad_token_id=self.tokenizer.pad_token_id
                )
            
            # Decode output
            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Parse and format recipe
            formatted_recipe = self._format_recipe(generated_text, image_analysis)
            
            return formatted_recipe
            
        except Exception as e:
            self.logger.error(f"Error generating recipe: {e}")
            return self._fallback_recipe(image_analysis)
    
    def _create_prompt(self, image_analysis):
        """Create prompt for T5 model from image analysis"""
        combined_analysis = image_analysis.get('combined_analysis', {})
        
        food_type = combined_analysis.get('primary_food_type', 'dish')
        ingredients = combined_analysis.get('ingredients', [])
        cooking_method = combined_analysis.get('cooking_method', 'cooked')
        
        # Base prompt
        prompt = f"Generate a detailed cooking recipe for {food_type}. "
        
        # Add ingredients if available
        if ingredients:
            ingredients_str = ', '.join(ingredients[:5])  # Limit to 5 ingredients
            prompt += f"The dish contains ingredients like: {ingredients_str}. "
        
        # Add cooking method
        prompt += f"The dish is typically {cooking_method}. "
        
        # Request specific format
        prompt += "Please provide a complete recipe with ingredients list, cooking steps, and cooking time."
        
        return prompt
    
    def _format_recipe(self, generated_text, image_analysis):
        """Format the generated recipe into structured format"""
        combined_analysis = image_analysis.get('combined_analysis', {})
        
        # Basic recipe structure
        recipe = {
            'title': self._extract_title(generated_text, combined_analysis),
            'description': self._extract_description(generated_text),
            'prep_time': self._extract_time(generated_text, 'prep'),
            'cook_time': self._extract_time(generated_text, 'cook'),
            'total_time': self._extract_time(generated_text, 'total'),
            'servings': self._extract_servings(generated_text),
            'difficulty': self._estimate_difficulty(generated_text),
            'ingredients': self._extract_ingredients(generated_text, combined_analysis),
            'instructions': self._extract_instructions(generated_text),
            'tips': self._extract_tips(generated_text),
            'nutrition': self._estimate_nutrition(combined_analysis)
        }
        
        return recipe
    
    def _extract_title(self, text, analysis):
        """Extract recipe title"""
        food_type = analysis.get('primary_food_type', 'Delicious Dish')
        return f"Homemade {food_type.title()}"
    
    def _extract_description(self, text):
        """Extract recipe description"""
        # Look for description patterns in text
        sentences = text.split('.')
        for sentence in sentences[:3]:
            if len(sentence.strip()) > 20 and not any(word in sentence.lower() for word in ['step', 'ingredient', 'minute']):
                return sentence.strip() + '.'
        
        return "A delicious homemade dish perfect for any occasion."
    
    def _extract_time(self, text, time_type):
        """Extract cooking times"""
        patterns = {
            'prep': r'prep(?:aration)?\s*time[:\s]*(\d+)\s*(?:min|minutes|hour|hours)',
            'cook': r'cook(?:ing)?\s*time[:\s]*(\d+)\s*(?:min|minutes|hour|hours)',
            'total': r'total\s*time[:\s]*(\d+)\s*(?:min|minutes|hour|hours)'
        }
        
        pattern = patterns.get(time_type, patterns['cook'])
        match = re.search(pattern, text.lower())
        
        if match:
            return f"{match.group(1)} minutes"
        
        # Default times
        defaults = {'prep': '15 minutes', 'cook': '30 minutes', 'total': '45 minutes'}
        return defaults.get(time_type, '30 minutes')
    
    def _extract_servings(self, text):
        """Extract number of servings"""
        pattern = r'serves?\s*(\d+)|(\d+)\s*servings?'
        match = re.search(pattern, text.lower())
        
        if match:
            return int(match.group(1) or match.group(2))
        
        return 4  # Default servings
    
    def _estimate_difficulty(self, text):
        """Estimate recipe difficulty"""
        complex_words = ['marinate', 'sauté', 'julienne', 'blanch', 'reduce', 'emulsify']
        simple_words = ['mix', 'combine', 'heat', 'add', 'stir']
        
        text_lower = text.lower()
        complex_count = sum(1 for word in complex_words if word in text_lower)
        simple_count = sum(1 for word in simple_words if word in text_lower)
        
        if complex_count > 2:
            return 'Hard'
        elif complex_count > 0 or simple_count < 3:
            return 'Medium'
        else:
            return 'Easy'
    
    def _extract_ingredients(self, text, analysis):
        """Extract ingredients list"""
        ingredients = []
        
        # Try to find ingredients section
        lines = text.split('\n')
        in_ingredients_section = False
        
        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['ingredient', 'you need', 'required']):
                in_ingredients_section = True
                continue
            elif any(keyword in line.lower() for keyword in ['instruction', 'step', 'method', 'direction']):
                in_ingredients_section = False
                continue
            
            if in_ingredients_section and line:
                # Clean up ingredient line
                ingredient = re.sub(r'^\d+\.?\s*', '', line)  # Remove numbering
                ingredient = re.sub(r'^[-•*]\s*', '', ingredient)  # Remove bullets
                if len(ingredient) > 3:
                    ingredients.append(ingredient)
        
        # If no ingredients found, create from analysis
        if not ingredients:
            ingredients = self._generate_default_ingredients(analysis)
        
        return ingredients[:10]  # Limit to 10 ingredients
    
    def _extract_instructions(self, text):
        """Extract cooking instructions"""
        instructions = []
        
        # Try to find instructions section
        lines = text.split('\n')
        in_instructions_section = False
        
        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['instruction', 'step', 'method', 'direction']):
                in_instructions_section = True
                continue
            
            if in_instructions_section and line:
                # Clean up instruction line
                instruction = re.sub(r'^\d+\.?\s*', '', line)  # Remove numbering
                instruction = re.sub(r'^[-•*]\s*', '', instruction)  # Remove bullets
                if len(instruction) > 10:
                    instructions.append(instruction)
        
        # If no instructions found, create basic ones
        if not instructions:
            instructions = [
                "Prepare all ingredients and preheat cooking equipment.",
                "Follow the traditional cooking method for this dish.",
                "Cook until done and season to taste.",
                "Serve hot and enjoy!"
            ]
        
        return instructions
    
    def _extract_tips(self, text):
        """Extract cooking tips"""
        tips = []
        tip_keywords = ['tip', 'note', 'hint', 'suggestion', 'advice']
        
        sentences = text.split('.')
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in tip_keywords):
                tip = sentence.strip()
                if len(tip) > 10:
                    tips.append(tip)
        
        # Default tips
        if not tips:
            tips = [
                "Taste and adjust seasoning as needed.",
                "Fresh ingredients will enhance the flavor."
            ]
        
        return tips[:3]  # Limit to 3 tips
    
    def _estimate_nutrition(self, analysis):
        """Estimate basic nutrition info"""
        food_type = analysis.get('primary_food_type', '').lower()
        
        # Basic nutrition estimates based on food type
        nutrition_map = {
            'salad': {'calories': 150, 'protein': '5g', 'carbs': '15g', 'fat': '8g'},
            'pizza': {'calories': 350, 'protein': '15g', 'carbs': '40g', 'fat': '15g'},
            'soup': {'calories': 200, 'protein': '8g', 'carbs': '20g', 'fat': '6g'},
            'pasta': {'calories': 400, 'protein': '12g', 'carbs': '60g', 'fat': '10g'},
            'chicken': {'calories': 300, 'protein': '30g', 'carbs': '5g', 'fat': '15g'},
        }
        
        return nutrition_map.get(food_type, {
            'calories': 250,
            'protein': '15g',
            'carbs': '30g',
            'fat': '10g'
        })
    
    def _generate_default_ingredients(self, analysis):
        """Generate default ingredients based on analysis"""
        food_type = analysis.get('primary_food_type', '').lower()
        detected_ingredients = analysis.get('ingredients', [])
        
        # Base ingredients for common dishes
        ingredient_map = {
            'pizza': ['pizza dough', 'tomato sauce', 'mozzarella cheese', 'olive oil'],
            'pasta': ['pasta', 'olive oil', 'garlic', 'parmesan cheese'],
            'salad': ['mixed greens', 'olive oil', 'vinegar', 'salt'],
            'soup': ['broth', 'vegetables', 'seasonings', 'herbs'],
            'chicken': ['chicken', 'salt', 'pepper', 'herbs', 'oil'],
        }
        
        base_ingredients = ingredient_map.get(food_type, ['main ingredient', 'seasonings', 'cooking oil'])
        
        # Combine with detected ingredients
        all_ingredients = base_ingredients + detected_ingredients
        
        # Remove duplicates while preserving order
        seen = set()
        unique_ingredients = []
        for ingredient in all_ingredients:
            if ingredient.lower() not in seen:
                seen.add(ingredient.lower())
                unique_ingredients.append(ingredient)
        
        return unique_ingredients
    
    def _fallback_recipe(self, image_analysis):
        """Fallback recipe when T5 model fails"""
        combined_analysis = image_analysis.get('combined_analysis', {})
        food_type = combined_analysis.get('primary_food_type', 'dish')
        
        return {
            'title': f"Simple {food_type.title()}",
            'description': f"A basic recipe for {food_type}.",
            'prep_time': '15 minutes',
            'cook_time': '30 minutes',
            'total_time': '45 minutes',
            'servings': 4,
            'difficulty': 'Medium',
            'ingredients': self._generate_default_ingredients(combined_analysis),
            'instructions': [
                "Prepare all ingredients according to standard methods.",
                f"Cook the {food_type} using appropriate techniques.",
                "Season to taste and serve hot."
            ],
            'tips': ["Use fresh ingredients for best results."],
            'nutrition': self._estimate_nutrition(combined_analysis)
        }