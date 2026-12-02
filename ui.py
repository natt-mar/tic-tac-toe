"""
Team Number: Team 01
Game Name: Tic-Tac-Toe
Student Names: Natalie Mariño Figueroa
Module: ui.py
"""

from __future__ import annotations
from typing import Optional, Tuple
import pygame

from game import TicTacToeGame, EMPTY, PLAYER_X, PLAYER_O, Position
from opponent import BacktrackingAIOpponent


class TicTacToeUI:

    WIDTH: int = 520
    HEIGHT: int = 660

    BG_COLOR: Tuple[int, int, int] = (22, 25, 30)
    CARD_COLOR: Tuple[int, int, int] = (32, 37, 45)
    GRID_COLOR: Tuple[int, int, int] = (58, 66, 78)
    HOVER_COLOR: Tuple[int, int, int] = (40, 47, 57)

    TEXT_PRIMARY: Tuple[int, int, int] = (242, 245, 249)
    TEXT_MUTED: Tuple[int, int, int] = (176, 184, 196)
    COLOR_X: Tuple[int, int, int] = (82, 158, 248)
    COLOR_O: Tuple[int, int, int] = (244, 102, 102)
    WIN_LINE_COLOR: Tuple[int, int, int] = (250, 204, 21)

    BTN_BG: Tuple[int, int, int] = (40, 46, 56)
    BTN_HOVER: Tuple[int, int, int] = (54, 62, 75)
    BTN_BORDER: Tuple[int, int, int] = (78, 88, 104)

    FONT_CANDIDATES: Tuple[str, ...] = (
        "segoeui",
        "arial",
        "dejavusans",
        "liberationsans",
        "helvetica",
        "sans",
    )

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Tic-Tac-Toe AI")
        self.screen: pygame.Surface = pygame.display.set_mode(
            (self.WIDTH, self.HEIGHT)
        )
        self.clock: pygame.time.Clock = pygame.time.Clock()

        self.font_title = self._load_font(32, bold=True)
        self.font_score = self._load_font(19, bold=True)
        self.font_status = self._load_font(24, bold=True)
        self.font_button = self._load_font(15, bold=True)

        self.score_rect = pygame.Rect(55, 76, self.WIDTH - 110, 48)
        self.board_size: int = 360
        self.board_rect = pygame.Rect(
            (self.WIDTH - self.board_size) // 2,
            152,
            self.board_size,
            self.board_size,
        )
        self.cell_size: int = self.board_size // 3

        btn_width = 144
        btn_height = 44
        btn_y = 582
        gap = 12
        start_x = (self.WIDTH - (btn_width * 3 + gap * 2)) // 2

        self.new_round_rect = pygame.Rect(start_x, btn_y, btn_width, btn_height)
        self.switch_sides_rect = pygame.Rect(
            start_x + btn_width + gap, btn_y, btn_width, btn_height
        )
        self.difficulty_rect = pygame.Rect(
            start_x + (btn_width + gap) * 2, btn_y, btn_width, btn_height
        )

    def _load_font(self, size: int, bold: bool = False) -> pygame.font.Font:
        for family in self.FONT_CANDIDATES:
            matched_path = pygame.font.match_font(family, bold=bold)
            if matched_path:
                return pygame.font.Font(matched_path, size)
        return pygame.font.Font(None, size)

    def render(
        self,
        game: TicTacToeGame,
        opponent: Optional[BacktrackingAIOpponent] = None,
        ai_thinking: bool = False,
    ) -> None:
        self.screen.fill(self.BG_COLOR)
        mouse_pos = pygame.mouse.get_pos()

        difficulty_label = (
            opponent.difficulty.capitalize() if opponent is not None else "Hard"
        )

        self._draw_header(game)
        self._draw_board(game, mouse_pos, ai_thinking)
        self._draw_status(game, ai_thinking)
        self._draw_buttons(mouse_pos, difficulty_label)

        pygame.display.flip()

    def _draw_header(self, game: TicTacToeGame) -> None:
        title_surf = self.font_title.render("TIC-TAC-TOE", True, self.TEXT_PRIMARY)
        title_rect = title_surf.get_rect(center=(self.WIDTH // 2, 42))
        self.screen.blit(title_surf, title_rect)

        pygame.draw.rect(
            self.screen, self.CARD_COLOR, self.score_rect, border_radius=12
        )

        human_color = (
            self.COLOR_X if game.human_symbol == PLAYER_X else self.COLOR_O
        )
        ai_color = self.COLOR_X if game.ai_symbol == PLAYER_X else self.COLOR_O

        human_text = f"Human ({game.human_symbol}): {game.scores[game.human_symbol]}"
        draws_text = f"Draws: {game.scores['Draws']}"
        ai_text = f"AI ({game.ai_symbol}): {game.scores[game.ai_symbol]}"

        human_surf = self.font_score.render(human_text, True, human_color)
        draws_surf = self.font_score.render(draws_text, True, self.TEXT_MUTED)
        ai_surf = self.font_score.render(ai_text, True, ai_color)

        col_w = self.score_rect.width // 3
        self.screen.blit(
            human_surf,
            human_surf.get_rect(
                center=(self.score_rect.left + col_w // 2 + 8, self.score_rect.centery)
            ),
        )
        self.screen.blit(
            draws_surf,
            draws_surf.get_rect(center=self.score_rect.center),
        )
        self.screen.blit(
            ai_surf,
            ai_surf.get_rect(
                center=(self.score_rect.right - col_w // 2 - 8, self.score_rect.centery)
            ),
        )

    def _draw_board(
        self,
        game: TicTacToeGame,
        mouse_pos: Tuple[int, int],
        ai_thinking: bool,
    ) -> None:
        pygame.draw.rect(
            self.screen, self.CARD_COLOR, self.board_rect, border_radius=16
        )

        hovered_cell = self.get_cell_at_pos(mouse_pos)
        can_interact = (
            not game.game_over
            and not ai_thinking
            and game.current_turn == game.human_symbol
        )

        if can_interact and hovered_cell is not None:
            hr, hc = hovered_cell
            if game.board[hr][hc] == EMPTY:
                cell_rect = pygame.Rect(
                    self.board_rect.left + hc * self.cell_size + 8,
                    self.board_rect.top + hr * self.cell_size + 8,
                    self.cell_size - 16,
                    self.cell_size - 16,
                )
                pygame.draw.rect(
                    self.screen, self.HOVER_COLOR, cell_rect, border_radius=10
                )

        pad = 16
        for i in (1, 2):
            x = self.board_rect.left + i * self.cell_size
            pygame.draw.line(
                self.screen,
                self.GRID_COLOR,
                (x, self.board_rect.top + pad),
                (x, self.board_rect.bottom - pad),
                2,
            )
            y = self.board_rect.top + i * self.cell_size
            pygame.draw.line(
                self.screen,
                self.GRID_COLOR,
                (self.board_rect.left + pad, y),
                (self.board_rect.right - pad, y),
                2,
            )

        for r in range(3):
            for c in range(3):
                piece = game.board[r][c]
                if piece == PLAYER_X:
                    self._draw_x(r, c)
                elif piece == PLAYER_O:
                    self._draw_o(r, c)

        if game.winning_line is not None:
            (r1, c1), (r2, c2) = game.winning_line
            start_px = self._cell_center(r1, c1)
            end_px = self._cell_center(r2, c2)
            pygame.draw.line(
                self.screen, self.WIN_LINE_COLOR, start_px, end_px, 6
            )

    def _cell_center(self, row: int, col: int) -> Tuple[int, int]:
        cx = self.board_rect.left + col * self.cell_size + self.cell_size // 2
        cy = self.board_rect.top + row * self.cell_size + self.cell_size // 2
        return cx, cy

    def _draw_x(self, row: int, col: int) -> None:
        cx, cy = self._cell_center(row, col)
        offset = 32
        pygame.draw.line(
            self.screen,
            self.COLOR_X,
            (cx - offset, cy - offset),
            (cx + offset, cy + offset),
            8,
        )
        pygame.draw.line(
            self.screen,
            self.COLOR_X,
            (cx + offset, cy - offset),
            (cx - offset, cy + offset),
            8,
        )

    def _draw_o(self, row: int, col: int) -> None:
        cx, cy = self._cell_center(row, col)
        pygame.draw.circle(self.screen, self.COLOR_O, (cx, cy), 34, 7)

    def _draw_status(self, game: TicTacToeGame, ai_thinking: bool) -> None:
        if game.game_over:
            if game.winner == game.human_symbol:
                message = "You Win!"
                color = self.COLOR_X if game.human_symbol == PLAYER_X else self.COLOR_O
            elif game.winner == game.ai_symbol:
                message = "AI Wins!"
                color = self.COLOR_X if game.ai_symbol == PLAYER_X else self.COLOR_O
            else:
                message = "Match Ended in a Draw!"
                color = self.TEXT_PRIMARY
        elif ai_thinking or game.current_turn == game.ai_symbol:
            message = f"AI Thinking ({game.ai_symbol})..."
            color = self.TEXT_MUTED
        else:
            message = f"Your Turn ({game.human_symbol})"
            color = self.TEXT_PRIMARY

        status_surf = self.font_status.render(message, True, color)
        status_rect = status_surf.get_rect(center=(self.WIDTH // 2, 544))
        self.screen.blit(status_surf, status_rect)

    def _draw_buttons(
        self, mouse_pos: Tuple[int, int], difficulty_label: str
    ) -> None:
        for rect, label in (
            (self.new_round_rect, "New Round (R)"),
            (self.switch_sides_rect, "Switch X / O"),
            (self.difficulty_rect, f"AI: {difficulty_label}"),
        ):
            is_hovered = rect.collidepoint(mouse_pos)
            bg = self.BTN_HOVER if is_hovered else self.BTN_BG
            pygame.draw.rect(self.screen, bg, rect, border_radius=10)
            pygame.draw.rect(
                self.screen, self.BTN_BORDER, rect, width=1, border_radius=10
            )
            txt_surf = self.font_button.render(label, True, self.TEXT_PRIMARY)
            self.screen.blit(txt_surf, txt_surf.get_rect(center=rect.center))

    def get_cell_at_pos(self, pos: Tuple[int, int]) -> Optional[Position]:
        if not self.board_rect.collidepoint(pos):
            return None
        col = (pos[0] - self.board_rect.left) // self.cell_size
        row = (pos[1] - self.board_rect.top) // self.cell_size
        if 0 <= row < 3 and 0 <= col < 3:
            return (row, col)
        return None

    def is_new_round_clicked(self, pos: Tuple[int, int]) -> bool:
        return self.new_round_rect.collidepoint(pos)

    def is_switch_sides_clicked(self, pos: Tuple[int, int]) -> bool:
        return self.switch_sides_rect.collidepoint(pos)

    def is_difficulty_clicked(self, pos: Tuple[int, int]) -> bool:
        return self.difficulty_rect.collidepoint(pos)