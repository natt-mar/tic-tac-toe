# Tic-Tac-Toe AI — First-Child/Next-Sibling Binary Tree & Backtracking

A **Computer Sciences I** course project at *Universidad Distrital Francisco José de Caldas* implementing a decoupled $3 \times 3$ **Tic-Tac-Toe** game in Python with a **Pygame** user interface, a **First-Child / Next-Sibling** binary game tree (`left` and `right` pointers), and **Minimax** search with **backtracking** and **alpha-beta pruning**.

## Repository Structure

.
├── main.py          # Entry point, main event loop, and non-blocking AI turn scheduling
├── game.py          # Board state ADT, game rules, win/draw checks, and move rollback
├── opponent.py      # First-Child/Next-Sibling binary tree, Minimax, alpha-beta pruning, and backtracking
├── ui.py            # Portable Pygame graphical interface and input handling
├── tests.py         # Automated headless unit test suite (unittest)
├── requirements.txt # External dependency specification (pygame)
├── .gitignore       # Excludes virtual environments, caches, and build artifacts
└── README.md        # Project overview and usage instructions

## Requirements

- **Python 3.9+**
- **Pygame** (the only external dependency beyond the Python standard library)

## Installation

1. Clone the repository and enter the project directory:
   ```bash
   git clone <REPOSITORY-URL>
   cd <REPOSITORY-DIRECTORY>