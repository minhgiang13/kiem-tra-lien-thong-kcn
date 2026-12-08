"""Do thoi gian tim thanh phan lien thong de kiem chung O(V+E) va O(V^2)."""
import csv
import random
import statistics
import sys
import time
from collections import deque

from do_thi import Dinh, DoThi
from thuat_toan import bfs, dfs


def sinh(n, seed=1):
    """Do thi ngau nhien thua: n dinh, 2n canh."""
    rng = random.Random(seed)
    g = DoThi()
    for i in range(n):
        g.them_dinh(Dinh(i, str(i), "kcn", 0, 0))
    m = 0
    while m < 2 * n:
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v and v not in g.ke[u]:
            g.them_canh(u, v, 1.0)
            m += 1
    for u in g.dinh:                 # sap xep danh sach ke truoc khi bam gio
        g.lang_gieng(u)
    return g


def tat_ca_thanh_phan(g, duyet):
    da_tham = set()
    for s in g.dinh:
        if s not in da_tham:
            duyet(g, s, da_tham)


def bfs_ma_tran(A):
    n = len(A)
    da_tham = [False] * n
    for s in range(n):
        if da_tham[s]:
            continue
        da_tham[s] = True
        q = deque([s])
        while q:
            u = q.popleft()
            for v, co_canh in enumerate(A[u]):     # luon quet du n o
                if co_canh and not da_tham[v]:
                    da_tham[v] = True
                    q.append(v)


def do(ham, lap=7):
    ts = []
    for _ in range(lap):
        t = time.perf_counter()
        ham()
        ts.append(time.perf_counter() - t)
    return statistics.median(ts) * 1000


def chay(tep="hieu_nang.csv"):
    hang = []
    for n in (1000, 2000, 4000, 8000, 16000, 32000, 64000):
        g = sinh(n)
        mt = None
        if n <= 4000:
            A = [[0] * n for _ in range(n)]
            for u in g.ke:
                for v in g.ke[u]:
                    A[u][v] = 1
            mt = do(lambda: bfs_ma_tran(A), 3)
        hang.append((n, 2 * n, do(lambda: tat_ca_thanh_phan(g, bfs)),
                     do(lambda: tat_ca_thanh_phan(g, dfs)), mt))
        print("V=%6d E=%6d  BFS %8.2f ms  DFS %8.2f ms  ma tran %s" %
              (*hang[-1][:4], "-" if mt is None else "%.1f ms" % mt))
    with open(tep, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["V", "E", "bfs_ms", "dfs_ms", "bfs_matrix_ms"])
        w.writerows(hang)


if __name__ == "__main__":
    chay(*sys.argv[1:])
