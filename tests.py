"""
Team Number: Team 01
Game Name: Tic-Tac-Toe
Student Names: Natalie Mariño Figueroa
Module: tests.py
"""

import unittest
from game import TicTacToeGame, EMPTY, PLAYER_X, PLAYER_O
from opponent import BinaryTreeNode, GameStateBinaryTree, BacktrackingAIOpponent


class TestTicTacToeGameAndAI(unittest.TestCase):

    def test_initial_board_and_default_o_turn(self) -> None:
        game = TicTacToeGame()
        self.assertEqual(game.current_turn, PLAYER_O)
        self.assertEqual(game.human_symbol, PLAYER_X)
        self.assertEqual(game.ai_symbol, PLAYER_O)
        self.assertEqual(len(game.get_available_moves(game.board)), 9)
        self.assertEqual(game.scores["Draws"], 0)
        self.assertEqual(game.scores["draw"], 0)
        self.assertEqual(game.scores["tie"], 0)
        self.assertEqual(game.scores["empate"], 0)
        self.assertTrue(game.make_move(0, 0, PLAYER_O))
        self.assertFalse(game.is_valid_move(0, 0))
        self.assertEqual(game.current_turn, PLAYER_X)

    def test_out_of_bounds_and_occupied_moves_rejected(self) -> None:
        game = TicTacToeGame()
        self.assertFalse(game.is_valid_move(-1, 0))
        self.assertFalse(game.is_valid_move(0, -1))
        self.assertFalse(game.is_valid_move(3, 3))
        self.assertFalse(game.is_valid_move(True, 0))
        self.assertFalse(game.make_move(-1, 0, PLAYER_O))
        self.assertFalse(game.make_move(3, 3, PLAYER_O))

        self.assertTrue(game.make_move(1, 1, PLAYER_O))
        self.assertFalse(game.is_valid_move(1, 1))
        self.assertFalse(game.make_move(1, 1, PLAYER_X))

        game.board = [
            [PLAYER_O, PLAYER_O, EMPTY],
            [PLAYER_X, PLAYER_X, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        game.current_turn = PLAYER_O
        self.assertTrue(game.make_move(0, 2, PLAYER_O))
        self.assertTrue(game.game_over)
        self.assertFalse(game.is_valid_move(2, 2))
        self.assertFalse(game.make_move(2, 2, PLAYER_X))

    def test_win_conditions(self) -> None:
        game = TicTacToeGame()
        game.board = [
            [PLAYER_X, PLAYER_X, PLAYER_X],
            [PLAYER_O, PLAYER_O, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        winner, line = game.check_winner(game.board)
        self.assertEqual(winner, PLAYER_X)
        self.assertEqual(line, ((0, 0), (0, 2)))

        game.board = [
            [PLAYER_O, PLAYER_X, EMPTY],
            [PLAYER_O, PLAYER_X, EMPTY],
            [PLAYER_O, EMPTY, PLAYER_X],
        ]
        winner, line = game.check_winner(game.board)
        self.assertEqual(winner, PLAYER_O)
        self.assertEqual(line, ((0, 0), (2, 0)))

        game.board = [
            [PLAYER_O, PLAYER_X, EMPTY],
            [PLAYER_X, PLAYER_O, EMPTY],
            [EMPTY, EMPTY, PLAYER_O],
        ]
        winner, line = game.check_winner(game.board)
        self.assertEqual(winner, PLAYER_O)
        self.assertEqual(line, ((0, 0), (2, 2)))

    def test_full_board_draw_detection(self) -> None:
        game = TicTacToeGame()
        game.board = [
            [PLAYER_O, PLAYER_X, PLAYER_O],
            [PLAYER_O, PLAYER_X, PLAYER_X],
            [PLAYER_X, PLAYER_O, PLAYER_X],
        ]
        self.assertTrue(game.is_board_full())
        self.assertTrue(game.is_draw())
        self.assertTrue(game.is_game_over())
        self.assertIsNone(game.check_winner())

    def test_undo_move_rolls_back_terminal_score(self) -> None:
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
        self.assertIsNone(game.winning_line)
        self.assertEqual(game.board[0][2], EMPTY)
        self.assertEqual(game.scores[PLAYER_O], 0)
        self.assertEqual(game.current_turn, PLAYER_O)

        game.undo_move(1, 1)
        game.undo_move(0, 1)
        game.undo_move(1, 0)
        game.undo_move(0, 0)
        self.assertEqual(len(game.get_available_moves()), 9)
        self.assertEqual(game.current_turn, PLAYER_O)
        self.assertEqual(game.scores[PLAYER_O], 0)
        self.assertEqual(game.scores[PLAYER_X], 0)

    def test_undo_move_empty_and_invalid_cell_guard(self) -> None:
        game = TicTacToeGame(starting_player=PLAYER_O)
        game.board = [
            [PLAYER_O, PLAYER_O, EMPTY],
            [PLAYER_X, PLAYER_X, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        game.current_turn = PLAYER_O
        self.assertTrue(game.make_move(0, 2, PLAYER_O))
        self.assertTrue(game.game_over)
        self.assertEqual(game.scores[PLAYER_O], 1)

        game.undo_move(2, 2)
        game.undo_move(-1, 0)
        game.undo_move(3, 3)

        self.assertTrue(game.game_over)
        self.assertEqual(game.winner, PLAYER_O)
        self.assertEqual(game.scores[PLAYER_O], 1)
        self.assertEqual(game.board[0][2], PLAYER_O)
        self.assertEqual(game.board[2][2], EMPTY)

    def test_caller_state_preserved_during_search(self) -> None:
        game = TicTacToeGame(starting_player=PLAYER_O)
        game.make_move(1, 1, PLAYER_O)
        game.make_move(0, 0, PLAYER_X)
        board_snapshot = [row[:] for row in game.board]
        scores_snapshot = dict(game.scores)
        history_snapshot = list(game._score_history)
        turn_snapshot = game.current_turn

        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard")
        move = ai.choose_best_move(game)
        self.assertIsNotNone(move)
        self.assertEqual(game.board, board_snapshot)
        self.assertEqual(dict(game.scores), scores_snapshot)
        self.assertEqual(game._score_history, history_snapshot)
        self.assertEqual(game.current_turn, turn_snapshot)
        self.assertFalse(game.game_over)

        forced_board = [
            [PLAYER_O, PLAYER_O, EMPTY],
            [PLAYER_X, PLAYER_X, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        for _ in range(5):
            self.assertEqual(ai.choose_best_move(forced_board), (0, 2))

    def test_binary_tree_construction_and_traversals(self) -> None:
        root = BinaryTreeNode(move=None, depth=0, player=PLAYER_O)
        n1 = BinaryTreeNode(move=(0, 0), depth=1, player=PLAYER_O)
        n2 = BinaryTreeNode(move=(0, 1), depth=1, player=PLAYER_O)
        n1_1 = BinaryTreeNode(move=(1, 1), depth=2, player=PLAYER_X)
        tree = GameStateBinaryTree(root=root)

        self.assertTrue(root.is_leaf())
        tree.insert_child(root, n1)
        tree.insert_child(root, n2)
        tree.insert_child(n1, n1_1)

        self.assertFalse(root.is_leaf())
        self.assertTrue(n1_1.is_leaf())
        self.assertTrue(n2.is_leaf())
        self.assertEqual(root.left, n1)
        self.assertEqual(n1.right, n2)
        self.assertEqual(n1.left, n1_1)
        self.assertEqual(tree.size, 4)
        self.assertEqual(tree.count_nodes(), 4)
        self.assertEqual(tree.get_height(), 3)
        self.assertEqual(
            [n.move for n in tree.traverse_preorder()],
            [None, (0, 0), (1, 1), (0, 1)],
        )
        self.assertEqual(
            [n.move for n in tree.traverse_inorder()],
            [(1, 1), (0, 0), (0, 1), None],
        )
        self.assertEqual(
            [n.move for n in tree.traverse_postorder()],
            [(1, 1), (0, 1), (0, 0), None],
        )

    def test_heuristic_center_and_threat_sum_symbol_agnostic(self) -> None:
        game = TicTacToeGame()
        ai_o = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="medium")
        ai_x = BacktrackingAIOpponent(ai_symbol=PLAYER_X, difficulty="medium")

        game.board = [
            [PLAYER_O, PLAYER_O, EMPTY],
            [EMPTY, PLAYER_O, EMPTY],
            [EMPTY, PLAYER_X, PLAYER_X],
        ]
        self.assertEqual(ai_o._evaluate_heuristic(game), 1)
        self.assertEqual(ai_x._evaluate_heuristic(game), -1)

        game.board = [
            [PLAYER_X, PLAYER_X, EMPTY],
            [PLAYER_X, PLAYER_X, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        self.assertEqual(ai_x._evaluate_heuristic(game), 4)
        self.assertEqual(ai_o._evaluate_heuristic(game), -4)

    def test_difficulty_preset_cycling(self) -> None:
        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O)
        self.assertEqual(ai.difficulty, "hard")
        self.assertEqual(ai.max_depth, 9)

        self.assertEqual(ai.cycle_difficulty(), "easy")
        self.assertEqual(ai.max_depth, 1)

        self.assertEqual(ai.cycle_difficulty(), "medium")
        self.assertEqual(ai.max_depth, 2)

        self.assertEqual(ai.cycle_difficulty(), "hard")
        self.assertEqual(ai.max_depth, 9)

        ai.set_difficulty("invalid")
        self.assertEqual(ai.difficulty, "hard")

    def test_switch_sides_with_x_as_ai(self) -> None:
        game = TicTacToeGame(
            starting_player=PLAYER_O,
            human_symbol=PLAYER_X,
            ai_symbol=PLAYER_O,
        )
        ai = BacktrackingAIOpponent(ai_symbol=game.ai_symbol, difficulty="hard")

        game.switch_sides(starting_player=PLAYER_O)
        ai.set_symbol(game.ai_symbol)

        self.assertEqual(game.human_symbol, PLAYER_O)
        self.assertEqual(game.ai_symbol, PLAYER_X)
        self.assertEqual(ai.ai_symbol, PLAYER_X)
        self.assertEqual(ai.human_symbol, PLAYER_O)
        self.assertEqual(game.current_turn, PLAYER_O)

        self.assertTrue(game.make_move(0, 0, PLAYER_O))
        self.assertTrue(game.make_move(1, 1, PLAYER_X))
        self.assertTrue(game.make_move(0, 1, PLAYER_O))
        self.assertEqual(ai.choose_best_move(game), (0, 2))

    def test_ai_tactical_win_and_block(self) -> None:
        ai = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard")
        win_board = [
            [PLAYER_O, PLAYER_O, EMPTY],
            [PLAYER_X, PLAYER_X, EMPTY],
            [PLAYER_X, EMPTY, EMPTY],
        ]
        self.assertEqual(ai.choose_best_move(win_board), (0, 2))

        block_board = [
            [PLAYER_X, PLAYER_X, EMPTY],
            [PLAYER_O, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        self.assertEqual(ai.choose_best_move(block_board), (0, 2))

        near_full_board = [
            [PLAYER_O, PLAYER_X, PLAYER_O],
            [PLAYER_O, PLAYER_X, PLAYER_X],
            [PLAYER_X, PLAYER_O, EMPTY],
        ]
        self.assertEqual(ai.choose_best_move(near_full_board), (2, 2))

        terminal_board = [
            [PLAYER_O, PLAYER_O, PLAYER_O],
            [PLAYER_X, PLAYER_X, EMPTY],
            [EMPTY, EMPTY, EMPTY],
        ]
        self.assertIsNone(ai.choose_best_move(terminal_board))

    def test_ai_vs_ai_hard_always_draws(self) -> None:
        game = TicTacToeGame(starting_player=PLAYER_O, human_symbol=PLAYER_X)
        ai_o = BacktrackingAIOpponent(ai_symbol=PLAYER_O, difficulty="hard")
        ai_x = BacktrackingAIOpponent(ai_symbol=PLAYER_X, difficulty="hard")

        plies = 0
        while not game.game_over:
            active_ai = ai_o if game.current_turn == PLAYER_O else ai_x
            move = active_ai.choose_best_move(game)
            self.assertIsNotNone(move)
            game.make_move(move[0], move[1], game.current_turn)
            plies += 1

        self.assertEqual(plies, 9)
        self.assertIsNone(game.winner)
        self.assertTrue(game.is_draw())


if __name__ == "__main__":
    unittest.main()