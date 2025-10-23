from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import random
import base64
import io
from PIL import Image
from datetime import datetime
import os
import openai
from google.cloud import vision

app = Flask(__name__)
CORS(app)

openai.api_key = os.environ.get("OPENAI_API_KEY")
vision_client = None
try:
    vision_client = vision.ImageAnnotatorClient()
except Exception as e:
    vision_client = None
    print("Warning: Google Vision client not initialized:", str(e))

@app.route('/')
def home():
    return jsonify({"message": "Inverse Cooking API - Demo Version"})

@app.route('/api/analyze-image', methods=['POST'])
def analyze_image():
    try:
        if 'image' not in request.files:
            return jsonify({"success": False, "error": "No image file provided"}), 400
        image_file = request.files['image']
        if image_file.filename == '':
            return jsonify({"success": False, "error": "No image file selected"}), 400

        image = Image.open(image_file.stream)
        food_types = ["Pasta", "Pizza", "Burger", "Salad", "Soup", "Stir Fry", "Sandwich", "Curry"]
        detected_food = random.choice(food_types)

        recipes = {
            "Pasta": {
                "title": "Delicious Pasta Carbonara",
                "description": "A classic Italian pasta dish with eggs, cheese, and pancetta",
                "total_time": "25 minutes",
                "servings": 4,
                "difficulty": "Medium",
                "ingredients": [
                    "400g spaghetti",
                    "200g pancetta or bacon",
                    "3 large eggs",
                    "100g Parmesan cheese",
                    "Black pepper to taste",
                    "Salt for pasta water"
                ],
                "instructions": [
                    "Boil salted water and cook spaghetti for 8-10 minutes until al dente",
                    "Fry pancetta in a large pan until crispy, about 5 minutes",
                    "Whisk eggs with grated Parmesan cheese in a bowl",
                    "Drain pasta, reserving 1 cup pasta water",
                    "Add hot pasta to pancetta pan, remove from heat",
                    "Quickly stir in egg mixture, adding pasta water to prevent scrambling",
                    "Season with black pepper and serve immediately"
                ],
                "nutrition": {
                    "calories": "520",
                    "protein": "28g",
                    "carbs": "45g",
                    "fat": "22g"
                },
                "tips": [
                    "Don't let eggs scramble - mix off heat",
                    "Use room temperature eggs for best results",
                    "Save some pasta water for perfect texture"
                ]
            },
            "Pizza": {
                "title": "Homemade Margherita Pizza",
                "description": "Classic Italian pizza with tomato, mozzarella, and fresh basil",
                "total_time": "45 minutes",
                "servings": 2,
                "difficulty": "Medium",
                "ingredients": [
                    "200g pizza dough",
                    "100ml tomato sauce",
                    "150g fresh mozzarella",
                    "Fresh basil leaves",
                    "2 tbsp olive oil",
                    "Salt and pepper"
                ],
                "instructions": [
                    "Preheat oven to 250°C (480°F)",
                    "Roll out pizza dough on floured surface",
                    "Spread tomato sauce evenly, leaving border for crust",
                    "Tear mozzarella and distribute over sauce",
                    "Drizzle with olive oil, season with salt and pepper",
                    "Bake for 10-12 minutes until crust is golden",
                    "Add fresh basil leaves before serving"
                ],
                "nutrition": {
                    "calories": "380",
                    "protein": "18g",
                    "carbs": "35g",
                    "fat": "18g"
                },
                "tips": [
                    "Use a pizza stone for crispier crust",
                    "Don't overload with toppings",
                    "Let dough come to room temperature"
                ]
            }
        }

        recipe = recipes.get(detected_food, recipes["Pasta"])

        return jsonify({
            "success": True,
            "image_analysis": {
                "primary_food_type": detected_food,
                "confidence": round(random.uniform(0.85, 0.98), 2),
                "ingredients": recipe["ingredients"][:3]
            },
            "recipe": recipe,
            "metadata": {
                "processing_time": f"{random.uniform(1.5, 3.2):.1f}s",
                "image_size": f"{image.size[0]}x{image.size[1]}"
            }
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Error processing image: {str(e)}"
        }), 500

def simple_agent_generate(analysis, recipe):
    plan_steps = []
    plan_steps.append("Summarize detected food and confidence")
    plan_steps.append("List main ingredients")
    plan_steps.append("Create a short descriptive caption and a cooking-style summary")
    plan_steps.append("Return a concise recipe description and tips")
    primary = analysis.get("primary_food_type", "Food")
    confidence = int((analysis.get("confidence", 0.9)) * 100)
    ingredients = analysis.get("ingredients", []) if analysis else (recipe.get("ingredients", [])[:3] if recipe else [])
    caption = f"{primary} — a delicious dish detected with ~{confidence}% confidence."
    ing_txt = ", ".join(ingredients) if ingredients else "various ingredients"
    summary = f"This image appears to show {primary}. Key ingredients detected: {ing_txt}."
    tips = [
        "Taste and adjust seasoning as you cook.",
        "Use fresh ingredients for best flavor.",
        "Reserve a little cooking liquid to adjust texture."
    ]
    generated = {
        "caption": caption,
        "summary": summary,
        "description": f"{caption} {summary} Recommended quick tips: {tips[0]} {tips[1]}",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "tips": tips
    }
    return generated

@app.route('/api/agentic-generate', methods=['POST'])
def agentic_generate():
    try:
        analysis = {}
        recipe = {}
        if 'image' in request.files:
            image_file = request.files['image']
            image = Image.open(image_file.stream)
            food_types = ["Pasta", "Pizza", "Burger", "Salad", "Soup", "Stir Fry", "Sandwich", "Curry"]
            detected_food = random.choice(food_types)
            analysis = {
                "primary_food_type": detected_food,
                "confidence": round(random.uniform(0.80, 0.99), 2),
                "ingredients": [detected_food.lower(), "salt", "oil"]
            }
        else:
            payload = request.get_json(silent=True) or {}
            analysis = payload.get("image_analysis", payload)
        generated = simple_agent_generate(analysis, recipe)
        return jsonify({"success": True, "agentic": generated})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

def vision_labels_from_bytes(image_bytes, max_labels=8):
    if vision_client is None:
        return [{"description": "food", "score": 0.8}]
    image = vision.Image(content=image_bytes)
    response = vision_client.label_detection(image=image)
    labels = []
    if response and getattr(response, "label_annotations", None):
        for lbl in response.label_annotations[:max_labels]:
            labels.append({"description": lbl.description, "score": round(lbl.score, 2)})
    return labels

def call_llm_generate_description(labels, detected_food=None):
    label_text = ", ".join([l["description"] for l in labels]) if labels
