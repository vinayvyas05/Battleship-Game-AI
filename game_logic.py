import numpy as np

class Ship:
    """
    Represents a ship in the Battleship game.
    """
    def __init__(self, name, size):
        self.name = name
        self.size = size
        self.hits = 0
        self.placed = False

    def is_sunk(self):
        """Returns True if the ship is sunk."""
        return self.hits >= self.size

class Board:
    """
    Represents the game board for a player.
    """
    def __init__(self, size=10):
        self.size = size
        self.grid = np.zeros((size, size), dtype=int)
        self.ships = []
        # Add a grid for tracking shots
        self.shots = np.zeros((size, size), dtype=int)


    def place_ship(self, ship, row, col, orientation):
        """
        Places a ship on the board.
        Returns True if placement is successful, False otherwise.
        """
        if orientation == 'H':
            if col + ship.size > self.size:
                return False
            if np.sum(self.grid[row, col:col+ship.size]) != 0:
                return False
            self.grid[row, col:col+ship.size] = 1
        else: # Vertical
            if row + ship.size > self.size:
                return False
            if np.sum(self.grid[row:row+ship.size, col]) != 0:
                return False
            self.grid[row:row+ship.size, col] = 1
        
        self.ships.append({'ship': ship, 'row': row, 'col': col, 'orientation': orientation})
        ship.placed = True
        return True

    def receive_shot(self, row, col):
        """
        Processes a shot at a given coordinate.
        Returns 'Hit', 'Miss', or 'Sunk'.
        """
        # Check if already shot here
        if self.shots[row, col] != 0:
            return 'Already fired here'

        if self.grid[row, col] == 1:
            self.shots[row, col] = 2 # Mark as hit
            for ship_info in self.ships:
                ship = ship_info['ship']
                r, c, orientation = ship_info['row'], ship_info['col'], ship_info['orientation']
                if orientation == 'H' and r == row and c <= col < c + ship.size:
                    ship.hits += 1
                    if ship.is_sunk():
                        return 'Sunk'
                    return 'Hit'
                elif orientation == 'V' and c == col and r <= row < r + ship.size:
                    ship.hits += 1
                    if ship.is_sunk():
                        return 'Sunk'
                    return 'Hit'
        else:
            self.shots[row, col] = 3 # Mark as miss
            return 'Miss'

class BattleshipGame:
    """
    Manages the overall game state and logic.
    """
    def __init__(self, board_size=10):
        self.board_size = board_size
        self.player_board = Board(board_size)
        self.ai_board = Board(board_size)
        self.ships_to_place = [Ship("Carrier", 5), Ship("Battleship", 4), 
                               Ship("Cruiser", 3), Ship("Submarine", 3), Ship("Destroyer", 2)]
        
        self._place_ai_ships()

    def _place_ai_ships(self):
        """Randomly places AI ships on its board."""
        ai_ships = [Ship("Carrier", 5), Ship("Battleship", 4), 
                    Ship("Cruiser", 3), Ship("Submarine", 3), Ship("Destroyer", 2)]
        for ship in ai_ships:
            placed = False
            while not placed:
                orientation = np.random.choice(['H', 'V'])
                row = np.random.randint(self.board_size)
                col = np.random.randint(self.board_size)
                placed = self.ai_board.place_ship(ship, row, col, orientation)

    def player_fire(self, row, col):
        """Processes a player's shot and returns the result."""
        return self.ai_board.receive_shot(row, col)

    def ai_fire(self, row, col):
        """Processes an AI's shot and returns the result."""
        return self.player_board.receive_shot(row, col)

    def check_game_over(self):
        """Checks if all ships of a player are sunk. Returns the winner ('Player', 'AI') or None."""
        if all(s['ship'].is_sunk() for s in self.ai_board.ships):
            return 'Player'
        if all(s['ship'].is_sunk() for s in self.player_board.ships):
            return 'AI'
        return None