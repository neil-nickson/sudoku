import random
import copy

class SudokuGenerator:
    def __init__(self):
        self.grid = [[0 for _ in range(9)] for _ in range(9)]
        self.solution = [[0 for _ in range(9)] for _ in range(9)]
    
    def generate_puzzle(self, difficulty):
        """Generate a valid sudoku puzzle with specified difficulty"""
        # Difficulty to cells removed mapping
        difficulty_map = {
            'easy': (30, 35),
            'medium': (36, 45),
            'hard': (46, 53),
            'expert': (54, 58),
            'extreme': (59, 64)
        }
        
        # Generate a complete valid sudoku
        self.grid = [[0 for _ in range(9)] for _ in range(9)]
        self._fill_diagonal_boxes()
        self._fill_remaining(0, 3)
        
        # Store the solution
        self.solution = copy.deepcopy(self.grid)
        
        # Remove cells based on difficulty
        cells_to_remove = random.randint(*difficulty_map.get(difficulty, (30, 35)))
        self._remove_cells(cells_to_remove)
        
        return self.grid, self.solution
    
    def _is_safe(self, row, col, num):
        """Check if it's safe to place num at grid[row][col]"""
        # Check row
        for x in range(9):
            if self.grid[row][x] == num:
                return False
        
        # Check column
        for x in range(9):
            if self.grid[x][col] == num:
                return False
        
        # Check 3x3 box
        start_row = row - row % 3
        start_col = col - col % 3
        for i in range(3):
            for j in range(3):
                if self.grid[i + start_row][j + start_col] == num:
                    return False
        
        return True
    
    def _fill_diagonal_boxes(self):
        """Fill the diagonal 3x3 boxes"""
        for box in range(0, 9, 3):
            self._fill_box(box, box)
    
    def _fill_box(self, row, col):
        """Fill a 3x3 box with random numbers"""
        nums = list(range(1, 10))
        random.shuffle(nums)
        
        for i in range(3):
            for j in range(3):
                self.grid[row + i][col + j] = nums[i * 3 + j]
    
    def _fill_remaining(self, i, j):
        """Fill remaining cells using backtracking"""
        if j >= 9 and i < 8:
            i += 1
            j = 0
        if i >= 9 and j >= 9:
            return True
        
        if i < 3:
            if j < 3:
                j = 3
        elif i < 6:
            if j == int(i / 3) * 3:
                j += 3
        else:
            if j == 6:
                i += 1
                j = 0
                if i >= 9:
                    return True
        
        for num in range(1, 10):
            if self._is_safe(i, j, num):
                self.grid[i][j] = num
                if self._fill_remaining(i, j + 1):
                    return True
                self.grid[i][j] = 0
        
        return False
    
    def _remove_cells(self, count):
        """Remove cells to create the puzzle"""
        while count > 0:
            cell_id = random.randint(0, 80)
            row = cell_id // 9
            col = cell_id % 9
            
            if self.grid[row][col] != 0:
                self.grid[row][col] = 0
                count -= 1
