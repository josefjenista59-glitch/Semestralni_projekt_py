import sys
import os
import copy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pygame
from core.board import Board
from core.pieces import Pawn, King, Queen, Rook, Bishop, Knight

SQUARE = 80
BOARD_SIZE = SQUARE * 8
PANEL_WIDTH = 220
WIDTH = BOARD_SIZE + PANEL_WIDTH
HEIGHT = BOARD_SIZE

LIGHT       = (240, 217, 181)
DARK        = (181, 136,  99)
HIGHLIGHT   = (247, 247, 105, 180)
SEL_COLOR   = ( 20,  85,  30)
CHECK_COLOR = (220,  50,  50, 180)
LAST_MOVE   = (205, 210,  50, 140)

PANEL_BG   = ( 40,  40,  40)
TEXT_COLOR = (220, 220, 220)
BTN_COLOR  = ( 70,  70,  70)
BTN_HOVER  = ( 90,  90,  90)
BTN_BORDER = (140, 140, 140)
BTN_DISABLED = (50, 50, 50)

PIECE_SYMBOLS = {
    'Pawn':   {'w': '♙', 'b': '♟'},
    'Rook':   {'w': '♖', 'b': '♜'},
    'Knight': {'w': '♘', 'b': '♞'},
    'Bishop': {'w': '♗', 'b': '♝'},
    'Queen':  {'w': '♕', 'b': '♛'},
    'King':   {'w': '♔', 'b': '♚'},
}


def piece_symbol(piece):
    name = type(piece).__name__
    return PIECE_SYMBOLS.get(name, {}).get(piece.barva, '?')


def load_fonts():
    piece_font = None
    piece_candidates = ["Segoe UI Symbol", "Symbola", "DejaVu Sans", "Arial Unicode MS", "FreeSerif"]
    for name in piece_candidates:
        try:
            f = pygame.font.SysFont(name, 54)
            if f.render("♙", True, (0, 0, 0)).get_width() > 10:
                piece_font = f
                break
        except Exception:
            pass
    if piece_font is None:
        piece_font = pygame.font.SysFont(None, 54)

    ui_candidates = ["Segoe UI", "Arial", "Calibri", "Tahoma", "Verdana", "DejaVu Sans"]
    ui_font = ui_small = ui_coord = None
    for name in ui_candidates:
        try:
            f = pygame.font.SysFont(name, 20)
            # otestuj česky
            if f.render("čšž", True, (0, 0, 0)).get_width() > 10:
                ui_font  = pygame.font.SysFont(name, 20)
                ui_small = pygame.font.SysFont(name, 15)
                ui_coord = pygame.font.SysFont(name, 14)
                break
        except Exception:
            pass
    if ui_font is None:
        ui_font  = pygame.font.SysFont(None, 22)
        ui_small = pygame.font.SysFont(None, 16)
        ui_coord = pygame.font.SysFont(None, 14)

    return piece_font, ui_font, ui_small, ui_coord


def new_game():
    return {
        'board': Board(),
        'current_color': 'w',
        'status': '',
        'history': [],
        'last_move': None,
        'game_over': False,
        'undo_stack': [],
    }


def reset_selection():
    return None, []


