"""教学构造：只核算报告第 3 节的公式；不是官方实现，不调用模型。"""
from fractions import Fraction as F
import json


def score(rows, total=6, penalty_weight=F(1, 20)):
    points = sorted({(n, a) for n, a, _ in rows})
    frontier = [
        (n, a) for n, a in points
        if not any(n2 <= n and a2 >= a and (n2 < n or a2 > a)
                   for n2, a2 in points)
    ]
    area, previous = F(0), F(0)
    for n, attainment in frontier:
        area += (attainment - previous) * F(total - n, total)
        previous = attainment
    parallel = sum((F(k, n) if n else F(0)) for n, _, k in rows) / len(rows)
    return {"frontier": [[n, float(a)] for n, a in frontier],
            "normalized_hypervolume": float(area),
            "parallel_penalty": float(parallel),
            "score": float(area - penalty_weight * parallel)}


if __name__ == "__main__":
    old = [(3, F(3, 4), 2), (4, F(3, 4), 3), (5, F(3, 4), 3),
           (6, F(1), 4), (6, F(1), 4)]
    new = [(2, F(5, 12), 2), (3, F(3, 4), 2), (4, F(3, 4), 3),
           (5, F(1), 4), (6, F(1), 4)]
    print(json.dumps({"source": "教学构造，未运行官方系统", "lambda": 0.05,
                      "pi0": score(old), "pi1": score(new)},
                     ensure_ascii=False, indent=2))
