"""Minimum spanning tree solver (Kruskal + union-find).

Contract: for each test, the graph is the only file in /input, named
<id>.in; the answer is written to /output/<id>.out as a single line:
the exact total weight of a minimum spanning tree, or -1 when the
graph is not connected. A one-vertex graph is connected; its answer
is 0.

Input format: first line n m, then m lines "u v w" (0-based vertices,
0 <= w < 2**62). Loops and repeated edges may occur; equal weights are
common. Weights and the total are exact integers (the total can pass
2**63), so everything is kept as Python ints, never floats.
"""

import os

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    if n <= 1:
        return 0
    m = nums[1] if len(nums) > 1 else 0
    k = (len(nums) - 2) // 3
    if k > m:
        k = m
    if k <= 0:
        return -1
    # Edges as (weight, u, v) triples, built straight from the flat
    # token list so the sort orders by weight.
    base = 2
    edges = list(
        zip(nums[base + 2::3], nums[base::3], nums[base + 1::3])
    )[:k]
    edges.sort()

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for w, u, v in edges:
        if u == v:
            continue
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += w
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def main():
    # Sorted so the choice is deterministic if /input ever holds more
    # than the one case file the contract promises.
    names = sorted(nm for nm in os.listdir(INPUT_DIR) if nm.endswith(".in"))
    in_name = names[0]
    case_id = in_name[:-3]
    with open(os.path.join(INPUT_DIR, in_name), "rb") as f:
        data = f.read()
    answer = solve(data)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(
        os.path.join(OUTPUT_DIR, case_id + ".out"), "w", encoding="ascii"
    ) as f:
        f.write(str(answer))
        f.write("\n")


if __name__ == "__main__":
    main()
