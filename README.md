# Tic-Tac-Toe — Computer Sciences I (Team 01)

**Author:** Natalie Mariño Figueroa (`nmarinof@udistrital.edu.co`)  
**Program:** Computer Engineering, Universidad Distrital Francisco José de Caldas

## Abstract and Methodology

Decoupled Python implementation of a $3 \times 3$ Tic-Tac-Toe game where Circle (`O`) moves first by default. The opponent engine builds a First-Child/Next-Sibling binary game tree (`BinaryTreeNode`, `GameStateBinaryTree`) supporting preorder, inorder, and postorder traversals, and selects moves via minimax search with chronological backtracking, in-place $\Theta(1)$ state rollback, and alpha-beta pruning.

## Repository Structure

- `main.py`: Entry point, Pygame event loop, and AI turn scheduler.
- `game.py`: `TicTacToeGame` board state ADT, move validation, win/draw detection, score tracking, and reversible `make_move` / `undo_move` operations.
- `opponent.py`: First-Child/Next-Sibling binary tree ADT and `BacktrackingAIOpponent` (`easy`, `medium`, `hard`).
- `ui.py`: Cross-platform Pygame graphical interface (`TicTacToeUI`).
- `tests.py`: Automated `unittest` suite covering board rules, bounds, draws, score rollback, tree traversals, and AI tactics.
- `docs/`: IEEE conference paper source (`main.tex`) and compiled PDF.
- `requirements.txt`, `.gitignore`, `LICENSE`: Environment and repository configuration files.

## Installation and Execution

Requires Python 3.9+ and `pygame`.

1. Create and activate the virtual environment (Windows CMD):
   ```cmd
   python -m venv venv
   venv\Scripts\activate.bat