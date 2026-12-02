# Tic-Tac-Toe (Computer Sciences I)

Decoupled Python implementation of a 3x3 Tic-Tac-Toe game using a First-Child/Next-Sibling binary state tree, minimax search with backtracking and alpha-beta pruning, and a Pygame graphical interface. Circle (`O`) moves first by default.

## Project Structure

- `game.py`: `TicTacToeGame` board state ADT, move validation, win/draw checks, score tracking, and reversible `make_move` / `undo_move` operations.
- `opponent.py`: `BinaryTreeNode`, `GameStateBinaryTree` (preorder, inorder, and postorder traversals), and `BacktrackingAIOpponent` (`easy`, `medium`, `hard`).
- `ui.py`: `TicTacToeUI` Pygame rendering, turn/score status, and interactive controls.
- `main.py`: Application entry point and event loop.
- `tests.py`: Automated unit test suite using `unittest`.
- `requirements.txt`: Python package dependencies.
- `.gitignore`: Ignored virtual environments, bytecode caches, and build artifacts.

## Setup and Execution

Requires Python 3.9+ and `pygame` (standard library modules only beyond `pygame`).

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
