# Inverse Cooking Application

## Overview
The Inverse Cooking Application is a full-stack AI application that generates cooking recipes from food images. It utilizes advanced computer vision techniques to analyze images and natural language processing (NLP) methods to generate coherent and relevant recipes.

## Project Structure
The project is organized into the following main directories:

- **backend**: Contains the Flask application, models for image processing and recipe generation, and utility functions.
- **frontend**: Contains the HTML, CSS, and JavaScript files for the user interface.
- **data**: Stores trained model files and sample images for testing.
- **tests**: Contains unit tests for backend functionality and model components.

## Technologies Used
- **Backend**: Flask, TensorFlow, Hugging Face Transformers
- **Frontend**: HTML, CSS, JavaScript
- **Database**: Not applicable (currently using in-memory storage)
- **APIs**: Google Vision API for image processing

## Setup Instructions
1. **Clone the repository**:
   ```
   git clone <repository-url>
   cd inverse-cooking-app
   ```

2. **Install backend dependencies**:
   Navigate to the `backend` directory and install the required packages:
   ```
   cd backend
   pip install -r requirements.txt
   ```

3. **Run the Flask application**:
   Start the backend server:
   ```
   python app.py
   ```

4. **Open the frontend**:
   Open `frontend/index.html` in your web browser to access the application.

## Usage
1. Upload a food image using the provided interface.
2. The application will process the image and generate a recipe based on the detected ingredients.
3. View the generated recipe displayed on the frontend.

## Contributing
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.