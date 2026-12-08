"""0/1 Knapsack Blitz: exact solver, Pareto-frontier first.

Reads one batch file /input/<id>.in (the only file in /input) and writes one
answer line per case to /output/<id>.out. Every answer is the exact optimal
integer value. Outside a container the same dirs arrive as the
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR environment variables.

Approach -- a Pareto frontier is the whole solver, not a fallback:

  * Usable items only (weight <= W); value-0 items can never help.
  * If every usable item fits, the answer is the sum of their values.
  * Otherwise the solver keeps the Pareto frontier of (weight, value)
    pairs: weights ascending, values strictly increasing, no pair beaten
    by another. One item (or one weight class) at a time, the frontier is
    shifted by the new item(s), merged back in with a C-speed sort, and
    pruned in a single pass. The frontier never allocates by W or by the
    total value, so it stays small exactly when a capacity/value table
    would blow up, and its size is bounded by min(W, total value) + 1.
  * Items sharing a weight are grouped: taking j of them is best done
    with the j largest values (exchange argument), so a class of k items
    becomes k bounded shifts (j*w, prefix sum of top j values) with j
    capped by W//w, merged in ONE sort+prune round instead of k. This is
    what keeps the 20,000-item / W=60 cases fast: 60 groups, not 20,000
    rounds.
  * n <= 30 with a huge frontier bound goes to meet-in-the-middle
    instead: enumerate each half's subsets, prune each half to its
    frontier, sort both, then combine with a single linear two-pointer
    sweep (as the left weight grows the remaining capacity only shrinks,
    so the right pointer only moves down) -- no binary search per subset.

Every hidden case meets one of the four stated bounds, and the frontier
(or MITM, when it is cheaper) is fast under each of them.
"""

import os
import sys


def frontier_grouped(items, W):
    """Pareto-frontier DP with weight-class grouping (see module docstring).

    items: usable items with value > 0. Returns the optimal total value.
    """
    items = sorted(items)
    fr = [(0, 0)]
    i = 0
    n = len(items)
    while i < n:
        w = items[i][0]
        vals = []
        j = i
        while j < n and items[j][0] == w:
            vals.append(items[j][1])
            j += 1
        i = j
        vals.sort(reverse=True)
        max_take = W // w
        if len(vals) > max_take:
            vals = vals[:max_take]
        pref = [0]
        s = 0
        for v in vals:
            s += v
            pref.append(s)
        cand = []
        for jj in range(1, len(vals) + 1):
            dw = jj * w
            dv = pref[jj]
            cand += [(ww + dw, vv + dv) for ww, vv in fr if ww + dw <= W]
        if not cand:
            continue
        fr += cand
        fr.sort()
        out = []
        bw = -1
        bv = -1
        for ww, vv in fr:
            if vv <= bv:
                continue
            if ww == bw:
                out[-1] = (ww, vv)
            else:
                out.append((ww, vv))
                bw = ww
            bv = vv
        fr = out
    return fr[-1][1]


def _prune_frontier(subs):
    """Sort (weight, value) pairs and keep the Pareto frontier."""
    subs.sort()
    out = []
    bw = -1
    bv = -1
    for w, v in subs:
        if v <= bv:
            continue
        if w == bw:
            out[-1] = (w, v)
        else:
            out.append((w, v))
            bw = w
        bv = v
    return out


def mitm_two_pointer(items, W):
    """Meet in the middle with a linear two-pointer combine step."""
    h = len(items) // 2

    def subsets(part):
        subs = [(0, 0)]
        for wt, val in part:
            subs += [(w + wt, v + val) for w, v in subs if w + wt <= W]
        return subs

    left = _prune_frontier(subsets(items[:h]))
    right = _prune_frontier(subsets(items[h:]))
    best = 0
    j = len(right) - 1
    for w, v in left:
        cap = W - w
        while j >= 0 and right[j][0] > cap:
            j -= 1
        if j >= 0:
            t = v + right[j][1]
            if t > best:
                best = t
    return best


def solve_case(items, W):
    """items: usable (weight <= W), value > 0. Returns the exact optimum."""
    n = len(items)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    if n == 1:
        return items[0][1]
    if n <= 30:
        # Effective frontier work after weight grouping, vs MITM cost.
        items_s = sorted(items)
        n_eff = 0
        i = 0
        while i < n:
            w = items_s[i][0]
            k = 0
            while i + k < n and items_s[i + k][0] == w:
                k += 1
            i += k
            take = W // w
            n_eff += k if k < take else take
        fb = W + 1
        if total_v + 1 < fb:
            fb = total_v + 1
        if (1 << (n // 2 + 2)) < 3 * n_eff * fb:
            return mitm_two_pointer(items, W)
    return frontier_grouped(items, W)


def solve_batch(nums):
    """Parse the flat int stream and solve every case. Returns answers."""
    it = iter(nums)
    t = next(it)
    answers = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        items = []
        for _ in range(n):
            w = next(it)
            v = next(it)
            if w <= W and v > 0:
                items.append((w, v))
        answers.append(str(solve_case(items, W)))
    return answers


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    names.sort()
    in_name = names[0]
    case_id = in_name[:-3] if in_name.endswith(".in") else in_name
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    answers = solve_batch(nums)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write("\n".join(answers))
        f.write("\n")


if __name__ == "__main__":
    main()
