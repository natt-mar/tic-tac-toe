"""
Team Number: Team 01
Game Name: Tic-Tac-Toe
Student Names: Natalie Mariño Figueroa
Module: opponent.py
"""

from __future__ import annotations
import random
import time
from typing import List, Optional, Tuple, Union

from game import TicTacToeGame, EMPTY, PLAYER_X, PLAYER_O, WINNING_COMBINATIONS


class BinaryTreeNode:

    def __init__(
        self,
        move: Optional[Tuple[int, int]] = None,
        score: Optional[int] = None,
        depth: int = 0,
        player: Optional[str] = None,
        left: Optional[BinaryTreeNode] = None,
        right: Optional[BinaryTreeNode] = None,
    ) -> None:
        self.move: Optional[Tuple[int, int]] = move
        self.score: Optional[int] = score
        self.depth: int = depth
        self.player: Optional[str] = player
        self.left: Optional[BinaryTreeNode] = left
        self.right: Optional[BinaryTreeNode] = right

    def is_leaf(self) -> bool:
        return self.left is None

    def add_child(self, child: BinaryTreeNode) -> None:
        if self.left is None:
            self.left = child
        else:
            sibling = self.left
            while sibling.right is not None:
                sibling = sibling.right
            sibling.right = child


class GameStateBinaryTree:

    def __init__(self, root: Optional[BinaryTreeNode] = None) -> None:
        self.root: Optional[BinaryTreeNode] = root
        self.node_count: int = 1 if root is not None else 0

    @property
    def size(self) -> int:
        return self.count_nodes()

    def insert_child(
        self, parent: BinaryTreeNode, child: BinaryTreeNode
    ) -> BinaryTreeNode:
        parent.add_child(child)
        self.node_count += 1
        return child

    def count_nodes(self, node: Optional[BinaryTreeNode] = None) -> int:
        current = self.root if node is None else node
        if current is None:
            return 0
        left_count = self.count_nodes(current.left) if current.left else 0
        right_count = self.count_nodes(current.right) if current.right else 0
        return 1 + left_count + right_count

    def get_height(self, node: Optional[BinaryTreeNode] = None) -> int:
        current = self.root if node is None else node
        if current is None:
            return 0
        left_h = self.get_height(current.left) if current.left else 0
        right_h = self.get_height(current.right) if current.right else 0
        return 1 + max(left_h, right_h)

    def traverse_preorder(
        self, node: Optional[BinaryTreeNode] = None
    ) -> List[BinaryTreeNode]:
        current = self.root if node is None else node
        if current is None:
            return []
        result = [current]
        if current.left:
            result.extend(self.traverse_preorder(current.left))
        if current.right:
            result.extend(self.traverse_preorder(current.right))
        return result

    def traverse_inorder(
        self, node: Optional[BinaryTreeNode] = None
    ) -> List[BinaryTreeNode]:
        current = self.root if node is None else node
        if current is None:
            return []
        result: List[BinaryTreeNode] = []
        if current.left:
            result.extend(self.traverse_inorder(current.left))
        result.append(current)
        if current.right:
            result.extend(self.traverse_inorder(current.right))
        return result

    def traverse_postorder(
        self, node: Optional[BinaryTreeNode] = None
    ) -> List[BinaryTreeNode]:
        current = self.root if node is None else node
        if current is None:
            return []
        result: List[BinaryTreeNode] = []
        if current.left:
            result.extend(self.traverse_postorder(current.left))
        if current.right:
            result.extend(self.traverse_postorder(current.right))
        result.append(current)
        return result

    preorder = traverse_preorder
    preorder_traversal = traverse_preorder
    inorder = traverse_inorder
    inorder_traversal = traverse_inorder
    postorder = traverse_postorder
    postorder_traversal = traverse_postorder

    def clear(self) -> None:
        self.root = None
        self.node_count = 0


