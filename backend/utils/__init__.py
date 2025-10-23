import os
from werkzeug.utils import secure_filename
from PIL import Image
import io

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    """Check if the uploaded file has an allowed extension"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_upload_file(file, upload_folder):
    """Save uploaded file to specified folder"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(upload_folder, filename)
        
        # Create upload folder if it doesn't exist
        os.makedirs(upload_folder, exist_ok=True)
        
        file.save(filepath)
        return filepath
    return None

def validate_image(image_data):
    """Validate if the data is a valid image"""
    try:
        image = Image.open(io.BytesIO(image_data))
        image.verify()
        return True
    except Exception:
        return False

def get_image_info(image_data):
    """Get basic image information"""
    try:
        image = Image.open(io.BytesIO(image_data))
        return {
            'format': image.format,
            'mode': image.mode,
            'size': image.size,
            'has_transparency': image.mode in ('RGBA', 'LA') or 'transparency' in image.info
        }
    except Exception:
        return None