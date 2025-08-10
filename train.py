import numpy as np
from game_logic import BattleshipGame
from ai_agent import AIAgent
import os

def train_agent(episodes=20000):
    """
    Trains the AI agent over a number of game simulations.
    The agent plays against a board with randomly placed ships
    and learns from hits and misses.
    """
    # Initialize the agent
    # We use a slightly higher exploration rate for training from scratch
    agent = AIAgent(exploration_rate=1.0, exploration_decay=0.99995)
    
    print("Starting AI training...")
    print(f"Total episodes: {episodes}")

    # Main training loop
    for episode in range(episodes):
        # A new game board is set up for each episode
        game = BattleshipGame()
        # The state is a representation of the board shots. 
        # For simplicity, we use a flattened version of the shots grid.
        # 0 = not shot, 2 = hit, 3 = miss.
        state_grid = np.zeros((game.board_size, game.board_size))
        
        # A simple state representation (0 for start)
        # A more complex state could be the hash of the board state.
        state_index = 0

        done = False
        
        while not done:
            # AI chooses an action (where to fire) based on the current state of its shots
            action = agent.choose_action(state_grid)
            row, col = action // game.board_size, action % game.board_size
            
            # Fire on the game board and get the result
            result = game.ai_board.receive_shot(row, col) # AI fires on its own board for this simulation
            
            # Assign rewards based on the outcome
            if result == 'Hit':
                reward = 1.0
            elif result == 'Sunk':
                reward = 5.0
            elif result == 'Miss':
                reward = -0.1 # Small penalty for missing
            else: # Already fired here
                reward = -1.0 # Larger penalty for wasting a turn

            # Update the state grid
            if result in ['Hit', 'Sunk']:
                state_grid[row, col] = 2
            elif result == 'Miss':
                 state_grid[row, col] = 3
            
            # The next state is simply the action taken
            next_state_index = action
            
            # Update the Q-table with the result of the action
            agent.update_q_table(action, reward, next_state_index)
            state_index = next_state_index
            
            # Check if all ships are sunk to end the episode
            if all(s['ship'].is_sunk() for s in game.ai_board.ships):
                done = True

        # Decay the exploration rate after each episode
        agent.decay_exploration()
        
        # Print progress periodically
        if (episode + 1) % 1000 == 0:
            print(f"Episode {episode + 1}/{episodes} completed. Epsilon: {agent.epsilon:.4f}")

    # Save the trained Q-table
    agent.save_q_table()
    print("\nTraining complete!")
    print(f"Q-table saved to '{os.path.abspath('trained_q_table.npy')}'")

if __name__ == "__main__":
    train_agent()
