import copy
from core.pieces import Pawn, Rook, Knight, Bishop, Queen, King

class Board:
    def __init__(self):
        self.grid = [[None for _ in range(8)] for _ in range(8)]
        self.en_passant_target = None
        self.setup_pieces()

    def setup_pieces(self):
        poradi = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
        
        for col in range(8):
            self.grid[0][col] = poradi[col]('b', 0, col)
            self.grid[1][col] = Pawn('b', 1, col)
            self.grid[6][col] = Pawn('w', 6, col)
            self.grid[7][col] = poradi[col]('w', 7, col)

    def get_piece(self, row, col):
        if 0 <= row < 8 and 0 <= col < 8:
            return self.grid[row][col]
        return None

    def is_square_attacked(self, row, col, attacker_color):
        for r in range(8):
            for c in range(8):
                piece = self.grid[r][c]
                if piece is not None and piece.barva == attacker_color:
                    if isinstance(piece, King):
                        if abs(piece.row - row) <= 1 and abs(piece.col - col) <= 1:
                            return True
                    else:
                        if (row, col) in piece.moves(self):
                            return True
        return False

    def is_in_check(self, barva):
        king_pos = None
        for r in range(8):
            for c in range(8):
                piece = self.grid[r][c]
                if isinstance(piece, King) and piece.barva == barva:
                    king_pos = (r, c)
                    break
            if king_pos:
                break
                
        if not king_pos:
            return False
            
        souper = 'b' if barva == 'w' else 'w'
        return self.is_square_attacked(king_pos[0], king_pos[1], souper)

    def get_legal_moves(self, piece):
        if piece is None:
            return []
            
        pseudolegal_moves = piece.moves(self)
        legal_moves = []
        
        for nova_row, nova_col in pseudolegal_moves:
            temp_board = copy.deepcopy(self)
            temp_piece = temp_board.get_piece(piece.row, piece.col)
            temp_board.move_piece(temp_piece, nova_row, nova_col)
            
            if not temp_board.is_in_check(piece.barva):
                legal_moves.append((nova_row, nova_col))
                
        return legal_moves

    def move_piece(self, piece, nova_row, nova_col, promotion_choice=Queen):
        start_row, start_col = piece.row, piece.col
        
        if isinstance(piece, Pawn) and (nova_row, nova_col) == self.en_passant_target:
            self.grid[start_row][nova_col] = None

        if isinstance(piece, Pawn) and abs(nova_row - start_row) == 2:
            self.en_passant_target = ((start_row + nova_row) // 2, start_col)
        else:
            self.en_passant_target = None

        if isinstance(piece, King) and abs(nova_col - start_col) == 2:
            if nova_col == 6:
                rook = self.grid[start_row][7]
                self.grid[start_row][5] = rook
                self.grid[start_row][7] = None
                rook.col = 5
                rook.has_moved = True
            elif nova_col == 2:
                rook = self.grid[start_row][0]
                self.grid[start_row][3] = rook
                self.grid[start_row][0] = None
                rook.col = 3
                rook.has_moved = True

        self.grid[nova_row][nova_col] = piece
        self.grid[start_row][start_col] = None
        piece.row = nova_row
        piece.col = nova_col
        piece.has_moved = True

        if isinstance(piece, Pawn) and (nova_row == 0 or nova_row == 7):
            self.grid[nova_row][nova_col] = promotion_choice(piece.barva, nova_row, nova_col)

    def is_checkmate(self, barva):
        if not self.is_in_check(barva):
            return False
        return not self.has_any_legal_moves(barva)

    def is_stalemate(self, barva):
        if self.is_in_check(barva):
            return False
        return not self.has_any_legal_moves(barva)

    def has_any_legal_moves(self, barva):
        for r in range(8):
            for c in range(8):
                piece = self.grid[r][c]
                if piece is not None and piece.barva == barva:
                    if len(self.get_legal_moves(piece)) > 0:
                        return True
        return False