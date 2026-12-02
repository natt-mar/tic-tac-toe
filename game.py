"""
Team Number: Team 01
Game Name: Tic-Tac-Toe
Student Names: Natalie Mariño Figueroa
Module: game.py
"""

from __future__ import annotations
from typing import Dict, List, Optional, Tuple, Union

Position = Tuple[int, int]
Board = List[List[str]]

EMPTY: str = " "
PLAYER_X: str = "X"
PLAYER_O: str = "O"

WINNING_COMBINATIONS: Tuple[Tuple[Position, ...], ...] = (
    ((0, 0), (0, 1), (0, 2)),
    ((1, 0), (1, 1), (1, 2)),
    ((2, 0), (2, 1), (2, 2)),
    ((0, 0), (1, 0), (2, 0)),
    ((0, 1), (1, 1), (2, 1)),
    ((0, 2), (1, 2), (2, 2)),
    ((0, 0), (1, 1), (2, 2)),
    ((0, 2), (1, 1), (2, 0)),
)


class ScoreBoard(dict):

    def __missing__(self, key: str) -> int:
        if isinstance(key, str) and key.strip().lower() in (
            "",
            "draw",
            "draws",
            "tie",
            "ties",
            "empate",
            "empates",
        ):
            return self.get("Draws", 0)
        return 0


