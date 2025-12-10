import numpy as np
from typing import Callable, List, Tuple
from sixbyfivechess import MiniChess6x5, WHITE, BLACK
from chess_eval import evaluate_board

Move = Tuple[Tuple[int, int], Tuple[int, int]]

Policy = Callable[[MiniChess6x5, str], Move | None]

def random_policy(env: MiniChess6x5, side: str) -> Move | None:
    moves: List[Move] = env.generate_moves(side)
    if not moves:
        return None
    idx = np.random.randint(len(moves))
    return moves[idx]


def greedy_material_policy(env: MiniChess6x5, side: str) -> Move | None:
    moves: List[Move] = env.generate_moves(side)
    if not moves:
        return None

    best_move: Move | None = None
    if side == WHITE:
        best_score = -1e9
    else:
        best_score = 1e9

    for move in moves:
        env_copy = MiniChess6x5(
            board=env.board.copy(),
            to_move=env.to_move,
            done=env.done,
            winner=env.winner
        )
        env_copy.step(move)
        score = evaluate_board(env_copy)

        if side == WHITE:
            if score > best_score:
                best_score = score
                best_move = move
        else:  # Black wants to minimize White's eval
            if score < best_score:
                best_score = score
                best_move = move

    #if something went wrong, just play random
    return best_move if best_move is not None else random_policy(env, side)

def epsilon_policy(base_policy: Policy, epsilon: float) -> Policy:
    """
    With probability epsilon, play a uniformly random legal move; otherwise use base_policy.
    Business logic: encourages exploration at the move level while retaining base behavior.
    Edge cases: no legal moves -> None; base_policy returns None -> fall back to random if possible.
    """
    def wrapped(env: MiniChess6x5, side: str) -> Move | None:
        try:
            moves: List[Move] = env.generate_moves(side)
            if not moves:
                return None
            if np.random.random() < epsilon:
                idx = np.random.randint(len(moves))
                return moves[idx]
            chosen = base_policy(env, side)
            if chosen is None:
                idx = np.random.randint(len(moves))
                return moves[idx]
            return chosen
        except Exception:
            # attempt random legal move, else None
            moves: List[Move] = env.generate_moves(side)
            if moves:
                idx = np.random.randint(len(moves))
                return moves[idx]
            return None
    return wrapped