"""
Team Number: 01
Game Name: Tic-Tac-Toe
Student Name: Natalie Mariño Figueroa
Module: tests.py
"""

import unittest
from game import TicTacToeGame, EMPTY, PLAYER_X, PLAYER_O
from opponent import BinaryTreeNode, GameStateBinaryTree, BacktrackingAIOpponent


class TestTicTacToeGameAndAI(unittest.TestCase):
    def test_initial_board_default_o_and_valid_moves(self) -> None:
        game = TicTacToeGame()
        self.assertEqual(game.current_turn, PLAYER_O)
        self.assertEqual(len(game.get_available_moves()), 9)
        self.assertTrue(game.make_move(0, 0, PLAYER_O))
        self.assertFalse(game.is_valid_move(0, 0))
        self.assertEqual(game.current_turn, PLAYER_X)

    def test_out_of_bounds_and_occupied_cells(self) -> None:
        game = TicTacToeGame()
        self.assertFalse(game.is_valid_move(-1, 0))
        self.assertFalse(game.is_valid_move(3, 3))
        self.assertFalse(game.make_move(-1, 0, PLAYER_O))
        self.assertFalse(game.make_move(3, 3, PLAYER_O))
        self.assertTrue(game.make_move(1, 1, PLAYER_O))
        self.assertFalse(game.make_move(1, 1, PLAYER_X))

    def test_win_conditions(self) -> None:
        game = TicTacToeGame()
        game.board = [
            [PLAYER_X, PLAYER_X, PLAYER_X],
            [PLAYER_O, PLAYER_O, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        self.assertEqual(game.check_winner(), PLAYER_X)
        self.assertEqual(game.winning_line, ((0, 0), (0, 2)))

        game.board = [
            [PLAYER_O, PLAYER_X, EMPTY],
            [PLAYER_X, PLAYER_O, EMPTY],
            [EMPTY, EMPTY, PLAYER_O],
        ]
        self.assertEqual(game.check_winner(), PLAYER_O)
        self.assertEqual(game.winning_line, ((0, 0), (2, 2)))

    def test_draw_detection_on_game_instance(self) -> None:
        game = TicTacToeGame()
        game.board = [
            [PLAYER_O, PLAYER_X, PLAYER_O],
            [PLAYER_O, PLAYER_X, PLAYER_X],
            [PLAYER_X, PLAYER_O, PLAYER_O],
        ]
        self.assertIsNone(game.check_winner())
        self.assertTrue(game.is_draw())

    def test_undo_move_and_score_rollback_and_state_restoration(self) -> None:
        game = TicTacToeGame()
        game.board = [
            [PLAYER_O, PLAYER_O, EMPTY],
            [PLAYER_X, PLAYER_X, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        game.current_turn = PLAYER_O
        initial_o_wins = game.scores[PLAYER_O]

        self.assertTrue(game.make_move(0, 2, PLAYER_O))
        self.assertTrue(game.game_over)
        self.assertEqual(game.winner, PLAYER_O)
        self.assertEqual(game.scores[PLAYER_O], initial_o_wins + 1)

        game.undo_move(0, 2)
        self.assertEqual(game.board[0][2], EMPTY)
        self.assertFalse(game.game_over)
        self.assertIsNone(game.winner)
        self.assertEqual(game.current_turn, PLAYER_O)
        self.assertEqual(game.scores[PLAYER_O], initial_o_wins)

        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard")
        snapshot = [row[:] for row in game.board]
        move = ai.choose_best_move(game)
        self.assertEqual(move, (0, 2))
        self.assertEqual(game.board, snapshot)

    def test_binary_tree_construction_and_traversals(self) -> None:
        tree = GameStateBinaryTree()
        root = BinaryTreeNode(move=None)
        first_child = BinaryTreeNode(move=(0, 0))
        grandchild = BinaryTreeNode(move=(0, 1))
        second_sibling = BinaryTreeNode(move=(0, 2))

        root.left = first_child
        first_child.left = grandchild
        first_child.right = second_sibling
        tree.root = root

        self.assertEqual(
            [n.move for n in tree.traverse_preorder()],
            [None, (0, 0), (0, 1), (0, 2)],
        )
        self.assertEqual(
            [n.move for n in tree.traverse_inorder()],
            [(0, 1), (0, 0), (0, 2), None],
        )
        self.assertEqual(
            [n.move for n in tree.traverse_postorder()],
            [(0, 1), (0, 2), (0, 0), None],
        )

        game = TicTacToeGame()
        game.board = [
            [PLAYER_X, PLAYER_O, PLAYER_X],
            [PLAYER_O, PLAYER_X, EMPTY],
            [EMPTY, EMPTY, PLAYER_O],
        ]
        game.current_turn = PLAYER_O
        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard")
        move = ai.choose_best_move(game)
        self.assertIsNotNone(move)
        self.assertIsNotNone(ai.state_tree.root)

    def test_ai_takes_immediate_winning_move(self) -> None:
        game = TicTacToeGame()
        game.board = [
            [PLAYER_O, PLAYER_O, EMPTY],
            [PLAYER_X, PLAYER_X, EMPTY],
            [PLAYER_X, EMPTY, EMPTY],
        ]
        game.current_turn = PLAYER_O
        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard")
        self.assertEqual(ai.choose_best_move(game), (0, 2))

    def test_ai_blocks_immediate_human_win(self) -> None:
        game = TicTacToeGame()
        game.board = [
            [PLAYER_X, PLAYER_X, EMPTY],
            [PLAYER_O, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        game.current_turn = PLAYER_O
        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard")
        self.assertEqual(ai.choose_best_move(game), (0, 2))

    def test_ai_vs_ai_always_draws(self) -> None:
        game = TicTacToeGame()
        ai_o = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard")
        ai_x = BacktrackingAIOpponent(ai_symbol=PLAYER_X, difficulty="hard")

        while not game.game_over:
            active_ai = ai_o if game.current_turn == PLAYER_O else ai_x
            move = active_ai.choose_best_move(game)
            self.assertIsNotNone(move)
            assert move is not None
            self.assertTrue(game.make_move(move[0], move[1], game.current_turn))

        self.assertIsNone(game.winner)
        self.assertTrue(game.is_draw())


if __name__ == "__main__":
    unittest.main()