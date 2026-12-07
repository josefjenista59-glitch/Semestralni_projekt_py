import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.board import Board
from core.pieces import Rook, King, Pawn, Bishop


def test_basic_legal_moves():
    board = Board()
    vez = board.get_piece(7, 0)
    assert board.get_legal_moves(vez) == []

    jezdec = board.get_piece(7, 1)
    assert set(board.get_legal_moves(jezdec)) == {(5, 0), (5, 2)}


def test_pin_and_check():
    board = Board()
    board.grid = [[None for _ in range(8)] for _ in range(8)]

    # Strelec na (4,1) utoci diagonalne pres (5,2) a (6,3) na krale (7,4).
    # Pesec na (6,3) je pripinany — jakykoliv jeho tah odkryje krale.
    bily_kral = King('w', 7, 4)
    bily_pesec = Pawn('w', 6, 3)
    cerny_strelec = Bishop('b', 4, 1)

    board.grid[7][4] = bily_kral
    board.grid[6][3] = bily_pesec
    board.grid[4][1] = cerny_strelec

    assert board.get_legal_moves(bily_pesec) == []
    legalni_tahy_krale = board.get_legal_moves(bily_kral)
    assert (6, 3) not in legalni_tahy_krale  # vlastni pesec blokuje
    assert (7, 3) in legalni_tahy_krale
    assert (7, 5) in legalni_tahy_krale


if __name__ == "_main_":
    test_basic_legal_moves()
    test_pin_and_check()
    print("Vsechny testy legalnich tahu a sachu uspesne prosly!")
