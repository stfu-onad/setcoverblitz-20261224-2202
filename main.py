import os
import sys


def solve_one(u, masks_in):
    full = (1 << u) - 1
    uniq = list({m for m in masks_in if m})
    union = 0
    for m in uniq:
        union |= m
    if union != full:
        return -1
    if full in uniq:
        return 1
    # Drop dominated sets: a set contained in another is never needed.
    uniq.sort(key=int.bit_count, reverse=True)
    kept = []
    for m in uniq:
        for k in kept:
            if m & ~k == 0:
                break
        else:
            kept.append(m)
    masks = tuple(kept)
    mcount = len(masks)
    sizes = [m.bit_count() for m in masks]
    max_size = sizes[0]

    elem_sets = [[] for _ in range(u)]
    for i, m in enumerate(masks):
        mm = m
        while mm:
            b = mm & -mm
            elem_sets[b.bit_length() - 1].append(i)
            mm ^= b
    conflict = [0] * u
    for e in range(u):
        c = 0
        for i in elem_sets[e]:
            c |= masks[i]
        conflict[e] = c
    # Packing order: elements whose conflict set is smallest first.
    pack = tuple(
        (1 << e, conflict[e])
        for e in sorted(range(u), key=lambda e: conflict[e].bit_count())
    )
    # Branch order: fewest covering sets first, then largest conflict.
    deg = tuple(
        (1 << e, e)
        for e in sorted(
            range(u),
            key=lambda e: (len(elem_sets[e]), -conflict[e].bit_count()),
        )
    )

    def greedy_ub(seed):
        uncovered = full
        chosen = []
        gains = sizes[:]
        scores = [s * 4096 for s in sizes]
        state = seed
        if seed:
            for i in range(mcount):
                state = (
                    state * 6364136223846793005 + 1442695040888963407
                ) & 0xFFFFFFFFFFFFFFFF
                scores[i] += (state >> 33) & 4095
        while uncovered:
            best_i = scores.index(max(scores))
            chosen.append(best_i)
            newly = masks[best_i] & uncovered
            uncovered &= ~masks[best_i]
            mm = newly
            while mm:
                b = mm & -mm
                for i in elem_sets[b.bit_length() - 1]:
                    gains[i] -= 1
                    scores[i] -= 4096
                mm ^= b
        # Remove redundant sets, last chosen first.
        cover_count = [0] * u
        for i in chosen:
            mm = masks[i]
            while mm:
                b = mm & -mm
                cover_count[b.bit_length() - 1] += 1
                mm ^= b
        kept_n = len(chosen)
        for i in reversed(chosen):
            mm = masks[i]
            redundant = True
            while mm:
                b = mm & -mm
                if cover_count[b.bit_length() - 1] < 2:
                    redundant = False
                    break
                mm ^= b
            if redundant:
                kept_n -= 1
                mm = masks[i]
                while mm:
                    b = mm & -mm
                    cover_count[b.bit_length() - 1] -= 1
                    mm ^= b
        return kept_n

    ub = greedy_ub(0)
    # Root lower bound: packing, ceiling, and largest-sizes counting.
    avail = full
    lb = 0
    for bit, conf in pack:
        if avail & bit:
            lb += 1
            avail &= ~conf
            if not avail:
                break
    ceil_lb = -(-u // max_size)
    if ceil_lb > lb:
        lb = ceil_lb
    acc = 0
    for i, s in enumerate(sizes):
        acc += s
        if acc >= u:
            if i + 1 > lb:
                lb = i + 1
            break
    if ub == lb:
        return ub
    for seed in range(1, 7):
        g = greedy_ub(seed * 0x9E3779B97F4A7C15)
        if g < ub:
            ub = g
            if ub == lb:
                return ub

    failed = {}

    def can(uncovered, k):
        if not uncovered:
            return True
        if k <= 0:
            return False
        prev = failed.get(uncovered)
        if prev is not None and prev >= k:
            return False
        pc = uncovered.bit_count()
        if k == 1:
            for m in masks:
                if uncovered & ~m == 0:
                    return True
            failed[uncovered] = k
            return False
        if -(-pc // max_size) > k:
            failed[uncovered] = k
            return False
        # Packing bound: pairwise-incompatible elements need distinct sets.
        avail = uncovered
        cnt = 0
        for bit, conf in pack:
            if avail & bit:
                cnt += 1
                if cnt > k:
                    break
                avail &= ~conf
                if not avail:
                    break
        if cnt > k:
            failed[uncovered] = k
            return False
        # Counting bound: the k largest gains must reach pc.
        gains = [(m & uncovered).bit_count() for m in masks]
        gains.sort(reverse=True)
        if sum(gains[:k]) < pc:
            failed[uncovered] = k
            return False
        # Branch on the uncovered element covered by fewest sets.
        best_e = -1
        for bit, e in deg:
            if uncovered & bit:
                best_e = e
                break
        scored = []
        for i in elem_sets[best_e]:
            r = masks[i] & uncovered
            scored.append((-r.bit_count(), r))
        scored.sort()
        tried = []
        for _, r in scored:
            dominated = False
            for t in tried:
                if r & ~t == 0:
                    dominated = True
                    break
            if dominated:
                continue
            tried.append(r)
            if can(uncovered & ~r, k - 1):
                return True
        if prev is None or k > prev:
            failed[uncovered] = k
        return False

    for k in range(lb, ub):
        if can(full, k):
            return k
    return ub


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        u = nums[pos]
        m = nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(m):
            k = nums[pos]
            pos += 1
            mask = 0
            for _ in range(k):
                mask |= 1 << nums[pos]
                pos += 1
            masks.append(mask)
        out.append(str(solve_one(u, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    if os.path.isdir(in_dir):
        names = os.listdir(in_dir)
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as f:
                data = f.read()
            result = solve(data)
            out_name = (
                name.rsplit(".", 1)[0] + ".out" if "." in name else name + ".out"
            )
            out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, out_name), "wb") as f:
                f.write(result)
            return
    data = sys.stdin.buffer.read()
    sys.stdout.buffer.write(solve(data))


if __name__ == "__main__":
    main()
