const imageUploadForm = document.getElementById('image-upload-form');
const imageInput = document.getElementById('image-input');
const resultContainer = document.getElementById('result-container');

imageUploadForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    
    const formData = new FormData();
    formData.append('image', imageInput.files[0]);

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error('Network response was not ok');
        }

        const data = await response.json();
        displayResult(data.recipe);
    } catch (error) {
        console.error('Error uploading image:', error);
        resultContainer.innerHTML = 'Error generating recipe. Please try again.';
    }
});

function displayResult(recipe) {
    resultContainer.innerHTML = `<h2>Generated Recipe:</h2><p>${recipe}</p>`;
}

class ImageUploadHandler {
    constructor() {
        this.maxFileSize = 16 * 1024 * 1024; // 16MB
        this.allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
    }

    validateFile(file) {
        const errors = [];

        if (!file) {
            errors.push('No file selected');
            return errors;
        }

        // Check file type
        if (!this.allowedTypes.includes(file.type)) {
            errors.push('Invalid file type. Please upload a JPEG, PNG, GIF, or WebP image.');
        }

        // Check file size
        if (file.size > this.maxFileSize) {
            errors.push(`File size too large. Maximum size is ${this.maxFileSize / (1024 * 1024)}MB.`);
        }

        // Check if it's actually an image
        if (!file.type.startsWith('image/')) {
            errors.push('Selected file is not an image.');
        }

        return errors;
    }

    async processImage(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            
            reader.onload = (e) => {
                const img = new Image();
                img.onload = () => {
                    resolve({
                        file: file,
                        dataUrl: e.target.result,
                        width: img.width,
                        height: img.height,
                        size: file.size,
                        type: file.type
                    });
                };
                img.onerror = () => reject(new Error('Invalid image file'));
                img.src = e.target.result;
            };
            
            reader.onerror = () => reject(new Error('Failed to read file'));
            reader.readAsDataURL(file);
        });
    }

    createThumbnail(file, maxWidth = 300, maxHeight = 300) {
        return new Promise((resolve) => {
            const canvas = document.createElement('canvas');
            const ctx = canvas.getContext('2d');
            const img = new Image();

            img.onload = () => {
                // Calculate new dimensions
                let { width, height } = img;
                
                if (width > height) {
                    if (width > maxWidth) {
                        height = (height * maxWidth) / width;
                        width = maxWidth;
                    }
                } else {
                    if (height > maxHeight) {
                        width = (width * maxHeight) / height;
                        height = maxHeight;
                    }
                }

                canvas.width = width;
                canvas.height = height;

                // Draw and convert to data URL
                ctx.drawImage(img, 0, 0, width, height);
                resolve(canvas.toDataURL('image/jpeg', 0.8));
            };

            const reader = new FileReader();
            reader.onload = (e) => img.src = e.target.result;
            reader.readAsDataURL(file);
        });
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    getImageInfo(file) {
        return {
            name: file.name,
            size: this.formatFileSize(file.size),
            type: file.type,
            lastModified: new Date(file.lastModified).toLocaleDateString()
        };
    }
}

// Export for use in main app
window.ImageUploadHandler = ImageUploadHandler;