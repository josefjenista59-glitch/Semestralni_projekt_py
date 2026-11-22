class Piece:
    def __init__(self, barva, row, col):
        self.barva = barva
        self.row = row
        self.col = col
        self.has_moved = False

    def moves(self, board):
        return []


class Knight(Piece):
    def moves(self, board):
        legal_moves = []
        
        mozne_posuny = [
            (-2, -1), (-2, 1),
            (-1, -2), (-1, 2),
            (1, -2),  (1, 2),
            (2, -1),  (2, 1)
        ]
        
        for row, column in mozne_posuny:
            nova_row = self.row + row
            nova_col = self.col + column
            
            if 0 <= nova_row < 8 and 0 <= nova_col < 8:
                cil = board.grid[nova_row][nova_col]
                
                if cil is None or cil.barva != self.barva:
                    legal_moves.append((nova_row, nova_col))
                    
        return legal_moves


class King(Piece):
    def moves(self, board):
        legal_moves = []
        mozne_posuny = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]
        
        for row, column in mozne_posuny:
            nova_row = self.row + row
            nova_col = self.col + column
            
            if 0 <= nova_row < 8 and 0 <= nova_col < 8:
                cil = board.grid[nova_row][nova_col]
                
                if cil is None or cil.barva != self.barva:
                    legal_moves.append((nova_row, nova_col))
                    
        if not self.has_moved and not board.is_in_check(self.barva):
            souper = 'b' if self.barva == 'w' else 'w'
            
            vez_prava = board.grid[self.row][7]
            if isinstance(vez_prava, Rook) and not vez_prava.has_moved:
                if board.grid[self.row][5] is None and board.grid[self.row][6] is None:
                    if (not board.is_square_attacked(self.row, 5, souper) and 
                        not board.is_square_attacked(self.row, 6, souper)):
                        legal_moves.append((self.row, 6))
                        
            vez_leva = board.grid[self.row][0]
            if isinstance(vez_leva, Rook) and not vez_leva.has_moved:
                if (board.grid[self.row][1] is None and 
                    board.grid[self.row][2] is None and 
                    board.grid[self.row][3] is None):
                    if (not board.is_square_attacked(self.row, 2, souper) and 
                        not board.is_square_attacked(self.row, 3, souper)):
                        legal_moves.append((self.row, 2))
                        
        return legal_moves


class Queen(Piece):
    def moves(self, board):
        legal_moves = []
        
        smery = [
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (-1, 1), (1, -1), (1, 1)
        ]
        
        for row, column in smery:
            nova_row = self.row + row
            nova_col = self.col + column
            
            while 0 <= nova_row < 8 and 0 <= nova_col < 8:
                cil = board.grid[nova_row][nova_col]
                
                if cil is None:
                    legal_moves.append((nova_row, nova_col))
                elif cil.barva != self.barva:
                    legal_moves.append((nova_row, nova_col))
                    break
                else:
                    break
                    
                nova_row += row
                nova_col += column
                
        return legal_moves


class Rook(Piece):
    def moves(self, board):
        legal_moves = []
        
        smery = [
            (-1, 0), (1, 0), (0, -1), (0, 1)
        ]
        
        for row, column in smery:
            nova_row = self.row + row
            nova_col = self.col + column
        
            while 0 <= nova_row < 8 and 0 <= nova_col < 8:
                cil = board.grid[nova_row][nova_col]
                
                if cil is None:
                    legal_moves.append((nova_row, nova_col))
                elif cil.barva != self.barva:
                    legal_moves.append((nova_row, nova_col))
                    break
                else:
                    break
                    
                nova_row += row
                nova_col += column
                
        return legal_moves


class Bishop(Piece):
    def moves(self, board):
        legal_moves = []
        
        smery = [
            (-1, -1), (-1, 1), (1, -1), (1, 1)
        ]
        
        for row, column in smery:
            nova_row = self.row + row
            nova_col = self.col + column

            while 0 <= nova_row < 8 and 0 <= nova_col < 8:
                cil = board.grid[nova_row][nova_col]
                
                if cil is None:
                    legal_moves.append((nova_row, nova_col))
                elif cil.barva != self.barva:
                    legal_moves.append((nova_row, nova_col))
                    break
                else:
                    break
                    
                nova_row += row
                nova_col += column
                
        return legal_moves


class Pawn(Piece):
    def moves(self, board):
        legal_moves = []
        
        smer = -1 if self.barva == 'w' else 1
        
        nova_row = self.row + smer
        
        if 0 <= nova_row < 8:
            if board.grid[nova_row][self.col] is None:
                legal_moves.append((nova_row, self.col))
                
                if not self.has_moved:
                    dvojita_row = self.row + 2 * smer
                    if (0 <= dvojita_row < 8 
                            and board.grid[nova_row][self.col] is None 
                            and board.grid[dvojita_row][self.col] is None):
                        legal_moves.append((dvojita_row, self.col))
                        
            for column in [-1, 1]:
                nova_col = self.col + column
                if 0 <= nova_col < 8:
                    cil = board.grid[nova_row][nova_col]
                    if cil is not None and cil.barva != self.barva:
                        legal_moves.append((nova_row, nova_col))
                    elif board.en_passant_target == (nova_row, nova_col):
                        legal_moves.append((nova_row, nova_col))
                        
        return legal_moves