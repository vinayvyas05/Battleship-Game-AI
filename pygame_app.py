import pygame
import numpy as np
import sys
import time
from game_logic import BattleshipGame, Ship
from ai_agent import AIAgent

# --- Constants ---
# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 105, 148)  # Sea blue
GRAY = (128, 128, 128) # Ship color
RED = (255, 80, 80)   # A brighter red for hits
GREEN = (0, 128, 0)

# Screen and Grid
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 500
CELL_SIZE = 30
MARGIN = 5
PLAYER_GRID_X = 50
PLAYER_GRID_Y = 100
AI_GRID_X = 500
AI_GRID_Y = 100

# Game States
PLACING_SHIPS = "PLACING_SHIPS"
PLAYER_TURN = "PLAYER_TURN"
AI_PROMPT = "AI_PROMPT" # --- NEW: State for showing AI turn message ---
AI_TURN = "AI_TURN"
GAME_OVER = "GAME_OVER"

# --- Game Class ---
class PygameBattleship:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Battleship 🚢")
        self.font_small = pygame.font.Font(None, 24)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_large = pygame.font.Font(None, 72)
        try:
            self.font_emoji = pygame.font.SysFont("Segoe UI Emoji", 25)
        except pygame.error:
            print("Emoji font not found, falling back to default font.")
            self.font_emoji = pygame.font.Font(None, 30)

        self.clock = pygame.time.Clock()
        self.reset_game()

    def reset_game(self):
        """Initializes or resets all game variables."""
        self.game = BattleshipGame()
        self.ai_agent = AIAgent()
        self.ai_agent.load_q_table()
        self.game_state = PLACING_SHIPS
        self.current_ship_idx = 0
        self.current_orientation = 'H'
        self.message = "Place your Carrier. Press 'R' to rotate."
        self.winner = None
        # --- NEW: Track coordinates of sunk ships ---
        self.player_sunk_locations = set()
        self.ai_sunk_locations = set()


    def run(self):
        """Main game loop."""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                self.handle_input(event)

            self.update()
            self.draw()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

    def handle_input(self, event):
        """Handles all user input based on game state."""
        mouse_pos = pygame.mouse.get_pos()

        if self.game_state == PLACING_SHIPS:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.current_orientation = 'V' if self.current_orientation == 'H' else 'H'
                ship = self.game.ships_to_place[self.current_ship_idx]
                self.message = f"Place your {ship.name}. Press 'R' to rotate."
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                grid_x = (mouse_pos[0] - PLAYER_GRID_X) // (CELL_SIZE + MARGIN)
                grid_y = (mouse_pos[1] - PLAYER_GRID_Y) // (CELL_SIZE + MARGIN)

                if 0 <= grid_x < 10 and 0 <= grid_y < 10:
                    ship_to_place = self.game.ships_to_place[self.current_ship_idx]
                    if self.game.player_board.place_ship(ship_to_place, grid_y, grid_x, self.current_orientation):
                        self.current_ship_idx += 1
                        if self.current_ship_idx >= len(self.game.ships_to_place):
                            self.game_state = PLAYER_TURN
                            self.message = "Your turn to fire!"
                        else:
                            next_ship = self.game.ships_to_place[self.current_ship_idx]
                            self.message = f"Place your {next_ship.name}. Press 'R' to rotate."
                    else:
                        self.message = "Invalid placement. Try again."

        elif self.game_state == PLAYER_TURN:
            if event.type == pygame.MOUSEBUTTONDOWN:
                grid_x = (mouse_pos[0] - AI_GRID_X) // (CELL_SIZE + MARGIN)
                grid_y = (mouse_pos[1] - AI_GRID_Y) // (CELL_SIZE + MARGIN)

                if 0 <= grid_x < 10 and 0 <= grid_y < 10:
                    result = self.game.player_fire(grid_y, grid_x)
                    if 'Already' in result:
                         self.message = "You already fired there. Try again."
                    else:
                        if result == 'Sunk':
                            self.message = "You sunk a ship! Another turn."
                            self.update_sunk_locations(self.game.ai_board, self.ai_sunk_locations)
                        elif result == 'Hit':
                            self.message = "It's a Hit! You get another turn."
                        else: # Miss
                            self.message = "You missed!"
                            self.game_state = AI_PROMPT # --- MODIFIED: Switch to prompt state ---
                        
                        winner = self.game.check_game_over()
                        if winner:
                            self.game_state = GAME_OVER
                            self.winner = winner
                            self.message = f"You win! Click 'Play Again'."


        elif self.game_state == GAME_OVER:
             if event.type == pygame.MOUSEBUTTONDOWN:
                 if self.play_again_rect.collidepoint(mouse_pos):
                     self.reset_game()


    def update(self):
        """Handles game logic updates, like the AI's turn."""
        # --- NEW: Handle the AI prompt state ---
        if self.game_state == AI_PROMPT:
            self.message = "AI's Turn..."
            self.draw()
            pygame.time.wait(1500) # Show message for 1.5 seconds
            self.game_state = AI_TURN

        elif self.game_state == AI_TURN:
            while self.game_state == AI_TURN:
                ai_board_state = self.game.player_board.shots
                action = self.ai_agent.choose_action(ai_board_state)
                row, col = action // 10, action % 10
                
                result = self.game.ai_fire(row, col)
                
                winner = self.game.check_game_over()
                if winner:
                    self.game_state = GAME_OVER
                    self.winner = winner
                    self.message = f"AI wins! Click 'Play Again'."
                    break

                if result == 'Sunk':
                    self.message = f"AI sunk your ship at ({row}, {col})! It shoots again."
                    self.update_sunk_locations(self.game.player_board, self.player_sunk_locations)
                elif result == 'Hit':
                    self.message = f"AI hit your ship at ({row}, {col})! It shoots again."
                else: # Miss
                    self.message = f"AI missed. Your turn!"
                    self.game_state = PLAYER_TURN
                
                self.draw()
                pygame.time.wait(1500)

    def update_sunk_locations(self, board, sunk_locations_set):
        """Finds the newly sunk ship and adds its coordinates to the set."""
        for ship_info in board.ships:
            ship = ship_info['ship']
            if ship.is_sunk():
                r, c, orientation = ship_info['row'], ship_info['col'], ship_info['orientation']
                for i in range(ship.size):
                    if orientation == 'H':
                        if (r, c + i) not in sunk_locations_set:
                            sunk_locations_set.add((r, c + i))
                    else: # Vertical
                        if (r + i, c) not in sunk_locations_set:
                            sunk_locations_set.add((r + i, c))

    def draw(self):
        """Draws everything to the screen."""
        self.screen.fill(BLACK)
        
        player_title = self.font_medium.render("Your Fleet", True, WHITE)
        ai_title = self.font_medium.render("Enemy Waters", True, WHITE)
        self.screen.blit(player_title, (PLAYER_GRID_X, PLAYER_GRID_Y - 40))
        self.screen.blit(ai_title, (AI_GRID_X, AI_GRID_Y - 40))

        self.draw_grid(self.game.player_board, PLAYER_GRID_X, PLAYER_GRID_Y, True, self.player_sunk_locations)
        self.draw_grid(self.game.ai_board, AI_GRID_X, AI_GRID_Y, False, self.ai_sunk_locations)

        message_surf = self.font_medium.render(self.message, True, WHITE)
        message_rect = message_surf.get_rect(center=(WINDOW_WIDTH / 2, 50))
        self.screen.blit(message_surf, message_rect)
        
        if self.game_state == PLACING_SHIPS:
            self.draw_ship_preview()

        if self.game_state == GAME_OVER:
            self.draw_game_over()

        pygame.display.flip()

    def draw_grid(self, board, start_x, start_y, show_ships, sunk_locations):
        """Helper function to draw a single grid with emoji markers."""
        for y in range(10):
            for x in range(10):
                rect = pygame.Rect(start_x + x * (CELL_SIZE + MARGIN),
                                  start_y + y * (CELL_SIZE + MARGIN),
                                  CELL_SIZE, CELL_SIZE)
                
                color = BLUE
                emoji_char = None
                
                if show_ships: # Player's grid
                    if board.grid[y, x] == 1 and board.shots[y, x] == 0:
                        color = GRAY
                        emoji_char = '🚢'
                
                if board.shots[y, x] == 2: # Hit
                    color = RED
                    # --- MODIFIED: Check if part of a sunk ship ---
                    if (y, x) in sunk_locations:
                        emoji_char = '🔥' # Sunk emoji
                    else:
                        emoji_char = '💥' # Hit emoji
                elif board.shots[y, x] == 3: # Miss
                    color = BLUE
                    emoji_char = '💧'
                
                pygame.draw.rect(self.screen, color, rect)

                if emoji_char:
                    emoji_surf = self.font_emoji.render(emoji_char, True, WHITE)
                    emoji_rect = emoji_surf.get_rect(center=rect.center)
                    self.screen.blit(emoji_surf, emoji_rect)


    def draw_ship_preview(self):
        """Draws the ship being placed following the mouse."""
        mouse_pos = pygame.mouse.get_pos()
        grid_x = (mouse_pos[0] - PLAYER_GRID_X) // (CELL_SIZE + MARGIN)
        grid_y = (mouse_pos[1] - PLAYER_GRID_Y) // (CELL_SIZE + MARGIN)

        if 0 <= grid_x < 10 and 0 <= grid_y < 10:
            ship = self.game.ships_to_place[self.current_ship_idx]
            ship_len = ship.size
            
            preview_surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            preview_surf.fill((0, 255, 0, 128))

            if self.current_orientation == 'H':
                if grid_x + ship_len <= 10:
                    for i in range(ship_len):
                        self.screen.blit(preview_surf, (PLAYER_GRID_X + (grid_x + i) * (CELL_SIZE + MARGIN), PLAYER_GRID_Y + grid_y * (CELL_SIZE + MARGIN)))
            else: # Vertical
                 if grid_y + ship_len <= 10:
                    for i in range(ship_len):
                        self.screen.blit(preview_surf, (PLAYER_GRID_X + grid_x * (CELL_SIZE + MARGIN), PLAYER_GRID_Y + (grid_y + i) * (CELL_SIZE + MARGIN)))

    def draw_game_over(self):
        """Draws the game over message and 'Play Again' button."""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        winner_text = "You Win!" if self.winner == "Player" else "AI Wins!"
        text_surf = self.font_large.render(winner_text, True, GREEN if self.winner == "Player" else RED)
        text_rect = text_surf.get_rect(center=(WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 - 50))
        self.screen.blit(text_surf, text_rect)

        self.play_again_rect = pygame.Rect(WINDOW_WIDTH / 2 - 100, WINDOW_HEIGHT / 2 + 50, 200, 50)
        pygame.draw.rect(self.screen, GREEN, self.play_again_rect)
        play_again_surf = self.font_medium.render("Play Again", True, BLACK)
        play_again_rect = play_again_surf.get_rect(center=self.play_again_rect.center)
        self.screen.blit(play_again_surf, play_again_rect)

if __name__ == "__main__":
    game_instance = PygameBattleship()
    game_instance.run()

