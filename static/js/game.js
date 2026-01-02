let currentPuzzle = [];
let currentSolution = [];
let initialPuzzle = [];
let timerInterval;
let timeSpent = 0;
let isGameActive = false;

// Initialize game on page load
window.addEventListener('load', async () => {
    await loadSavedProgress();
});

// Start new game
document.getElementById('newGameBtn').addEventListener('click', () => {
    if (confirm('Start a new game? Current progress will be lost.')) {
        startNewGame();
    }
});

async function startNewGame() {
    try {
        const response = await fetch(`/api/generate-puzzle/${DIFFICULTY}`);
        const data = await response.json();
        
        if (data.success) {
            currentPuzzle = data.puzzle;
            currentSolution = data.solution;
            initialPuzzle = JSON.parse(JSON.stringify(data.puzzle));
            
            timeSpent = 0;
            renderGrid();
            startTimer();
            isGameActive = true;
            
            // Delete old progress for this level
            await fetch(`/api/delete-progress/${DIFFICULTY}`, {
                method: 'DELETE'
            });
            
            hideMessage();
        }
    } catch (error) {
        showMessage('Failed to generate puzzle', 'error');
    }
}

async function loadSavedProgress() {
    try {
        const response = await fetch(`/api/load-progress/${DIFFICULTY}`);
        const data = await response.json();
        
        if (data.success) {
            currentPuzzle = data.puzzle_state;
            currentSolution = data.solution_state;
            initialPuzzle = data.initial_state;
            timeSpent = data.time_spent;
            
            renderGrid();
            startTimer();
            isGameActive = true;
            showMessage('Progress loaded', 'info');
            setTimeout(hideMessage, 2000);
        } else {
            startNewGame();
        }
    } catch (error) {
        startNewGame();
    }
}

function renderGrid() {
    const grid = document.getElementById('sudoku-grid');
    grid.innerHTML = '';
    
    for (let i = 0; i < 9; i++) {
        for (let j = 0; j < 9; j++) {
            const cell = document.createElement('div');
            cell.className = 'cell';
            
            const input = document.createElement('input');
            input.type = 'text';
            input.maxLength = 1;
            input.value = currentPuzzle[i][j] !== 0 ? currentPuzzle[i][j] : '';
            
            if (initialPuzzle[i][j] !== 0) {
                cell.classList.add('fixed');
                input.disabled = true;
            }
            
            input.addEventListener('input', (e) => {
                const value = e.target.value;
                if (value === '' || (value >= '1' && value <= '9')) {
                    currentPuzzle[i][j] = value === '' ? 0 : parseInt(value);
                    saveProgress();
                } else {
                    e.target.value = '';
                }
            });
            
            cell.appendChild(input);
            grid.appendChild(cell);
        }
    }
}

function startTimer() {
    if (timerInterval) clearInterval(timerInterval);
    
    timerInterval = setInterval(() => {
        if (isGameActive) {
            timeSpent++;
            document.getElementById('timer').textContent = formatTime(timeSpent);
            
            // Auto-save every 10 seconds
            if (timeSpent % 10 === 0) {
                saveProgress();
            }
        }
    }, 1000);
}

function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

async function saveProgress() {
    if (!isGameActive) return;
    
    try {
        await fetch('/api/save-progress', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                level: DIFFICULTY,
                puzzle_state: currentPuzzle,
                solution_state: currentSolution,
                initial_state: initialPuzzle,
                time_spent: timeSpent
            })
        });
    } catch (error) {
        console.error('Failed to save progress:', error);
    }
}

// Validate button
document.getElementById('validateBtn').addEventListener('click', () => {
    const cells = document.querySelectorAll('.cell');
    let allCorrect = true;
    
    cells.forEach((cell, index) => {
        const row = Math.floor(index / 9);
        const col = index % 9;
        const input = cell.querySelector('input');
        
        if (!cell.classList.contains('fixed')) {
            if (currentPuzzle[row][col] === currentSolution[row][col] && currentPuzzle[row][col] !== 0) {
                cell.classList.remove('incorrect');
                cell.classList.add('correct');
            } else if (currentPuzzle[row][col] !== 0) {
                cell.classList.remove('correct');
                cell.classList.add('incorrect');
                allCorrect = false;
            } else {
                cell.classList.remove('correct', 'incorrect');
                allCorrect = false;
            }
        }
    });
    
    if (allCorrect && isPuzzleComplete()) {
        showMessage('Perfect! All cells are correct!', 'success');
    } else {
        showMessage('Check the highlighted cells', 'info');
    }
});

// Reset button
document.getElementById('resetBtn').addEventListener('click', () => {
    if (confirm('Reset the puzzle to initial state?')) {
        currentPuzzle = JSON.parse(JSON.stringify(initialPuzzle));
        renderGrid();
        hideMessage();
    }
});

// Submit button
document.getElementById('submitBtn').addEventListener('click', async () => {
    if (!isPuzzleComplete()) {
        showMessage('Please complete all cells first!', 'error');
        return;
    }
    
    if (isPuzzleCorrect()) {
        isGameActive = false;
        clearInterval(timerInterval);
        
        try {
            await fetch('/api/complete-level', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    level: DIFFICULTY,
                    completion_time: timeSpent
                })
            });
            
            showMessage(`🎉 Congratulations! Completed in ${formatTime(timeSpent)}`, 'success');
            
            setTimeout(() => {
                window.location.href = '/levels';
            }, 3000);
        } catch (error) {
            showMessage('Failed to save completion', 'error');
        }
    } else {
        showMessage('Solution is incorrect. Keep trying!', 'error');
    }
});

function isPuzzleComplete() {
    for (let i = 0; i < 9; i++) {
        for (let j = 0; j < 9; j++) {
            if (currentPuzzle[i][j] === 0) {
                return false;
            }
        }
    }
    return true;
}

function isPuzzleCorrect() {
    for (let i = 0; i < 9; i++) {
        for (let j = 0; j < 9; j++) {
            if (currentPuzzle[i][j] !== currentSolution[i][j]) {
                return false;
            }
        }
    }
    return true;
}

function showMessage(text, type) {
    const messageDiv = document.getElementById('message');
    messageDiv.textContent = text;
    messageDiv.className = `message ${type}`;
}

function hideMessage() {
    const messageDiv = document.getElementById('message');
    messageDiv.className = 'message';
}

// Save progress when leaving page
window.addEventListener('beforeunload', () => {
    if (isGameActive) {
        saveProgress();
    }
});
