"""
Pure tournament engine — no DB, no side effects.
All functions operate on lists of participant IDs (integers).
"""
import random


def create_round(players: list[int], shuffle: bool = False) -> dict:
    """
    Given a pool of players, return the matches for this round and an optional bye.
    Returns: { "matches": [(p1, p2), ...], "bye": int | None }
    """
    pool = list(players)
    if shuffle:
        random.shuffle(pool)

    bye = pool[-1] if len(pool) % 2 == 1 else None
    pairs = [(pool[i], pool[i+1]) for i in range(0, len(pool)-1, 2)]
    return {"matches": pairs, "bye": bye}


def resolve_round(matches: list[dict], bye: int | None) -> list[int]:
    """
    Given completed matches [{p1, p2, winner}, ...] and optional bye,
    return the pool for the next round: winners + bye (if any).
    """
    next_pool = [m["winner"] for m in matches]
    if bye is not None:
        next_pool.append(bye)
    return next_pool


def is_tournament_over(pool: list[int]) -> bool:
    return len(pool) <= 1


def get_winner(pool: list[int]) -> int | None:
    return pool[0] if len(pool) == 1 else None
