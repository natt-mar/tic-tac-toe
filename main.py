"""
Team Number: Team 01
Game Name: Tic-Tac-Toe
Student Names: Natalie Mariño Figueroa
Module: main.py
"""

from __future__ import annotations
import sys
from typing import Optional
import pygame

from game import TicTacToeGame, PLAYER_X, PLAYER_O
from opponent import BacktrackingAIOpponent
from ui import TicTacToeUI

AI_RESPONSE_DELAY_MS: int = 250


def main() -> None:
    game = TicTacToeGame(
        starting_player=PLAYER_O,
        human_symbol=PLAYER_X,
        ai_symbol=PLAYER_O,
    )
    opponent = BacktrackingAIOpponent(
        ai_symbol=game.ai_symbol,
        human_symbol=game.human_symbol,
        difficulty="hard",
    )
    ui = TicTacToeUI()

    ai_execute_at_ms: Optional[int] = None

    def schedule_ai_if_needed() -> None:
        nonlocal ai_execute_at_ms
        if not game.game_over and game.current_turn == game.ai_symbol:
            ai_execute_at_ms = pygame.time.get_ticks() + AI_RESPONSE_DELAY_MS
        else:
            ai_execute_at_ms = None

    def start_new_round() -> None:
        nonlocal ai_execute_at_ms
        game.reset_board(starting_player=PLAYER_O)
        opponent.reset()
        ai_execute_at_ms = None
        schedule_ai_if_needed()

    def switch_player_sides() -> None:
        nonlocal ai_execute_at_ms
        game.switch_sides(starting_player=PLAYER_O)
        opponent.set_symbol(game.ai_symbol)
        ai_execute_at_ms = None
        schedule_ai_if_needed()

    schedule_ai_if_needed()

    running = True
    while running:
        now_ms = pygame.time.get_ticks()
        ai_thinking = ai_execute_at_ms is not None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    start_new_round()
                    ai_thinking = ai_execute_at_ms is not None
                elif event.key == pygame.K_s:
                    switch_player_sides()
                    ai_thinking = ai_execute_at_ms is not None
                elif event.key == pygame.K_d:
                    opponent.cycle_difficulty()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if ui.is_new_round_clicked(pos):
                    start_new_round()
                    ai_thinking = ai_execute_at_ms is not None
                elif ui.is_switch_sides_clicked(pos):
                    switch_player_sides()
                    ai_thinking = ai_execute_at_ms is not None
                elif ui.is_difficulty_clicked(pos):
                    opponent.cycle_difficulty()
                elif (
                    not ai_thinking
                    and not game.game_over
                    and game.current_turn == game.human_symbol
                ):
                    cell = ui.get_cell_at_pos(pos)
                    if cell is not None and game.make_move(cell[0], cell[1], game.human_symbol):
                        schedule_ai_if_needed()
                        ai_thinking = ai_execute_at_ms is not None

        if ai_execute_at_ms is not None and now_ms >= ai_execute_at_ms:
            ai_execute_at_ms = None
            ai_thinking = False
            if not game.game_over and game.current_turn == game.ai_symbol:
                best_move = opponent.choose_best_move(game)
                if best_move is not None:
                    game.make_move(best_move[0], best_move[1], game.ai_symbol)

        ui.render(game, opponent, ai_thinking=ai_thinking)
        ui.clock.tick(60)

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()