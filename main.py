"""Futoshiki Blitz solver.

Bitmask domains per cell, queue-driven propagation (a singleton leaves its
row and column; every inequality trims the smaller cell below the larger
cell's maximum and the larger cell above the smaller cell's minimum, so
bounds travel through empty cells; a value with only one home left in a row
or column is placed there), then MRV branching.
"""
import os
import sys

# POPCOUNT[m] for m in 0..255 (domains never exceed 8 bits).
POPCOUNT = [bin(i).count("1") for i in range(256)]


def solve_one(n, givens, ineqs):
    """givens: list of n*n ints (0 empty). ineqs: list of (small, big) cell
    indices meaning value[small] < value[big]. Returns list of n*n values."""
    nn = n * n
    full = (1 << n) - 1
    peers = []
    for i in range(nn):
        r, c = divmod(i, n)
        ps = [r * n + cc for cc in range(n) if cc != c]
        ps += [rr * n + c for rr in range(n) if rr != r]
        peers.append(tuple(ps))
    greater = [[] for _ in range(nn)]  # cells that must exceed i
    smaller = [[] for _ in range(nn)]  # cells that must be below i
    for a, b in ineqs:
        greater[a].append(b)
        smaller[b].append(a)
    greater = [tuple(x) for x in greater]
    smaller = [tuple(x) for x in smaller]
    units = [tuple(r * n + c for c in range(n)) for r in range(n)]
    units += [tuple(r * n + c for r in range(n)) for c in range(n)]

    def drain(dom, queue):
        """Queue propagation: singletons leave their row/column and every
        inequality pushes its bound through the changed cell. Shrinks
        domains in place; False on contradiction."""
        inq = bytearray(nn)
        for i in queue:
            inq[i] = 1
        while queue:
            i = queue.pop()
            inq[i] = 0
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:  # singleton: value leaves row and column
                nd_bit = ~d
                for p in peers[i]:
                    pd = dom[p]
                    if pd & d:
                        pd &= nd_bit
                        if pd == 0:
                            return False
                        dom[p] = pd
                        if not inq[p]:
                            inq[p] = 1
                            queue.append(p)
            # Inequality bounds through this (possibly empty) cell.
            lo = (d & -d).bit_length() - 1  # smallest possible value index
            hi = d.bit_length() - 1         # largest possible value index
            if greater[i]:
                keep = full ^ ((1 << (lo + 1)) - 1)  # values > lo
                for j in greater[i]:
                    jd = dom[j]
                    nj = jd & keep
                    if nj != jd:
                        if nj == 0:
                            return False
                        dom[j] = nj
                        if not inq[j]:
                            inq[j] = 1
                            queue.append(j)
            if smaller[i]:
                keep = (1 << hi) - 1  # values < hi
                for j in smaller[i]:
                    jd = dom[j]
                    nj = jd & keep
                    if nj != jd:
                        if nj == 0:
                            return False
                        dom[j] = nj
                        if not inq[j]:
                            inq[j] = 1
                            queue.append(j)
        return True

    def propagate(dom, queue):
        """Drain the queue, then place hidden singles (a value with one
        home left in a row or column); repeat while either shrinks a
        domain. False on contradiction."""
        while True:
            if not drain(dom, queue):
                return False
            queue = []
            for unit in units:
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False  # some value has no home in this unit
                singles = once & ~twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                queue.append(i)
                            break
            if not queue:
                return True

    def search(dom):
        # MRV: branch on the undecided cell with fewest candidates.
        best = -1
        best_size = 99
        for i, d in enumerate(dom):
            s = POPCOUNT[d]
            if 1 < s < best_size:
                best_size = s
                best = i
                if s == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best]):
                got = search(nd)
                if got is not None:
                    return got
        return None

    dom = [full] * nn
    queue = list(range(nn))
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
    if not propagate(dom, queue):
        return [0] * nn
    sol = search(dom)
    return [d.bit_length() for d in sol]


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        givens = nums[pos:pos + nn]
        pos += nn
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, givens, ineqs)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = []
    try:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    except OSError:
        names = []
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            result = solve_batch(data)
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
                fh.write(result)
    else:
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
