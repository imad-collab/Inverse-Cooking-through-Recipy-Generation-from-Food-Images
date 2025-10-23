class InverseCookingApp {
    constructor() {
        this.apiBaseUrl = 'http://192.168.0.106:5003/api';
        this.currentImageFile = null;
        this.currentResults = null;
        
        this.initializeElements();
        this.bindEvents();
        this.showSection('upload');
    }

    initializeElements() {
        // Sections
        this.uploadSection = document.getElementById('uploadSection');
        this.loadingSection = document.getElementById('loadingSection');
        this.resultsSection = document.getElementById('resultsSection');
        this.errorSection = document.getElementById('errorSection');

        // Upload elements
        this.uploadArea = document.getElementById('uploadArea');
        this.imageInput = document.getElementById('imageInput');
        this.uploadBtn = document.getElementById('uploadBtn');
        this.imagePreview = document.getElementById('imagePreview');
        this.previewImg = document.getElementById('previewImg');

        // Action buttons
        this.analyzeBtn = document.getElementById('analyzeBtn');
        this.changeImageBtn = document.getElementById('changeImageBtn');
        this.retryBtn = document.getElementById('retryBtn');
        this.tryAnotherBtn = document.getElementById('tryAnotherBtn');

        // Loading elements
        this.loadingText = document.getElementById('loadingText');
        this.progressFill = document.getElementById('progressFill');

        // Error elements
        this.errorMessage = document.getElementById('errorMessage');

        // Recipe action buttons
        this.saveRecipeBtn = document.getElementById('saveRecipeBtn');
        this.shareRecipeBtn = document.getElementById('shareRecipeBtn');
    }

    bindEvents() {
        // Upload events
        this.uploadBtn.addEventListener('click', () => this.imageInput.click());
        this.uploadArea.addEventListener('click', () => this.imageInput.click());
        this.imageInput.addEventListener('change', (e) => this.handleImageSelect(e));

        // Drag and drop events
        this.uploadArea.addEventListener('dragover', (e) => this.handleDragOver(e));
        this.uploadArea.addEventListener('dragleave', (e) => this.handleDragLeave(e));
        this.uploadArea.addEventListener('drop', (e) => this.handleDrop(e));

        // Action button events
        this.analyzeBtn.addEventListener('click', () => this.analyzeImage());
        this.changeImageBtn.addEventListener('click', () => this.resetToUpload());
        this.retryBtn.addEventListener('click', () => this.analyzeImage());
        this.tryAnotherBtn.addEventListener('click', () => this.resetToUpload());

        // Recipe action events
        this.saveRecipeBtn.addEventListener('click', () => this.saveRecipe());
        this.shareRecipeBtn.addEventListener('click', () => this.shareRecipe());
    }

    handleImageSelect(event) {
        const file = event.target.files[0];
        if (file) {
            this.processImageFile(file);
        }
    }

    handleDragOver(event) {
        event.preventDefault();
        this.uploadArea.classList.add('dragover');
    }

    handleDragLeave(event) {
        event.preventDefault();
        this.uploadArea.classList.remove('dragover');
    }

    handleDrop(event) {
        event.preventDefault();
        this.uploadArea.classList.remove('dragover');
        
        const files = event.dataTransfer.files;
        if (files.length > 0) {
            const file = files[0];
            if (this.isValidImageFile(file)) {
                this.processImageFile(file);
            } else {
                this.showToast('Please upload a valid image file.', 'error');
            }
        }
    }

    isValidImageFile(file) {
        const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
        return allowedTypes.includes(file.type);
    }

    processImageFile(file) {
        if (!this.isValidImageFile(file)) {
            this.showToast('Please upload a valid image file.', 'error');
            return;
        }

        if (file.size > 16 * 1024 * 1024) { // 16MB limit
            this.showToast('File size too large. Please upload an image smaller than 16MB.', 'error');
            return;
        }

        this.currentImageFile = file;
        
        // Create preview
        const reader = new FileReader();
        reader.onload = (e) => {
            this.previewImg.src = e.target.result;
            this.showImagePreview();
        };
        reader.readAsDataURL(file);
    }

    showImagePreview() {
        this.imagePreview.style.display = 'block';
        this.uploadArea.style.display = 'none';
        this.imagePreview.classList.add('fade-in-up');
    }

    async analyzeImage() {
        if (!this.currentImageFile) {
            this.showToast('Please select an image first.', 'error');
            return;
        }

        try {
            this.showSection('loading');
            this.startLoadingAnimation();

            const formData = new FormData();
            formData.append('image', this.currentImageFile);

            const response = await fetch(`${this.apiBaseUrl}/analyze-image`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error('Primary analyze failed');
            }

            const data = await response.json();

            if (data.success) {
                this.currentResults = data;
                this.displayResults(data);
                this.showSection('results');
                this.showToast('Recipe generated successfully!', 'success');
            } else {
                throw new Error(data.error || 'Failed to analyze image');
            }

        } catch (error) {
            console.error('Error analyzing image:', error);
            this.showToast('Primary analysis failed, using agentic fallback...', 'info');
            await this.agenticFallback();
        } finally {
            this.stopLoadingAnimation();
        }
    }

    async agenticFallback() {
        try {
            const formData = new FormData();
            formData.append('image', this.currentImageFile);

            const resp = await fetch(`${this.apiBaseUrl}/agentic-generate`, {
                method: 'POST',
                body: formData
            });

            if (!resp.ok) {
                throw new Error('Agentic endpoint failed');
            }

            const data = await resp.json();

            if (data.success && data.agentic) {
                // Build minimal results object to reuse displayResults
                const fakeResults = {
                    image_analysis: {
                        primary_food_type: data.agentic.caption.split('—')[0].trim(),
                        confidence: 0.9,
                        ingredients: data.agentic.summary.match(/: (.*)\./)?.[1]?.split(',').map(i => i.trim()) || []
                    },
                    recipe: {
                        title: data.agentic.caption,
                        description: data.agentic.description,
                        total_time: 'N/A',
                        servings: 'N/A',
                        difficulty: 'Unknown',
                        ingredients: data.agentic.summary ? (data.agentic.summary.match(/: (.*)\./)?.[1]?.split(',').map(i=>i.trim()) || []) : [],
                        instructions: [data.agentic.summary],
                        nutrition: {},
                        tips: data.agentic.tips || []
                    },
                    metadata: { fallback: true, generated_at: data.agentic.generated_at }
                };

                this.currentResults = fakeResults;
                this.displayResults(fakeResults);
                this.showSection('results');
                this.showToast('Agentic description generated', 'success');
                return;
            }

            throw new Error(data.error || 'No agentic data');
        } catch (err) {
            console.error('Agentic fallback failed:', err);
            this.showError('Failed to analyze image. Please try again.');
        }
    }

    startLoadingAnimation() {
        const messages = [
            'Analyzing your food image...',
            'Identifying ingredients...',
            'Generating recipe with AI...',
            'Almost ready...'
        ];

        let messageIndex = 0;
        this.loadingInterval = setInterval(() => {
            if (messageIndex < messages.length) {
                this.loadingText.textContent = messages[messageIndex];
                messageIndex++;
            }
        }, 1500);
    }

    stopLoadingAnimation() {
        if (this.loadingInterval) {
            clearInterval(this.loadingInterval);
        }
    }

    displayResults(data) {
        const { image_analysis, recipe, metadata } = data;
        
        // Display image analysis
        this.displayImageAnalysis(image_analysis, metadata);
        
        // Display recipe
        this.displayRecipe(recipe);
    }

    displayImageAnalysis(analysis, metadata) {
        // Detected food
        const detectedFood = document.getElementById('detectedFood');
        const confidence = document.getElementById('confidence');
        
        detectedFood.textContent = analysis.primary_food_type || 'Unknown';
        
        const confidencePercent = Math.round((analysis.confidence || 0) * 100);
        confidence.textContent = `${confidencePercent}% confidence`;
        
        // Ingredients
        const ingredientsList = document.getElementById('ingredientsList');
        ingredientsList.innerHTML = '';
        
        if (analysis.ingredients && analysis.ingredients.length > 0) {
            analysis.ingredients.forEach(ingredient => {
                const tag = document.createElement('span');
                tag.className = 'ingredient-tag';
                tag.textContent = ingredient;
                ingredientsList.appendChild(tag);
            });
        } else {
            ingredientsList.innerHTML = '<span class="ingredient-tag">No specific ingredients detected</span>';
        }
    }

    displayRecipe(recipe) {
        // Recipe header
        document.getElementById('recipeTitle').textContent = recipe.title || 'Generated Recipe';
        document.getElementById('recipeDescription').textContent = recipe.description || 'A delicious recipe generated from your image.';
        
        // Recipe meta
        document.getElementById('totalTime').textContent = recipe.total_time || '45 min';
        document.getElementById('servings').textContent = `${recipe.servings || 4} servings`;
        document.getElementById('difficulty').textContent = recipe.difficulty || 'Medium';
        
        // Ingredients
        const ingredientsList = document.getElementById('recipeIngredients');
        ingredientsList.innerHTML = '';
        
        if (recipe.ingredients && recipe.ingredients.length > 0) {
            recipe.ingredients.forEach(ingredient => {
                const li = document.createElement('li');
                li.textContent = ingredient;
                ingredientsList.appendChild(li);
            });
        }
        
        // Instructions
        const instructionsList = document.getElementById('recipeInstructions');
        instructionsList.innerHTML = '';
        
        if (recipe.instructions && recipe.instructions.length > 0) {
            recipe.instructions.forEach(instruction => {
                const li = document.createElement('li');
                li.textContent = instruction;
                instructionsList.appendChild(li);
            });
        }
        
        // Nutrition
        const nutritionInfo = document.getElementById('nutritionInfo');
        nutritionInfo.innerHTML = '';
        
        if (recipe.nutrition) {
            Object.entries(recipe.nutrition).forEach(([key, value]) => {
                const item = document.createElement('div');
                item.className = 'nutrition-item';
                item.innerHTML = `
                    <span class="nutrition-value">${value}</span>
                    <span class="nutrition-label">${key}</span>
                `;
                nutritionInfo.appendChild(item);
            });
        }
        
        // Tips
        const tipsList = document.getElementById('recipeTips');
        tipsList.innerHTML = '';
        
        if (recipe.tips && recipe.tips.length > 0) {
            recipe.tips.forEach(tip => {
                const li = document.createElement('li');
                li.textContent = tip;
                tipsList.appendChild(li);
            });
        }
    }

    showSection(sectionName) {
        // Hide all sections
        [this.uploadSection, this.loadingSection, this.resultsSection, this.errorSection].forEach(section => {
            section.style.display = 'none';
        });

        // Show requested section
        switch (sectionName) {
            case 'upload':
                this.uploadSection.style.display = 'block';
                break;
            case 'loading':
                this.loadingSection.style.display = 'block';
                break;
            case 'results':
                this.resultsSection.style.display = 'block';
                this.resultsSection.classList.add('fade-in-up');
                break;
            case 'error':
                this.errorSection.style.display = 'block';
                break;
        }
    }

    showError(message) {
        this.errorMessage.textContent = message;
        this.showSection('error');
        this.showToast(message, 'error');
    }

    resetToUpload() {
        this.currentImageFile = null;
        this.currentResults = null;
        this.imageInput.value = '';
        this.imagePreview.style.display = 'none';
        this.uploadArea.style.display = 'block';
        this.showSection('upload');
    }

    async saveRecipe() {
        if (!this.currentResults) {
            this.showToast('No recipe to save', 'error');
            return;
        }

        try {
            // For demo purposes, save to localStorage
            const savedRecipes = JSON.parse(localStorage.getItem('savedRecipes') || '[]');
            const recipeToSave = {
                id: Date.now(),
                ...this.currentResults.recipe,
                savedAt: new Date().toISOString()
            };
            
            savedRecipes.push(recipeToSave);
            localStorage.setItem('savedRecipes', JSON.stringify(savedRecipes));
            
            this.showToast('Recipe saved successfully!', 'success');
        } catch (error) {
            console.error('Error saving recipe:', error);
            this.showToast('Failed to save recipe', 'error');
        }
    }

    shareRecipe() {
        if (!this.currentResults) {
            this.showToast('No recipe to share', 'error');
            return;
        }

        const recipe = this.currentResults.recipe;
        const shareText = `Check out this ${recipe.title} recipe I generated with Inverse Cooking!\n\nIngredients:\n${recipe.ingredients?.slice(0, 5).join('\n') || 'See full recipe'}\n\n#InverseCooking #AIRecipe`;

        if (navigator.share) {
            navigator.share({
                title: recipe.title,
                text: shareText,
                url: window.location.href
            }).catch(err => console.log('Error sharing:', err));
        } else {
            // Fallback to clipboard
            navigator.clipboard.writeText(shareText).then(() => {
                this.showToast('Recipe copied to clipboard!', 'success');
            }).catch(() => {
                this.showToast('Unable to share recipe', 'error');
            });
        }
    }

    showToast(message, type = 'info') {
        // Remove existing toasts
        const existingToasts = document.querySelectorAll('.toast');
        existingToasts.forEach(toast => toast.remove());

        // Create new toast
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icons = {
            success: 'fas fa-check-circle',
            error: 'fas fa-exclamation-circle',
            info: 'fas fa-info-circle'
        };

        toast.innerHTML = `
            <div class="toast-content">
                <i class="toast-icon ${icons[type]}"></i>
                <span class="toast-message">${message}</span>
                <button class="toast-close">&times;</button>
            </div>
        `;

        document.body.appendChild(toast);

        // Show toast
        setTimeout(() => toast.classList.add('show'), 100);

        // Auto hide after 5 seconds
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }, 5000);

        // Close button
        toast.querySelector('.toast-close').addEventListener('click', () => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        });
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new InverseCookingApp();
});