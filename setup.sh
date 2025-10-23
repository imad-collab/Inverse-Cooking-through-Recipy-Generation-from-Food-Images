#!/bin/bash

echo "🍳 Setting up Inverse Cooking App..."

# Create necessary directories
mkdir -p backend/uploads
mkdir -p backend/data/models
mkdir -p backend/data/samples
mkdir -p frontend/assets/icons

# Backend setup
echo "📦 Installing Python dependencies..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "🔑 Creating environment file..."
    cat > .env << 'EOL'
SECRET_KEY=your-secret-key-change-in-production
GOOGLE_VISION_API_KEY=your-google-vision-api-key-here
CNN_MODEL_PATH=data/models/food_classifier.h5
T5_MODEL_NAME=google/flan-t5-base
FLASK_ENV=development
EOL
fi

# Go back to root directory
cd ..

echo "✅ Setup complete!"
echo ""
echo "📋 To run the application:"
echo "1. Backend: cd backend && source venv/bin/activate && python app.py"
echo "2. Frontend: Open frontend/index.html in your browser"
echo ""
echo "📝 Important notes:"
echo "- Add your Google Vision API key to backend/.env"
echo "- The app will work with T5 model only (downloads automatically)"
echo "- For full functionality, train a CNN model for food classification"
echo ""
echo "🚀 Ready for your tech meetup demo!"