def draw_board(screen, board, selected, legal_moves, last_move, font_piece, font_coord):
    in_check_pos = None
    for r in range(8):
        for c in range(8):
            p = board.grid[r][c]
            if isinstance(p, King) and board.is_in_check(p.barva):
                in_check_pos = (r, c)

    for row in range(8):
        for col in range(8):
            x, y = col * SQUARE, row * SQUARE
            pygame.draw.rect(screen, LIGHT if (row + col) % 2 == 0 else DARK, (x, y, SQUARE, SQUARE))

    if last_move:
        s = pygame.Surface((SQUARE, SQUARE), pygame.SRCALPHA)
        s.fill(LAST_MOVE)
        for (r, c) in last_move:
            screen.blit(s, (c * SQUARE, r * SQUARE))

    if selected:
        s = pygame.Surface((SQUARE, SQUARE), pygame.SRCALPHA)
        s.fill(HIGHLIGHT)
        screen.blit(s, (selected[1] * SQUARE, selected[0] * SQUARE))

    for (r, c) in legal_moves:
        x, y = c * SQUARE, r * SQUARE
        if board.grid[r][c] is not None:
            s = pygame.Surface((SQUARE, SQUARE), pygame.SRCALPHA)
            s.fill((*SEL_COLOR, 100))
            screen.blit(s, (x, y))
        else:
            dot = pygame.Surface((SQUARE, SQUARE), pygame.SRCALPHA)
            pygame.draw.circle(dot, (*SEL_COLOR, 150), (SQUARE // 2, SQUARE // 2), SQUARE // 7)
            screen.blit(dot, (x, y))

    if in_check_pos:
        s = pygame.Surface((SQUARE, SQUARE), pygame.SRCALPHA)
        s.fill(CHECK_COLOR)
        screen.blit(s, (in_check_pos[1] * SQUARE, in_check_pos[0] * SQUARE))

    for row in range(8):
        for col in range(8):
            piece = board.grid[row][col]
            if piece:
                sym = piece_symbol(piece)
                color = (255, 255, 255) if piece.barva == 'w' else (20, 20, 20)
                outline_color = (20, 20, 20) if piece.barva == 'w' else (200, 200, 200)
                cx = col * SQUARE + SQUARE // 2
                cy = row * SQUARE + SQUARE // 2
                for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
                    t = font_piece.render(sym, True, outline_color)
                    screen.blit(t, t.get_rect(center=(cx + dx, cy + dy)))
                t = font_piece.render(sym, True, color)
                screen.blit(t, t.get_rect(center=(cx, cy)))

    for i in range(8):
        lbl = font_coord.render(chr(ord('a') + i), True, DARK if i % 2 == 0 else LIGHT)
        screen.blit(lbl, (i * SQUARE + SQUARE - 14, BOARD_SIZE - 16))
        lbl = font_coord.render(str(8 - i), True, LIGHT if i % 2 == 0 else DARK)
        screen.blit(lbl, (2, i * SQUARE + 2))


def draw_button(screen, rect, label, font, mouse_pos, disabled=False):
    if disabled:
        color = BTN_DISABLED
        text_color = (100, 100, 100)
    else:
        color = BTN_HOVER if rect.collidepoint(mouse_pos) else BTN_COLOR
        text_color = TEXT_COLOR
    pygame.draw.rect(screen, color, rect, border_radius=6)
    pygame.draw.rect(screen, BTN_BORDER, rect, 2, border_radius=6)
    lbl = font.render(label, True, text_color)
    screen.blit(lbl, rect.move((rect.width - lbl.get_width()) // 2,
                                (rect.height - lbl.get_height()) // 2))


def draw_panel(screen, board, current_color, status, history, font_ui, font_small,
               btn_new, btn_undo, mouse_pos, can_undo):
    pygame.draw.rect(screen, PANEL_BG, (BOARD_SIZE, 0, PANEL_WIDTH, HEIGHT))

    y = 15
    tah_text = "Bily tahne" if current_color == 'w' else "Cerny tahne"
    lbl = font_ui.render(tah_text, True, TEXT_COLOR)
    screen.blit(lbl, (BOARD_SIZE + (PANEL_WIDTH - lbl.get_width()) // 2, y))
    y += 35

    if status:
        for line in status.split('\n'):
            s = font_ui.render(line, True, (255, 220, 80))
            screen.blit(s, (BOARD_SIZE + (PANEL_WIDTH - s.get_width()) // 2, y))
            y += 26
    y += 10

    pygame.draw.line(screen, (80, 80, 80), (BOARD_SIZE + 10, y), (BOARD_SIZE + PANEL_WIDTH - 10, y))
    y += 10

    hist_lbl = font_small.render("Historie tahu:", True, (160, 160, 160))
    screen.blit(hist_lbl, (BOARD_SIZE + 10, y))
    y += 20

    visible = history[-20:]
    for i in range(0, len(visible), 2):
        base = len(history) - len(visible) + i
        w_move = visible[i] if i < len(visible) else ''
        b_move = visible[i + 1] if i + 1 < len(visible) else ''
        t = font_small.render(f"{base // 2 + 1}. {w_move}  {b_move}", True, (180, 180, 180))
        screen.blit(t, (BOARD_SIZE + 10, y))
        y += 17

    draw_button(screen, btn_new,  "Nova hra [R]", font_ui, mouse_pos)
    draw_button(screen, btn_undo, "Zpet [Z]",     font_ui, mouse_pos, disabled=not can_undo)


def promotion_dialog(screen, barva, font_piece):
    choices = [Queen, Rook, Bishop, Knight]
    labels  = ['♕' if barva == 'w' else '♛',
               '♖' if barva == 'w' else '♜',
               '♗' if barva == 'w' else '♝',
               '♘' if barva == 'w' else '♞']

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    box_w, box_h = 360, 120
    bx = (WIDTH - box_w) // 2
    by = (HEIGHT - box_h) // 2
    pygame.draw.rect(screen, (60, 60, 60), (bx, by, box_w, box_h), border_radius=10)
    pygame.draw.rect(screen, (140, 140, 140), (bx, by, box_w, box_h), 2, border_radius=10)

    btn_size = 64
    gap = 10
    total = 4 * btn_size + 3 * gap
    start_x = bx + (box_w - total) // 2
    btn_y = by + 44
    rects = []
    for i, lbl in enumerate(labels):
        rx = start_x + i * (btn_size + gap)
        r = pygame.Rect(rx, btn_y, btn_size, btn_size)
        rects.append(r)
        pygame.draw.rect(screen, (80, 80, 80), r, border_radius=6)
        pygame.draw.rect(screen, (160, 160, 160), r, 2, border_radius=6)
        sym = font_piece.render(lbl, True, (255, 255, 255) if barva == 'w' else (20, 20, 20))
        screen.blit(sym, r.move((btn_size - sym.get_width()) // 2, (btn_size - sym.get_height()) // 2))

    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, r in enumerate(rects):
                    if r.collidepoint(event.pos):
                        return choices[i]
        pygame.time.wait(20)


def move_to_notation(piece, from_pos, to_pos, board_before):
    col_letters = 'abcdefgh'
    fc = col_letters[from_pos[1]]
    tc, tr = col_letters[to_pos[1]], str(8 - to_pos[0])
    name = type(piece).__name__
    if name == 'Pawn':
        return f"{fc}x{tc}{tr}" if from_pos[1] != to_pos[1] else f"{tc}{tr}"
    prefix = {'Rook': 'V', 'Knight': 'J', 'Bishop': 'S', 'Queen': 'D', 'King': 'K'}.get(name, '')
    capture = 'x' if board_before.grid[to_pos[0]][to_pos[1]] else ''
    return f"{prefix}{capture}{tc}{tr}"


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Sachy")

    font_piece, font_ui, font_small, font_coord = load_fonts()

    btn_new  = pygame.Rect(BOARD_SIZE + 20, HEIGHT - 100, PANEL_WIDTH - 40, 36)
    btn_undo = pygame.Rect(BOARD_SIZE + 20, HEIGHT -  55, PANEL_WIDTH - 40, 36)
    clock = pygame.time.Clock()

    state = new_game()
    selected, legal_moves = reset_selection()

    while True:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    state = new_game()
                    selected, legal_moves = reset_selection()
                elif event.key == pygame.K_z and state['undo_stack']:
                    prev = state['undo_stack'].pop()
                    state['board']         = prev['board']
                    state['current_color'] = prev['current_color']
                    state['status']        = prev['status']
                    state['history']       = prev['history']
                    state['last_move']     = prev['last_move']
                    state['game_over']     = prev['game_over']
                    selected, legal_moves  = reset_selection()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_new.collidepoint(event.pos):
                    state = new_game()
                    selected, legal_moves = reset_selection()
                    continue

                if btn_undo.collidepoint(event.pos) and state['undo_stack']:
                    prev = state['undo_stack'].pop()
                    state['board']         = prev['board']
                    state['current_color'] = prev['current_color']
                    state['status']        = prev['status']
                    state['history']       = prev['history']
                    state['last_move']     = prev['last_move']
                    state['game_over']     = prev['game_over']
                    selected, legal_moves  = reset_selection()
                    continue

                if state['game_over']:
                    continue

                mx, my = event.pos
                if mx >= BOARD_SIZE:
                    continue

                col = mx // SQUARE
                row = my // SQUARE
                board = state['board']

                if selected is None:
                    piece = board.get_piece(row, col)
                    if piece and piece.barva == state['current_color']:
                        selected = (row, col)
                        legal_moves = board.get_legal_moves(piece)
                else:
                    if (row, col) in legal_moves:
                        piece = board.get_piece(selected[0], selected[1])

                        promotion_choice = Queen
                        if isinstance(piece, Pawn) and (row == 0 or row == 7):
                            promotion_choice = promotion_dialog(screen, piece.barva, font_piece)

                        # uloz snapshot pro undo
                        state['undo_stack'].append({
                            'board':         copy.deepcopy(board),
                            'current_color': state['current_color'],
                            'status':        state['status'],
                            'history':       state['history'][:],
                            'last_move':     state['last_move'],
                            'game_over':     state['game_over'],
                        })

                        notation = move_to_notation(piece, selected, (row, col), board)
                        state['last_move'] = [selected, (row, col)]
                        board.move_piece(piece, row, col, promotion_choice)
                        state['history'].append(notation)

                        opponent = 'b' if state['current_color'] == 'w' else 'w'
                        if board.is_checkmate(opponent):
                            winner = "Bily" if state['current_color'] == 'w' else "Cerny"
                            state['status'] = f"Mat! {winner} vyhral!"
                            state['game_over'] = True
                        elif board.is_stalemate(opponent):
                            state['status'] = "Pat! Remiza"
                            state['game_over'] = True
                        elif board.is_in_check(opponent):
                            state['status'] = "Sach!"
                            state['current_color'] = opponent
                        else:
                            state['status'] = ''
                            state['current_color'] = opponent

                        selected, legal_moves = reset_selection()

                    elif board.get_piece(row, col) and board.get_piece(row, col).barva == state['current_color']:
                        selected = (row, col)
                        legal_moves = board.get_legal_moves(board.get_piece(row, col))
                    else:
                        selected, legal_moves = reset_selection()

        screen.fill((30, 30, 30))
        draw_board(screen, state['board'], selected, legal_moves,
                   state['last_move'], font_piece, font_coord)
        draw_panel(screen, state['board'], state['current_color'], state['status'],
                   state['history'], font_ui, font_small,
                   btn_new, btn_undo, mouse_pos, bool(state['undo_stack']))
        pygame.display.flip()
        clock.tick(60)


if __name__ == '__main__':
    main()