class BacktrackingAIOpponent:

    DIFFICULTY_LEVELS: Tuple[str, ...] = ("easy", "medium", "hard")

    def __init__(
        self,
        ai_player: str = PLAYER_O,
        human_player: Optional[str] = None,
        max_depth: Optional[int] = None,
        ai_symbol: Optional[str] = None,
        human_symbol: Optional[str] = None,
        difficulty: str = "hard",
    ) -> None:
        resolved_ai = ai_symbol if ai_symbol is not None else ai_player
        resolved_human = (
            human_symbol
            if human_symbol is not None
            else (
                human_player
                if human_player is not None
                else (PLAYER_X if resolved_ai == PLAYER_O else PLAYER_O)
            )
        )
        self._ai_symbol: str = resolved_ai
        self._human_symbol: str = resolved_human
        self._custom_max_depth: Optional[int] = max_depth
        self.difficulty: str = (
            difficulty.lower()
            if difficulty.lower() in self.DIFFICULTY_LEVELS
            else "hard"
        )
        self.max_depth: int = self._resolve_depth()

        self.tree: GameStateBinaryTree = GameStateBinaryTree()
        self.nodes_explored: int = 0
        self.max_depth_reached: int = 0
        self.backtracks: int = 0
        self.last_score: int = 0
        self.last_move: Optional[Tuple[int, int]] = None
        self.last_decision_time_ms: float = 0.0

    def _resolve_depth(self) -> int:
        if self._custom_max_depth is not None:
            return self._custom_max_depth
        if self.difficulty == "easy":
            return 1
        if self.difficulty == "medium":
            return 2
        return 9

    def set_difficulty(self, difficulty: str) -> None:
        normalized = difficulty.lower()
        if normalized in self.DIFFICULTY_LEVELS:
            self.difficulty = normalized
            self._custom_max_depth = None
            self.max_depth = self._resolve_depth()

    def cycle_difficulty(self) -> str:
        idx = self.DIFFICULTY_LEVELS.index(self.difficulty)
        next_diff = self.DIFFICULTY_LEVELS[(idx + 1) % len(self.DIFFICULTY_LEVELS)]
        self.set_difficulty(next_diff)
        return self.difficulty

    @property
    def ai_symbol(self) -> str:
        return self._ai_symbol

    @ai_symbol.setter
    def ai_symbol(self, value: str) -> None:
        self._ai_symbol = value
        self._human_symbol = PLAYER_X if value == PLAYER_O else PLAYER_O

    @property
    def ai_player(self) -> str:
        return self._ai_symbol

    @ai_player.setter
    def ai_player(self, value: str) -> None:
        self.ai_symbol = value

    @property
    def human_symbol(self) -> str:
        return self._human_symbol

    @human_symbol.setter
    def human_symbol(self, value: str) -> None:
        self._human_symbol = value

    @property
    def human_player(self) -> str:
        return self._human_symbol

    @human_player.setter
    def human_player(self, value: str) -> None:
        self._human_symbol = value

    @property
    def state_tree(self) -> GameStateBinaryTree:
        return self.tree

    @state_tree.setter
    def state_tree(self, value: GameStateBinaryTree) -> None:
        self.tree = value

    @property
    def nodes_evaluated(self) -> int:
        return self.nodes_explored

    @property
    def depth_reached(self) -> int:
        return self.max_depth_reached

    @property
    def tree_height(self) -> int:
        return self.tree.get_height()

    def set_symbol(self, symbol: str) -> None:
        self.ai_symbol = symbol
        self.reset()

    def reset(self) -> None:
        self.tree.clear()
        self.nodes_explored = 0
        self.max_depth_reached = 0
        self.backtracks = 0
        self.last_score = 0
        self.last_move = None
        self.last_decision_time_ms = 0.0

    def choose_best_move(
        self, game_or_board: Union[TicTacToeGame, List[List[str]]]
    ) -> Optional[Tuple[int, int]]:
        start_time = time.perf_counter()
        self.reset()

        if isinstance(game_or_board, list):
            working_game = TicTacToeGame(
                starting_player=self._ai_symbol,
                human_symbol=self._human_symbol,
                ai_symbol=self._ai_symbol,
            )
            working_game.board = [row[:] for row in game_or_board]
            working_game.winner = working_game.check_winner()
            working_game.game_over = (
                working_game.winner is not None or working_game.is_board_full()
            )
        else:
            working_game = game_or_board.clone()

        if working_game.is_game_over():
            self.last_decision_time_ms = (time.perf_counter() - start_time) * 1000.0
            return None

        available_moves = working_game.get_available_moves()
        if not available_moves:
            self.last_decision_time_ms = (time.perf_counter() - start_time) * 1000.0
            return None

        root_node = BinaryTreeNode(
            move=None,
            depth=0,
            player=self._ai_symbol,
        )
        self.tree = GameStateBinaryTree(root=root_node)
        self.nodes_explored = 1
        self.max_depth_reached = 0
        self.backtracks = 0

        use_pruning = self.max_depth >= 2
        best_score: int = -1000
        best_move: Optional[Tuple[int, int]] = None
        alpha: int = -1000
        beta: int = 1000

        evaluated_moves: List[Tuple[int, Tuple[int, int]]] = []

        for row, col in available_moves:
            working_game.make_move(row, col, self._ai_symbol)
            child_node = BinaryTreeNode(
                move=(row, col),
                depth=1,
                player=self._ai_symbol,
            )
            self.tree.insert_child(root_node, child_node)
            self.nodes_explored += 1
            if 1 > self.max_depth_reached:
                self.max_depth_reached = 1

            score = self._minimax(
                working_game,
                depth=1,
                is_maximizing=False,
                parent_node=child_node,
                alpha=alpha,
                beta=beta,
                use_pruning=use_pruning,
            )
            child_node.score = score
            evaluated_moves.append((score, (row, col)))

            working_game.undo_move(row, col)
            self.backtracks += 1

            if score > best_score:
                best_score = score
                best_move = (row, col)

            if use_pruning:
                alpha = max(alpha, best_score - 1)

        evaluated_moves.sort(key=lambda item: item[0], reverse=True)
        selected_score, chosen_move = self._select_move_by_difficulty(
            evaluated_moves, fallback_move=best_move, fallback_score=best_score
        )

        root_node.score = selected_score
        self.last_score = selected_score
        self.last_move = chosen_move
        self.last_decision_time_ms = (time.perf_counter() - start_time) * 1000.0
        return chosen_move

    def _select_move_by_difficulty(
        self,
        evaluated_moves: List[Tuple[int, Tuple[int, int]]],
        fallback_move: Optional[Tuple[int, int]],
        fallback_score: int,
    ) -> Tuple[int, Tuple[int, int]]:
        top_score = evaluated_moves[0][0]
        best_candidates = [m for m in evaluated_moves if m[0] == top_score]

        if self.difficulty == "hard" or top_score >= 9 or len(evaluated_moves) == 1:
            return random.choice(best_candidates)

        if self.difficulty == "medium":
            if random.random() < 0.70:
                return random.choice(best_candidates)
            pool = evaluated_moves[: min(3, len(evaluated_moves))]
            return random.choice(pool)

        if random.random() < 0.45:
            return random.choice(best_candidates)
        if fallback_move is not None and random.random() < 0.25:
            return (fallback_score, fallback_move)
        return random.choice(evaluated_moves)

    choose_move = choose_best_move
    get_best_move = choose_best_move
    find_best_move = choose_best_move
    select_move = choose_best_move

    def _evaluate_terminal(self, game: TicTacToeGame, depth: int) -> Optional[int]:
        winner = game.check_winner()
        if winner == self._ai_symbol:
            return 10 - depth
        if winner == self._human_symbol:
            return depth - 10
        if game.is_board_full():
            return 0
        return None

    def _evaluate_heuristic(self, game: TicTacToeGame) -> int:
        center_piece = game.board[1][1]
        if center_piece == self._ai_symbol:
            center_val = 1
        elif center_piece == self._human_symbol:
            center_val = -1
        else:
            center_val = 0

        ai_threats = 0
        human_threats = 0
        for line in WINNING_COMBINATIONS:
            cells = [game.board[r][c] for r, c in line]
            if cells.count(self._ai_symbol) == 2 and cells.count(EMPTY) == 1:
                ai_threats += 1
            if cells.count(self._human_symbol) == 2 and cells.count(EMPTY) == 1:
                human_threats += 1

        raw = center_val + 2 * ai_threats - 2 * human_threats
        return max(-4, min(4, raw))

    def _minimax(
        self,
        game: TicTacToeGame,
        depth: int,
        is_maximizing: bool,
        parent_node: BinaryTreeNode,
        alpha: int = -1000,
        beta: int = 1000,
        use_pruning: bool = False,
    ) -> int:
        if depth > self.max_depth_reached:
            self.max_depth_reached = depth

        terminal_score = self._evaluate_terminal(game, depth)
        if terminal_score is not None:
            return terminal_score
        if depth >= self.max_depth:
            return self._evaluate_heuristic(game)

        available_moves = game.get_available_moves()
        active_symbol = self._ai_symbol if is_maximizing else self._human_symbol

        if is_maximizing:
            best_val = -1000
            for row, col in available_moves:
                game.make_move(row, col, active_symbol)
                child = BinaryTreeNode(
                    move=(row, col),
                    depth=depth + 1,
                    player=active_symbol,
                )
                self.tree.insert_child(parent_node, child)
                self.nodes_explored += 1

                val = self._minimax(
                    game, depth + 1, False, child, alpha, beta, use_pruning
                )
                child.score = val
                game.undo_move(row, col)
                self.backtracks += 1

                if val > best_val:
                    best_val = val
                if use_pruning:
                    alpha = max(alpha, best_val)
                    if beta <= alpha:
                        break
            return best_val

        best_val = 1000
        for row, col in available_moves:
            game.make_move(row, col, active_symbol)
            child = BinaryTreeNode(
                move=(row, col),
                depth=depth + 1,
                player=active_symbol,
            )
            self.tree.insert_child(parent_node, child)
            self.nodes_explored += 1

            val = self._minimax(
                game, depth + 1, True, child, alpha, beta, use_pruning
            )
            child.score = val
            game.undo_move(row, col)
            self.backtracks += 1

            if val < best_val:
                best_val = val
            if use_pruning:
                beta = min(beta, best_val)
                if beta <= alpha:
                    break
        return best_val