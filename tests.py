"""
Team Number: 01
Game Name: Tic-Tac-Toe
Student Name: Andres Felipe Calderon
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
        self.assertFalse(game.make_move(0, 0, PLAYER_X))
        self.assertEqual(game.current_turn, PLAYER_X)

    def test_out_of_bounds_and_occupied_cells(self) -> None:
        game = TicTacToeGame(starting_player=PLAYER_O)
        self.assertFalse(game.is_valid_move(-1, 0))
        self.assertFalse(game.is_valid_move(0, -1))
        self.assertFalse(game.is_valid_move(3, 3))
        self.assertFalse(game.make_move(-1, 0, PLAYER_O))
        self.assertFalse(game.make_move(3, 3, PLAYER_O))

        self.assertTrue(game.make_move(1, 1, PLAYER_O))
        self.assertFalse(game.is_valid_move(1, 1))
        self.assertFalse(game.make_move(1, 1, PLAYER_X))
        self.assertEqual(game.board[1][1], PLAYER_O)
        self.assertEqual(game.current_turn, PLAYER_X)

    def test_win_conditions(self) -> None:
        game = TicTacToeGame(starting_player=PLAYER_O)
        game.board = [
            [PLAYER_X, PLAYER_X, PLAYER_X],
            [PLAYER_O, PLAYER_O, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        winner = game.check_winner()
        self.assertEqual(winner, PLAYER_X)
        self.assertEqual(game.winning_line, ((0, 0), (0, 2)))

        game.board = [
            [PLAYER_O, PLAYER_X, EMPTY],
            [PLAYER_X, PLAYER_O, EMPTY],
            [EMPTY, EMPTY, PLAYER_O],
        ]
        winner = game.check_winner()
        self.assertEqual(winner, PLAYER_O)
        self.assertEqual(game.winning_line, ((0, 0), (2, 2)))

    def test_draw_detection_on_game_instance(self) -> None:
        game = TicTacToeGame(starting_player=PLAYER_O)
        moves = [
            (0, 0, PLAYER_O),
            (0, 1, PLAYER_X),
            (0, 2, PLAYER_O),
            (1, 1, PLAYER_X),
            (1, 0, PLAYER_O),
            (1, 2, PLAYER_X),
            (2, 1, PLAYER_O),
            (2, 0, PLAYER_X),
            (2, 2, PLAYER_O),
        ]
        for r, c, p in moves:
            self.assertTrue(game.make_move(r, c, p))

        self.assertTrue(game.is_board_full())
        self.assertTrue(game.is_draw())
        self.assertTrue(game.game_over)
        self.assertIsNone(game.winner)
        self.assertEqual(game.scores["Draws"], 1)

    def test_undo_move_and_score_rollback_and_state_restoration(self) -> None:
        game = TicTacToeGame(starting_player=PLAYER_O)
        self.assertTrue(game.make_move(0, 0, PLAYER_O))
        self.assertTrue(game.make_move(1, 0, PLAYER_X))
        self.assertTrue(game.make_move(0, 1, PLAYER_O))
        self.assertTrue(game.make_move(1, 1, PLAYER_X))
        self.assertTrue(game.make_move(0, 2, PLAYER_O))
        self.assertTrue(game.game_over)
        self.assertEqual(game.winner, PLAYER_O)
        self.assertEqual(game.scores[PLAYER_O], 1)

        game.undo_move(0, 2)
        self.assertFalse(game.game_over)
        self.assertIsNone(game.winner)
        self.assertEqual(game.board[0][2], EMPTY)
        self.assertEqual(game.current_turn, PLAYER_O)
        self.assertEqual(game.scores[PLAYER_O], 0)

        snapshot_board = [row[:] for row in game.board]
        snapshot_turn = game.current_turn
        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard", max_depth=9)
        move = ai.choose_best_move(game)
        self.assertEqual(move, (0, 2))
        self.assertEqual(game.board, snapshot_board)
        self.assertEqual(game.current_turn, snapshot_turn)
        self.assertFalse(game.game_over)

    def test_binary_tree_construction_and_traversals(self) -> None:
        n_root = BinaryTreeNode(move=None, depth=0, player=PLAYER_O)
        n_m1 = BinaryTreeNode(move=(0, 0), depth=1, player=PLAYER_O)
        n_m2 = BinaryTreeNode(move=(0, 1), depth=2, player=PLAYER_X)
        n_m3 = BinaryTreeNode(move=(0, 2), depth=1, player=PLAYER_O)

        tree = GameStateBinaryTree(root=n_root)
        tree.insert_child(n_root, n_m1)
        tree.insert_child(n_m1, n_m2)
        tree.insert_child(n_root, n_m3)

        self.assertEqual(
            [n.move for n in tree.traverse_preorder()],
            [None, (0, 0), (0, 1), (0, 2)],
        )
        self.assertEqual(
            [n.move for n in tree.traverse_inorder()],
            [(0, 1), (0, 0), None, (0, 2)],
        )
        self.assertEqual(
            [n.move for n in tree.traverse_postorder()],
            [(0, 1), (0, 0), (0, 2), None],
        )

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
            move = active_ai.choose_best_move(game)
            self.assertIsNotNone(move)
            assert move is not None
            self.assertTrue(game.make_move(move[0], move[1], game.current_turn))

        self.assertIsNone(game.winner)
        self.assertTrue(game.is_board_full())
        self.assertTrue(game.is_draw())


if __name__ == "__main__":
    unittest.main()