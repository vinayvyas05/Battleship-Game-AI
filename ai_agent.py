import numpy as np
import os

class AIAgent:
    """
    A Q-learning agent for playing Battleship.
    """
    def __init__(self, board_size=10, learning_rate=0.1, discount_factor=0.9, exploration_rate=1.0, exploration_decay=0.999):
        self.board_size = board_size
        # Initialize an empty Q-table
        self.q_table = np.zeros((board_size * board_size, board_size * board_size))
        self.lr = learning_rate
        self.gamma = discount_factor
        self.epsilon = exploration_rate
        self.epsilon_decay = exploration_decay
        self.action_space = list(range(board_size * board_size))
        # A simple state representation, we use the index of the last action.
        self.state = 0

    def choose_action(self, board_state):
        """
        Chooses an action based on epsilon-greedy policy.
        Filters out actions that have already been tried on the board.
        """
        # Get a mask of valid actions (where board_state is 0, meaning not shot yet)
        flat_board = board_state.flatten()
        valid_actions = [i for i, shot_status in enumerate(flat_board) if shot_status == 0]

        # If there are no valid actions left (unlikely but possible), choose randomly
        if not valid_actions:
            return np.random.choice(self.action_space)

        # Epsilon-greedy strategy
        if np.random.rand() < self.epsilon:
            # Exploration: choose a random valid action
            return np.random.choice(valid_actions)
        else:
            # Exploitation: choose the best known action from the valid ones
            q_values_for_state = self.q_table[self.state]
            # Create a dictionary of Q-values only for the valid actions
            valid_q_values = {action: q_values_for_state[action] for action in valid_actions}
            # Return the action with the highest Q-value among the valid ones
            return max(valid_q_values, key=valid_q_values.get)


    def update_q_table(self, action, reward, next_state):
        """
        Updates the Q-table using the Q-learning formula.
        Q(s,a) = Q(s,a) + lr * [reward + gamma * max(Q(s',a')) - Q(s,a)]
        """
        old_value = self.q_table[self.state, action]
        # Find the best Q-value for the next state
        next_max = np.max(self.q_table[next_state])
        
        # Calculate the new Q-value
        new_value = (1 - self.lr) * old_value + self.lr * (reward + self.gamma * next_max)
        self.q_table[self.state, action] = new_value
        
        # Update the state
        self.state = next_state

    def decay_exploration(self):
        """Reduces the exploration rate to favor exploitation over time."""
        self.epsilon = max(0.01, self.epsilon * self.epsilon_decay) # Ensure epsilon doesn't go to zero

    def save_q_table(self, filename="trained_q_table.npy"):
        """Saves the Q-table to a file."""
        np.save(filename, self.q_table)

    def load_q_table(self, filename="trained_q_table.npy"):
        """
        Loads the Q-table from a file.
        If the file doesn't exist or is empty, it proceeds with a fresh Q-table.
        """
        # **MODIFIED CODE HERE**
        # Check if the file exists and is not empty
        if os.path.exists(filename) and os.path.getsize(filename) > 0:
            try:
                self.q_table = np.load(filename)
                self.epsilon = 0.1 # Lower exploration for a trained model
                print("Successfully loaded trained Q-table.")
            except EOFError:
                print(f"Warning: '{filename}' is corrupted or empty. Using a new Q-table.")
            except Exception as e:
                print(f"An error occurred loading Q-table: {e}. Using a new Q-table.")
        else:
            print("No trained Q-table found. Starting with a new one.")

