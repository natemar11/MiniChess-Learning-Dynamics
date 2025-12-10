from sixbyfivechess import MiniChess6x5, WHITE, BLACK
from policies import Policy
import numpy as np
from typing import List

def play_game(
    env: MiniChess6x5,
    policy_white: Policy,
    policy_black: Policy,
    max_plies: int = 80
) -> int:
    for ply in range(max_plies):
        side = env.to_move
        moves = env.generate_moves(side)

        if not moves:
            # side to move has no moves is a loss
            env.done = True
            env.winner = WHITE if side == BLACK else BLACK
            break

        if side == WHITE:
            move = policy_white(env, WHITE)
        else:
            move = policy_black(env, BLACK)

        if move is None:
            # policy failed to pick a move while moves exist is a loss
            env.done = True
            env.winner = WHITE if side == BLACK else BLACK
            break

        env.step(move)

        if env.done:
            break

    # Convert final outcome to payoff
    if not env.done:
        return 0  # draw 
    if env.winner == WHITE:
        return 1
    if env.winner == BLACK:
        return -1
    return 0

def estimate_payoff_matrix(
    policies_row: List[Policy],
    policies_col: List[Policy],
    num_episodes: int = 50,
    max_plies: int = 80,
    seed: int | None = None,
):
    if seed is not None:
        np.random.seed(seed)

    n_row = len(policies_row)
    n_col = len(policies_col)
    A = np.zeros((n_row, n_col))
    B = np.zeros((n_row, n_col))

    for i, pw in enumerate(policies_row):
        for j, pb in enumerate(policies_col):
            total = 0.0
            for _ in range(num_episodes):
                env = MiniChess6x5.new_game()
                result = play_game(env, pw, pb, max_plies=max_plies)
                total += result
            avg_payoff = total / num_episodes  # White's expected payoff
            A[i, j] = avg_payoff
            B[i, j] = -avg_payoff

    return A, B