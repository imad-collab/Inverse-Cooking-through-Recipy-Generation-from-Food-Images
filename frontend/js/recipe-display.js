class RecipeDisplayManager {
    constructor() {
        this.animationDelay = 100;
    }

    animateRecipeDisplay(recipe) {
        const sections = [
            { element: document.querySelector('.recipe-header'), delay: 0 },
            { element: document.querySelector('.recipe-description'), delay: 200 },
            { element: document.querySelector('.ingredients-section'), delay: 400 },
            { element: document.querySelector('.instructions-section'), delay: 600 },
            { element: document.querySelector('.additional-info'), delay: 800 },
            { element: document.querySelector('.recipe-actions'), delay: 1000 }
        ];

        sections.forEach(({ element, delay }) => {
            if (element) {
                element.style.opacity = '0';
                element.style.transform = 'translateY(20px)';
                
                setTimeout(() => {
                    element.style.transition = 'all 0.5s ease';
                    element.style.opacity = '1';
                    element.style.transform = 'translateY(0)';
                }, delay);
            }
        });
    }

    createIngredientsList(ingredients) {
        const list = document.createElement('ul');
        list.className = 'ingredients-list';

        ingredients.forEach((ingredient, index) => {
            const li = document.createElement('li');
            li.textContent = ingredient;
            li.style.animationDelay = `${index * 0.1}s`;
            li.classList.add('slide-in-left');
            list.appendChild(li);
        });

        return list;
    }

    createInstructionsList(instructions) {
        const list = document.createElement('ol');
        list.className = 'instructions-list';

        instructions.forEach((instruction, index) => {
            const li = document.createElement('li');
            li.textContent = instruction;
            li.style.animationDelay = `${index * 0.2}s`;
            li.classList.add('slide-in-right');
            list.appendChild(li);
        });

        return list;
    }

    addCookingTimer() {
        const instructionItems = document.querySelectorAll('.instructions-list li');
        
        instructionItems.forEach((item, index) => {
            const text = item.textContent;
            const timeMatch = text.match(/(\d+)\s*(minutes?|mins?|seconds?|secs?|hours?|hrs?)/i);
            
            if (timeMatch) {
                const button = document.createElement('button');
                button.className = 'timer-btn';
                button.innerHTML = '<i class="fas fa-stopwatch"></i>';
                button.title = `Set timer for ${timeMatch[0]}`;
                button.onclick = () => this.startTimer(timeMatch[1], timeMatch[2]);
                
                item.appendChild(button);
            }
        });
    }

    startTimer(duration, unit) {
        let seconds = parseInt(duration);
        
        if (unit.toLowerCase().includes('minute') || unit.toLowerCase().includes('min')) {
            seconds *= 60;
        } else if (unit.toLowerCase().includes('hour') || unit.toLowerCase().includes('hr')) {
            seconds *= 3600;
        }

        const timerModal = this.createTimerModal(seconds);
        document.body.appendChild(timerModal);
        this.runTimer(seconds, timerModal);
    }

    createTimerModal(totalSeconds) {
        const modal = document.createElement('div');
        modal.className = 'modal timer-modal show';
        
        modal.innerHTML = `
            <div class="modal-content">
                <div class="modal-header">
                    <h3 class="modal-title">Cooking Timer</h3>
                    <button class="modal-close">&times;</button>
                </div>
                <div class="timer-display">
                    <div class="time-remaining">${this.formatTime(totalSeconds)}</div>
                    <div class="timer-progress">
                        <div class="timer-progress-bar"></div>
                    </div>
                </div>
                <div class="timer-controls">
                    <button class="btn btn-secondary timer-pause">Pause</button>
                    <button class="btn btn-outline timer-stop">Stop</button>
                </div>
            </div>
        `;

        modal.querySelector('.modal-close').onclick = () => modal.remove();
        modal.querySelector('.timer-stop').onclick = () => modal.remove();

        return modal;
    }

    runTimer(totalSeconds, modal) {
        let remaining = totalSeconds;
        const timeDisplay = modal.querySelector('.time-remaining');
        const progressBar = modal.querySelector('.timer-progress-bar');
        const pauseBtn = modal.querySelector('.timer-pause');
        
        let interval;
        let isPaused = false;

        const updateTimer = () => {
            timeDisplay.textContent = this.formatTime(remaining);
            const progress = ((totalSeconds - remaining) / totalSeconds) * 100;
            progressBar.style.width = `${progress}%`;

            if (remaining <= 0) {
                clearInterval(interval);
                this.showTimerComplete(modal);
            } else {
                remaining--;
            }
        };

        interval = setInterval(updateTimer, 1000);

        pauseBtn.onclick = () => {
            if (isPaused) {
                interval = setInterval(updateTimer, 1000);
                pauseBtn.textContent = 'Pause';
                isPaused = false;
            } else {
                clearInterval(interval);
                pauseBtn.textContent = 'Resume';
                isPaused = true;
            }
        };
    }

    formatTime(seconds) {
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor((seconds % 3600) / 60);
        const secs = seconds % 60;

        if (hours > 0) {
            return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
        } else {
            return `${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
        }
    }

    showTimerComplete(modal) {
        modal.querySelector('.modal-content').innerHTML = `
            <div class="timer-complete">
                <i class="fas fa-bell timer-bell"></i>
                <h3>Time's Up!</h3>
                <p>Your cooking timer has finished.</p>
                <button class="btn btn-primary" onclick="this.closest('.modal').remove()">
                    OK
                </button>
            </div>
        `;

        if ('Notification' in window && Notification.permission === 'granted') {
            new Notification('Cooking Timer', {
                body: 'Your cooking timer has finished!',
                icon: '/assets/icons/timer.png'
            });
        }
    }
}

window.RecipeDisplayManager = RecipeDisplayManager;
