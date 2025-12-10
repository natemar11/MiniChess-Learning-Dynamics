import numpy as np
from dataclasses import dataclass
from typing import List, Tuple

Piece = str
Move = Tuple[Tuple[int, int], Tuple[int, int]]  #(row from, col from), (row to, col to)

BOARD_HEIGHT = 6
BOARD_WIDTH = 5

WHITE = 'w'
BLACK = 'b'

@dataclass
class MiniChess6x5:
    board: np.ndarray
    to_move: str = WHITE
    done: bool = False
    winner: str = None  

    @staticmethod
    def initial_board() -> np.ndarray:
        """
        Black: r b q k n / p p p p p
        Empty: . . . . .
        Empty: . . . . .
        White: P P P P P / R B Q K N
        """
        return np.array([
            ['r', 'b', 'q', 'k', 'n'],  
            ['p', 'p', 'p', 'p', 'p'],  
            ['.', '.', '.', '.', '.'],  
            ['.', '.', '.', '.', '.'],
            ['P', 'P', 'P', 'P', 'P'],  
            ['R', 'B', 'Q', 'K', 'N'],  
        ], dtype='<U1')

    @classmethod
    def new_game(cls) -> "MiniChess6x5":
        return cls(board=cls.initial_board(), to_move=WHITE, done=False, winner=None)

    def print_board(self):
        # top row printed first (Black on top)
        for r in range(BOARD_HEIGHT):
            print(f"{BOARD_HEIGHT - r} ", end="")
            for c in range(BOARD_WIDTH):
                print(self.board[r, c], end=" ")
            print()
        print("  a b c d e")
        print(f"Side to move: {'White' if self.to_move == WHITE else 'Black'}")

    def piece_color(self, piece: Piece) -> str | None:
        if piece == '.':
            return None
        return WHITE if piece.isupper() else BLACK

    def in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < BOARD_HEIGHT and 0 <= c < BOARD_WIDTH

    def generate_moves(self, side: str) -> List[Move]:
        moves: List[Move] = []
        for r in range(BOARD_HEIGHT):
            for c in range(BOARD_WIDTH):
                piece = self.board[r, c]
                if self.piece_color(piece) != side:
                    continue
                if piece.upper() == 'P':
                    moves.extend(self._pawn_moves(r, c, side))
                elif piece.upper() == 'R':
                    moves.extend(self._rook_moves(r, c, side))
                elif piece.upper() == 'B':
                    moves.extend(self._bishop_moves(r, c, side))
                elif piece.upper() == 'Q':
                    moves.extend(self._rook_moves(r, c, side))
                    moves.extend(self._bishop_moves(r, c, side))
                elif piece.upper() == 'N':
                    moves.extend(self._knight_moves(r, c, side))
                elif piece.upper() == 'K':
                    moves.extend(self._king_moves(r, c, side))
        return moves

    def _pawn_moves(self, r: int, c: int, side: str) -> List[Move]:
        moves = []
        direction = -1 if side == WHITE else 1  # white moves up (towards row 0)
        start_row = 4 - 1 if side == WHITE else 1  # unused (no 2-step), kept for clarity

        r1 = r + direction
        if self.in_bounds(r1, c) and self.board[r1, c] == '.':
            moves.append(((r, c), (r1, c)))
        # captures
        for dc in (-1, 1):
            r2, c2 = r + direction, c + dc
            if self.in_bounds(r2, c2) and self.board[r2, c2] != '.' \
               and self.piece_color(self.board[r2, c2]) != side:
                moves.append(((r, c), (r2, c2)))
        return moves

    def _ray_moves(self, r: int, c: int, side: str, directions) -> List[Move]:
        moves = []
        for dr, dc in directions:
            rr, cc = r + dr, c + dc
            while self.in_bounds(rr, cc):
                target = self.board[rr, cc]
                if target == '.':
                    moves.append(((r, c), (rr, cc)))
                else:
                    if self.piece_color(target) != side:
                        moves.append(((r, c), (rr, cc)))
                    break
                rr += dr
                cc += dc
        return moves

    def _rook_moves(self, r: int, c: int, side: str) -> List[Move]:
        dirs = [(1,0), (-1,0), (0,1), (0,-1)]
        return self._ray_moves(r, c, side, dirs)

    def _bishop_moves(self, r: int, c: int, side: str) -> List[Move]:
        dirs = [(1,1), (1,-1), (-1,1), (-1,-1)]
        return self._ray_moves(r, c, side, dirs)

    def _knight_moves(self, r: int, c: int, side: str) -> List[Move]:
        moves = []
        for dr, dc in [(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)]:
            rr, cc = r + dr, c + dc
            if not self.in_bounds(rr, cc):
                continue
            target = self.board[rr, cc]
            if target == '.' or self.piece_color(target) != side:
                moves.append(((r, c), (rr, cc)))
        return moves

    def _king_moves(self, r: int, c: int, side: str) -> List[Move]:
        moves = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                rr, cc = r + dr, c + dc
                if not self.in_bounds(rr, cc):
                    continue
                target = self.board[rr, cc]
                if target == '.' or self.piece_color(target) != side:
                    moves.append(((r, c), (rr, cc)))
        return moves

    def step(self, move: Move):

        if self.done:
            raise ValueError("Game is already finished")

        (r0, c0), (r1, c1) = move
        piece = self.board[r0, c0]
        target = self.board[r1, c1]

        if target.upper() == 'K':
            self.done = True
            self.winner = self.piece_color(piece)

        # move piece
        self.board[r0, c0] = '.'
        # pawn promotion
        if piece.upper() == 'P':
            if (self.to_move == WHITE and r1 == 0) or (self.to_move == BLACK and r1 == BOARD_HEIGHT-1):
                piece = 'Q' if self.to_move == WHITE else 'q'
        self.board[r1, c1] = piece

        # switch side
        self.to_move = WHITE if self.to_move == BLACK else BLACK