class TicTacToeGame:

    def __init__(
        self,
        starting_player: Optional[str] = None,
        human_symbol: Optional[str] = None,
        ai_symbol: Optional[str] = None,
    ) -> None:
        self.human_symbol: str = human_symbol if human_symbol is not None else PLAYER_X
        self.ai_symbol: str = (
            ai_symbol
            if ai_symbol is not None
            else (PLAYER_O if self.human_symbol == PLAYER_X else PLAYER_X)
        )
        initial_turn = starting_player if starting_player is not None else PLAYER_O

        self.board: Board = [[EMPTY for _ in range(3)] for _ in range(3)]
        self.current_turn: str = initial_turn
        self.winner: Optional[str] = None
        self.winning_line: Optional[Tuple[Position, Position]] = None
        self.game_over: bool = False
        self.scores: Dict[str, int] = ScoreBoard(
            {PLAYER_X: 0, PLAYER_O: 0, "Draws": 0}
        )
        self._score_history: List[Optional[str]] = []
        self._last_score_key: Optional[str] = None

    @property
    def current_player(self) -> str:
        return self.current_turn

    @current_player.setter
    def current_player(self, value: str) -> None:
        self.current_turn = value

    def reset(self, starting_player: Optional[str] = None) -> None:
        self.board = [[EMPTY for _ in range(3)] for _ in range(3)]
        self.current_turn = (
            starting_player if starting_player is not None else PLAYER_O
        )
        self.winner = None
        self.winning_line = None
        self.game_over = False
        self._score_history.clear()
        self._last_score_key = None

    reset_board = reset
    new_game = reset
    clear_board = reset

    def reset_scores(self) -> None:
        self.scores = ScoreBoard({PLAYER_X: 0, PLAYER_O: 0, "Draws": 0})
        self._score_history.clear()
        self._last_score_key = None

    def switch_sides(self, starting_player: str = PLAYER_O) -> None:
        self.human_symbol, self.ai_symbol = self.ai_symbol, self.human_symbol
        self.reset(starting_player=starting_player)

    swap_sides = switch_sides
    swap_symbols = switch_sides

    def is_valid_move(
        self,
        row_or_board: Union[int, Board],
        col_or_row: int,
        col: Optional[int] = None,
    ) -> bool:
        if isinstance(row_or_board, list):
            target_board = row_or_board
            r, c = col_or_row, (col if col is not None else -1)
        else:
            if self.game_over:
                return False
            target_board = self.board
            r, c = row_or_board, col_or_row

        if (
            isinstance(r, bool)
            or isinstance(c, bool)
            or not isinstance(r, int)
            or not isinstance(c, int)
        ):
            return False
        if not (0 <= r < 3 and 0 <= c < 3):
            return False
        return target_board[r][c] == EMPTY

    def make_move(self, row: int, col: int, player: Optional[str] = None) -> bool:
        if not self.is_valid_move(row, col):
            return False

        active_player = player if player is not None else self.current_turn
        if active_player not in (PLAYER_X, PLAYER_O):
            return False

        self.board[row][col] = active_player

        self.winner = self.check_winner()
        score_key: Optional[str] = None
        if self.winner is not None:
            self.game_over = True
            self.scores[self.winner] = self.scores.get(self.winner, 0) + 1
            score_key = self.winner
        elif self.is_board_full():
            self.game_over = True
            self.scores["Draws"] = self.scores.get("Draws", 0) + 1
            score_key = "Draws"
        else:
            self.current_turn = (
                PLAYER_O if active_player == PLAYER_X else PLAYER_X
            )

        self._score_history.append(score_key)
        self._last_score_key = score_key
        return True

    def undo_move(self, row: int, col: int) -> None:
        if (
            isinstance(row, bool)
            or isinstance(col, bool)
            or not isinstance(row, int)
            or not isinstance(col, int)
        ):
            return
        if not (0 <= row < 3 and 0 <= col < 3):
            return

        previous_piece = self.board[row][col]
        if previous_piece not in (PLAYER_X, PLAYER_O):
            return

        self.board[row][col] = EMPTY

        if self._score_history:
            recorded_key = self._score_history.pop()
            if recorded_key is not None:
                current_val = self.scores.get(recorded_key, 0)
                self.scores[recorded_key] = max(0, current_val - 1)
            self._last_score_key = (
                self._score_history[-1] if self._score_history else None
            )

        self.winner = None
        self.winning_line = None
        self.game_over = False
        self.current_turn = previous_piece

    def get_available_moves(
        self, board: Optional[Board] = None
    ) -> List[Position]:
        target_board = board if board is not None else self.board
        return [
            (r, c)
            for r in range(3)
            for c in range(3)
            if target_board[r][c] == EMPTY
        ]

    def check_winner(
        self, board: Optional[Board] = None
    ) -> Union[
        Optional[str],
        Tuple[Optional[str], Optional[Tuple[Position, Position]]],
    ]:
        target_board = board if board is not None else self.board
        for line in WINNING_COMBINATIONS:
            (r1, c1), (r2, c2), (r3, c3) = line
            first = target_board[r1][c1]
            if (
                first != EMPTY
                and first == target_board[r2][c2] == target_board[r3][c3]
            ):
                endpoints = (line[0], line[2])
                if board is not None:
                    return first, endpoints
                self.winning_line = endpoints
                return first

        if board is not None:
            return None, None
        self.winning_line = None
        return None

    def is_board_full(self, board: Optional[Board] = None) -> bool:
        target_board = board if board is not None else self.board
        return all(cell != EMPTY for row in target_board for cell in row)

    def is_draw(self, board: Optional[Board] = None) -> bool:
        if board is not None:
            winner, _ = self.check_winner(board)
            return winner is None and self.is_board_full(board)
        return self.check_winner() is None and self.is_board_full()

    def is_game_over(self, board: Optional[Board] = None) -> bool:
        if board is not None:
            winner, _ = self.check_winner(board)
            return winner is not None or self.is_board_full(board)
        return self.check_winner() is not None or self.is_board_full()

    def clone(self) -> TicTacToeGame:
        copy_game = TicTacToeGame(
            starting_player=self.current_turn,
            human_symbol=self.human_symbol,
            ai_symbol=self.ai_symbol,
        )
        copy_game.current_turn = self.current_turn
        copy_game.board = [row[:] for row in self.board]
        copy_game.winner = self.winner
        copy_game.winning_line = self.winning_line
        copy_game.game_over = self.game_over
        copy_game.scores = ScoreBoard(self.scores)
        copy_game._score_history = list(self._score_history)
        copy_game._last_score_key = self._last_score_key
        return copy_game