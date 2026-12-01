"""
Team Number: [TEAM_NUMBER]
Game Name: Tic-Tac-Toe
Student Names: [STUDENT_1_NAME], [STUDENT_2_NAME], [STUDENT_3_NAME]
Module: tests.py - Independent unit tests for game rules, Binary Tree, and Backtracking AI.
"""

import unittest
from game import TicTacToeGame, EMPTY, PLAYER_X, PLAYER_O
from opponent import BinaryTreeNode, GameStateBinaryTree, BacktrackingAIOpponent


class TestTicTacToeGameAndAI(unittest.TestCase):
    """Validates core game rules, binary tree linking, and backtracking AI optimality."""

    def test_initial_board_and_valid_moves(self) -> None:
        game = TicTacToeGame(starting_player=PLAYER_O)
        self.assertEqual(len(game.get_available_moves()), 9)
        self.assertTrue(game.make_move(0, 0, PLAYER_O))
        self.assertFalse(game.is_valid_move(0, 0))
        self.assertEqual(game.current_turn, PLAYER_X)

    def test_win_conditions(self) -> None:
        game = TicTacToeGame()
        # Horizontal win for X
        game.board = [
            [PLAYER_X, PLAYER_X, PLAYER_X],
            [PLAYER_O, PLAYER_O, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        winner = game.check_winner()
        self.assertEqual(winner, PLAYER_X)
        self.assertEqual(game.winning_line, ((0, 0), (0, 2)))

        # Diagonal win for O
        game.board = [
            [PLAYER_O, PLAYER_X, EMPTY],
            [PLAYER_X, PLAYER_O, EMPTY],
            [EMPTY, EMPTY, PLAYER_O],
        ]
        winner = game.check_winner()
        self.assertEqual(winner, PLAYER_O)
        self.assertEqual(game.winning_line, ((0, 0), (2, 2)))

    def test_binary_tree_construction_and_traversal(self) -> None:
        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard", max_depth=9)
        board = [
            [PLAYER_X, PLAYER_O, PLAYER_X],
            [PLAYER_O, PLAYER_X, EMPTY],
            [EMPTY, EMPTY, PLAYER_O],
        ]
        move = ai.choose_best_move(board)
        self.assertIsNotNone(move)
        self.assertIsNotNone(ai.state_tree.root)
        assert ai.state_tree.root is not None
        # Verify left-child / right-sibling links exist for the 3 remaining empty cells
        first_child = ai.state_tree.root.left
        self.assertIsNotNone(first_child)
        assert first_child is not None
        self.assertIsNotNone(first_child.right)
        assert first_child.right is not None
        self.assertIsNotNone(first_child.right.right)
        assert first_child.right.right is not None
        self.assertIsNone(first_child.right.right.right)
        self.assertGreater(ai.state_tree.count_nodes(ai.state_tree.root), 3)

    def test_ai_takes_immediate_winning_move(self) -> None:
        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard", max_depth=9)
        board = [
            [PLAYER_O, PLAYER_O, EMPTY],
            [PLAYER_X, PLAYER_X, EMPTY],
            [PLAYER_X, EMPTY, EMPTY],
        ]
        best_move = ai.choose_best_move(board)
        self.assertEqual(best_move, (0, 2))

    def test_ai_blocks_immediate_human_win(self) -> None:
        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard", max_depth=9)
        board = [
            [PLAYER_X, PLAYER_X, EMPTY],
            [PLAYER_O, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        best_move = ai.choose_best_move(board)
        self.assertEqual(best_move, (0, 2))

    def test_ai_vs_ai_always_draws(self) -> None:
        game = TicTacToeGame(
            starting_player=PLAYER_O,
            human_symbol=PLAYER_X,
            ai_symbol=PLAYER_O,
        )
        ai_x = BacktrackingAIOpponent(ai_symbol=PLAYER_X, difficulty="hard", max_depth=9)
        ai_o = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard", max_depth=9)

        while not game.game_over:
            active_ai = ai_x if game.current_turn == PLAYER_X else ai_o
            move = active_ai.choose_best_move(game.board)
            self.assertIsNotNone(move)
            assert move is not None
            self.assertTrue(game.make_move(move[0], move[1], game.current_turn))

        self.assertIsNone(game.winner)
        self.assertTrue(game.is_board_full())


if __name__ == "__main__":
    unittest.main()