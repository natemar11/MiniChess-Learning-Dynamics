from sixbyfivechess import BOARD_HEIGHT, BOARD_WIDTH

PIECE_VALUE = {
    'P': 1, 'N': 3, 'B': 3.2, 'R': 5, 'Q': 9, 'K': 0,
    'p': -1, 'n': -3, 'b': -3.2, 'r': -5, 'q': -9, 'k': 0,
    '.': 0
}

def evaluate_board(env) -> float:
    """
    Evaluate from White's perspective.
    Combines:
      - Material
      - Development
      - Piece mobility
    """
    board = env.board
    score = 0.0

    # material
    for r in range(BOARD_HEIGHT):
        for c in range(BOARD_WIDTH):
            piece = board[r, c]
            score += PIECE_VALUE.get(piece, 0)

    # Development
    for r in range(BOARD_HEIGHT):
        for c in range(BOARD_WIDTH):
            piece = board[r, c]

            # White development
            if piece in ('N','B','Q','R'):
                score += (BOARD_HEIGHT - 1 - r) * 0.05

            # Black development
            if piece in ('n','b','q','r'):
                score -= (r) * 0.05  

    # Mobility
    white_moves = env.generate_moves('w')
    black_moves = env.generate_moves('b')

    score += 0.02 * len(white_moves)
    score -= 0.02 * len(black_moves)

    return score

