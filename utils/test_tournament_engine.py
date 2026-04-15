"""Unit tests for tournament_engine.py"""
from utils.tournament_engine import create_round, resolve_round, is_tournament_over, get_winner


def test_n2():
    r = create_round([1, 2])
    assert r["matches"] == [(1, 2)]
    assert r["bye"] is None
    pool = resolve_round([{"p1": 1, "p2": 2, "winner": 1}], r["bye"])
    assert pool == [1]
    assert is_tournament_over(pool)
    assert get_winner(pool) == 1


def test_n3():
    r = create_round([1, 2, 3])
    assert r["matches"] == [(1, 2)]
    assert r["bye"] == 3
    pool = resolve_round([{"p1": 1, "p2": 2, "winner": 2}], r["bye"])
    assert set(pool) == {2, 3}
    assert not is_tournament_over(pool)
    r2 = create_round(pool)
    assert len(r2["matches"]) == 1
    assert r2["bye"] is None
    pool2 = resolve_round([{"p1": 2, "p2": 3, "winner": 3}], r2["bye"])
    assert is_tournament_over(pool2)
    assert get_winner(pool2) == 3


def test_n4():
    r = create_round([1, 2, 3, 4])
    assert r["matches"] == [(1, 2), (3, 4)]
    assert r["bye"] is None
    pool = resolve_round([
        {"p1": 1, "p2": 2, "winner": 1},
        {"p1": 3, "p2": 4, "winner": 4},
    ], r["bye"])
    assert set(pool) == {1, 4}
    r2 = create_round(pool)
    assert len(r2["matches"]) == 1
    pool2 = resolve_round([{"p1": 1, "p2": 4, "winner": 4}], r2["bye"])
    assert get_winner(pool2) == 4


def test_n7():
    players = list(range(1, 8))  # [1..7]
    pool = players[:]

    # Round 1: 3 matches + 1 bye
    r1 = create_round(pool)
    assert len(r1["matches"]) == 3
    assert r1["bye"] == 7
    winners_r1 = [m[0] for m in r1["matches"]]  # pick p1 as winner each time
    pool = resolve_round([{"p1": a, "p2": b, "winner": a} for a, b in r1["matches"]], r1["bye"])
    assert len(pool) == 4  # 3 winners + 1 bye

    # Round 2: 2 matches, no bye
    r2 = create_round(pool)
    assert len(r2["matches"]) == 2
    assert r2["bye"] is None
    pool = resolve_round([{"p1": a, "p2": b, "winner": a} for a, b in r2["matches"]], r2["bye"])
    assert len(pool) == 2

    # Round 3: final
    r3 = create_round(pool)
    assert len(r3["matches"]) == 1
    pool = resolve_round([{"p1": a, "p2": b, "winner": a} for a, b in r3["matches"]], r3["bye"])
    assert is_tournament_over(pool)
    assert get_winner(pool) is not None


def test_n12():
    """12 players: R1=6 matches, R2=3 matches+bye, R3=2 matches, R4=final"""
    pool = list(range(1, 13))

    r1 = create_round(pool)
    assert len(r1["matches"]) == 6 and r1["bye"] is None
    pool = resolve_round([{"p1": a, "p2": b, "winner": a} for a, b in r1["matches"]], r1["bye"])
    assert len(pool) == 6

    r2 = create_round(pool)
    assert len(r2["matches"]) == 3 and r2["bye"] is None
    pool = resolve_round([{"p1": a, "p2": b, "winner": a} for a, b in r2["matches"]], r2["bye"])
    assert len(pool) == 3

    r3 = create_round(pool)
    assert len(r3["matches"]) == 1 and r3["bye"] is not None
    pool = resolve_round([{"p1": a, "p2": b, "winner": a} for a, b in r3["matches"]], r3["bye"])
    assert len(pool) == 2

    r4 = create_round(pool)
    assert len(r4["matches"]) == 1 and r4["bye"] is None
    pool = resolve_round([{"p1": a, "p2": b, "winner": a} for a, b in r4["matches"]], r4["bye"])
    assert is_tournament_over(pool)


if __name__ == "__main__":
    test_n2();   print("n=2 OK")
    test_n3();   print("n=3 OK")
    test_n4();   print("n=4 OK")
    test_n7();   print("n=7 OK")
    test_n12();  print("n=12 OK")
    print("All tests passed.")
