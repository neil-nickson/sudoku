// Logout functionality
document.getElementById('logoutBtn').addEventListener('click', async () => {
    try {
        const response = await fetch('/api/logout', {
            method: 'POST'
        });
        
        if (response.ok) {
            window.location.href = '/login';
        }
    } catch (error) {
        console.error('Logout failed:', error);
    }
});

// Load statistics
async function loadStats() {
    try {
        const response = await fetch('/api/get-completed-levels');
        const data = await response.json();
        
        if (data.success) {
            const completedCount = data.completed_levels.length;
            document.getElementById('completed-count').textContent = completedCount;
            
            if (completedCount > 0) {
                const bestTime = Math.min(...data.completed_levels.map(l => l.time));
                document.getElementById('best-time').textContent = formatTime(bestTime);
            }
        }
    } catch (error) {
        console.error('Failed to load stats:', error);
    }
}

function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

// Load stats on page load
loadStats();
