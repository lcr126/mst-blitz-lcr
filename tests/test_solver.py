"""Tests for the MST Blitz solver (main.py).

Checks the public examples (when the kit is present), edge cases,
random graphs against an independent Prim reference, determinism,
and timing on large inputs. Run from the repo root:

    python3 tests/test_solver.py
"""

import heapq
import os
import random
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from main import solve  # noqa: E402

KIT = "/tmp/mst-kit/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-kit"


def ref_prim(n, edges):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        if u == v:
            continue
        adj[u].append((w, v))
        adj[v].append((w, u))
    if n == 1:
        return 0
    seen = [False] * n
    seen[0] = True
    heap = [(w, 0, v) for w, v in adj[0]]
    heapq.heapify(heap)
    total = 0
    count = 1
    while heap and count < n:
        w, _, v = heapq.heappop(heap)
        if seen[v]:
            continue
        seen[v] = True
        total += w
        count += 1
        for w2, to in adj[v]:
            if not seen[to]:
                heapq.heappush(heap, (w2, v, to))
    return total if count == n else -1


def to_bytes(n, edges):
    lines = ["%d %d" % (n, len(edges))]
    lines += ["%d %d %d" % (u, v, w) for u, v, w in edges]
    return ("\n".join(lines) + "\n").encode()


def run_main(input_bytes):
    os.makedirs("/input", exist_ok=True)
    os.makedirs("/output", exist_ok=True)
    for name in os.listdir("/input"):
        os.remove(os.path.join("/input", name))
    for name in os.listdir("/output"):
        os.remove(os.path.join("/output", name))
    with open("/input/t.in", "wb") as f:
        f.write(input_bytes)
    result = subprocess.run(
        [sys.executable, os.path.join(ROOT, "main.py")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    with open("/output/t.out", "rb") as f:
        return f.read()


def test_examples():
    if not os.path.isdir(KIT):
        print("skip examples: kit not present")
        return
    cases = [
        "ex1-brief",
        "ex2-brief",
        "ex3-brief",
        "ex4-one-vertex",
        "ex5-edges",
        "ex6-no-edges",
        "p1-practice",
    ]
    for case in cases:
        with open(os.path.join(KIT, "examples/input", case + ".in"), "rb") as f:
            data = f.read()
        with open(os.path.join(KIT, "examples/reference", case + ".out")) as f:
            expected = f.read().strip()
        got = solve(data)
        assert str(got) == expected, (case, got, expected)
        assert run_main(data).decode().strip() == expected, case
    print("examples: 7/7 pass")


def test_edge_cases():
    cases = [
        (1, [], 0),
        (2, [], -1),
        (3, [(0, 0, 5), (1, 1, 0), (2, 2, 7)], -1),
        (5, [(0, 1, 0), (1, 2, 0), (2, 3, 0), (3, 4, 0), (0, 4, 0)], 0),
        (3, [(0, 1, 2**62 - 1), (1, 2, 2**62 - 1), (0, 2, 2**62 - 1)],
         2 * (2**62 - 1)),
        (8, [(i, i + 1, 1) for i in range(6)], -1),
    ]
    for n, edges, expected in cases:
        assert solve(to_bytes(n, edges)) == expected, (n, edges)
    print("edge cases: pass")


def test_random():
    random.seed(12345)
    for _ in range(3000):
        n = random.randint(1, 14)
        m = random.randint(0, 40)
        edges = []
        for _ in range(m):
            u = random.randrange(n)
            v = random.randrange(n)
            w = random.choice(
                [0, 1, 2, 3, random.randint(0, 2**62 - 1), 2**62 - 1]
            )
            edges.append((u, v, w))
        assert solve(to_bytes(n, edges)) == ref_prim(n, edges), (n, edges)
    print("random: 3000 graphs match Prim reference")


def test_determinism():
    data = open(
        os.path.join(KIT, "examples/input/p1-practice.in"), "rb"
    ).read()
    assert run_main(data) == run_main(data)
    print("determinism: pass")


def test_timing():
    random.seed(999)
    n, m = 50000, 100000
    lines = ["%d %d" % (n, m)]
    for _ in range(m):
        lines.append(
            "%d %d %d"
            % (
                random.randrange(n),
                random.randrange(n),
                random.randint(0, 2**62 - 1),
            )
        )
    data = ("\n".join(lines) + "\n").encode()
    start = time.perf_counter()
    solve(data)
    elapsed = time.perf_counter() - start
    print("timing: 50k vertices / 100k edges in %.3fs" % elapsed)
    assert elapsed < 1.0, elapsed


if __name__ == "__main__":
    test_examples()
    test_edge_cases()
    test_random()
    test_determinism()
    test_timing()
    print("ALL TESTS PASS")
