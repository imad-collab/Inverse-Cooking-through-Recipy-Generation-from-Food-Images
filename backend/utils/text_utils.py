def clean_recipe_text(text):
    # Remove any unwanted characters or formatting
    cleaned_text = text.replace('\n', ' ').strip()
    return cleaned_text

def format_recipe(ingredients, instructions):
    # Format the recipe into a structured string
    formatted_recipe = "Ingredients:\n"
    for ingredient in ingredients:
        formatted_recipe += f"- {ingredient}\n"
    
    formatted_recipe += "\nInstructions:\n"
    for step in instructions:
        formatted_recipe += f"{step}\n"
    
    return formatted_recipe