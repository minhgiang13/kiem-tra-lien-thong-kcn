"""Truc quan hoa bang matplotlib (tu ve theo toa do, khong can networkx)."""
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch

MAU = ["#1f6fb2", "#e07b00", "#2e8b57", "#8e44ad", "#c0392b", "#16a085"]
KY_HIEU = {"kcn": "o", "nutgiao": "s", "cang": "^"}
plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.dpi": 220})


def _mau_dinh(cac_tp):
    return {u: MAU[i % len(MAU)] for i, c in enumerate(cac_tp) for u in c}


def ve_ban_do(g, cac_tp, song, tep, chinh=(), du_phong=(), trinh_chieu=False,
              nhan_tp=True):
    """trinh_chieu=True: ban gon cho slide (bo nhan km, chu to hon)."""
    co = 1.3 if trinh_chieu else 1.0
    mau = _mau_dinh(cac_tp)
    P = {u: (d.x, d.y) for u, d in g.dinh.items()}
    fig, ax = plt.subplots(figsize=(7.8, 7.1) if trinh_chieu else (7.6, 9.0))
    if song:
        ax.plot(*zip(*song), color="#9fd3f5", lw=11, alpha=.75,
                solid_capstyle="round", zorder=0)
        ax.text(1.0, -6.5, "Sông\n(mô phỏng)", color="#2b7bb0", fontsize=8.5,
                ha="center", style="italic")
    da_dat = list(P.values())          # vi tri da co dinh / nhan
    for u, v, w in g.danh_sach_canh():
        (x1, y1), (x2, y2) = P[u], P[v]
        ax.plot([x1, x2], [y1, y2], color=mau[u], lw=1.7, alpha=.85, zorder=1)
        # chon vi tri nhan tren canh xa cac dinh/nhan khac nhat
        thu = [(x1 + t * (x2 - x1), y1 + t * (y2 - y1)) for t in (.5, .42, .58, .34, .66)]
        diem = max(thu, key=lambda q: min(min(math.dist(q, p) for p in da_dat), 1.3))
        da_dat.append(diem)
        if trinh_chieu:
            continue
        ax.text(*diem, f"{w:g}", fontsize=7.6, ha="center", va="center", zorder=2,
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=.9))
    for ds, m, kieu in ((chinh, "#d81b1b", "--"), (du_phong, "#7b2d8e", ":")):
        for e in ds:
            (x1, y1), (x2, y2) = P[e["u"]], P[e["v"]]
            ax.plot([x1, x2], [y1, y2], color=m, lw=2.8, ls=kieu, zorder=1.5)
            t = .62
            ax.text(x1 + t * (x2 - x1), y1 + t * (y2 - y1), f"≈{e['dai']:.1f} km",
                    color=m, fontsize=8.5 * co, fontweight="bold", ha="center", zorder=4,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=m, alpha=.95))
    for u, d in g.dinh.items():
        ax.scatter(d.x, d.y, s=290 * (1.15 if trinh_chieu else 1), marker=KY_HIEU[d.loai], c=mau[u],
                   edgecolors="white", linewidths=1.3, zorder=3)
        ax.text(d.x, d.y - (.2 if d.loai == "cang" else 0), u, color="white", fontsize=6.9 * (1.18 if trinh_chieu else 1), fontweight="bold",
                ha="center", va="center", zorder=3.5)
    chu_giai = [Line2D([], [], color=MAU[i], lw=4, label=f"C{i + 1}: {len(c)} đỉnh")
                for i, c in enumerate(cac_tp) if nhan_tp]
    chu_giai += [Line2D([], [], color="#555", marker=KY_HIEU[k], ls="", ms=9, label=n)
                 for k, n in (("kcn", "Khu công nghiệp (K)"), ("nutgiao", "Nút giao (N)"),
                              ("cang", "Cảng (P)"))]
    if chinh:
        chu_giai.append(Line2D([], [], color="#d81b1b", ls="--", lw=2.5,
                               label="Tuyến đề xuất giai đoạn 1"))
    if du_phong:
        chu_giai.append(Line2D([], [], color="#7b2d8e", ls=":", lw=2.5,
                               label="Tuyến dự phòng giai đoạn 2"))
    ax.legend(handles=chu_giai, loc="lower right", fontsize=8.2 * (1.15 if trinh_chieu else 1), framealpha=.95)
    ax.set_xlim(-2, 41)
    ax.set_ylim(-10, 43)
    ax.set_aspect("auto" if trinh_chieu else "equal")   # slide: so do khong theo ti le
    if trinh_chieu:
        ax.axis("off")
    else:
        ax.set_xlabel("x (km, toạ độ sơ đồ)")
        ax.set_ylabel("y (km)")
        ax.grid(alpha=.18)
    fig.tight_layout()
    fig.savefig(tep, bbox_inches="tight")
    plt.close(fig)


def ve_cay(g, goc, cha, muc, tep, mau="#1f6fb2", ten="BFS"):
    """Ve cay duyet theo tang; canh khong thuoc cay ve net dut."""
    con = {u: [] for u in cha}
    for v, u in cha.items():
        if u is not None:
            con[u].append(v)
    thu_tu_con = list(cha)                       # thu tu phat hien
    for u in con:
        con[u].sort(key=thu_tu_con.index)
    pos, la = {}, [0]

    def dat(u):
        if not con[u]:
            x = la[0]
            la[0] += 1
        else:
            xs = [dat(v) for v in con[u]]
            x = (xs[0] + xs[-1]) / 2
        pos[u] = (x, -muc[u])
        return x

    dat(goc)
    # DFS cho cay hep va sau: gian ngang cho cac nhanh de doc
    sau = max(muc.values())
    rong = max(la[0] - 1, 1)
    he_x = max(1.0, 6.0 / rong)
    pos = {u: (x * he_x, y) for u, (x, y) in pos.items()}
    fig, ax = plt.subplots(figsize=(5.6 if sau > 5 else 7.6, max(4.2, .62 * (sau + 1))))
    trong_cay = {frozenset((u, v)) for v, u in cha.items() if u is not None}
    for u, v, _ in g.danh_sach_canh():
        if u in pos and v in pos:
            if frozenset((u, v)) in trong_cay:
                ax.plot(*zip(pos[u], pos[v]), color=mau, lw=2.4, zorder=1)
            else:
                ax.add_patch(FancyArrowPatch(
                    pos[u], pos[v], connectionstyle="arc3,rad=0.28", arrowstyle="-",
                    ls=(0, (4, 3)), color="#999999", lw=1.2, zorder=0))
    thu_tu = {u: i + 1 for i, u in enumerate(thu_tu_con if ten == "DFS" else
                                              sorted(cha, key=lambda u: (muc[u], thu_tu_con.index(u))))}
    for u, (x, y) in pos.items():
        ax.scatter(x, y, s=560, c=mau, edgecolors="white", zorder=2)
        ax.text(x, y, u, color="white", fontsize=8, fontweight="bold",
                ha="center", va="center", zorder=3)
        ax.annotate(str(thu_tu[u]), (x, y), xytext=(13, 7), textcoords="offset points",
                    fontsize=8.5, color="#b00020", fontweight="bold", zorder=4)
    xs = [p[0] for p in pos.values()]
    for k in range(sau + 1):
        ax.text(min(xs) - .9, -k, f"mức {k}", fontsize=8, color="#666", va="center")
    ax.set_xlim(min(xs) - 1.2, max(xs) + .9)
    ax.set_ylim(-sau - .6, .6)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(tep)
    plt.close(fig)


def ve_ma_tran(g, cac_tp, tep):
    """Ma tran ke sap xep theo thanh phan -> dang khoi duong cheo."""
    thu_tu = [u for c in cac_tp for u in c]
    A = g.ma_tran_ke(thu_tu)
    n = len(thu_tu)
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.imshow([[0] * n for _ in range(n)], cmap="Greys", vmin=0, vmax=1)
    mau = _mau_dinh(cac_tp)
    for i, u in enumerate(thu_tu):
        for j, _ in enumerate(thu_tu):
            if A[i][j]:
                ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, color=mau[u]))
            ax.text(j, i, A[i][j], ha="center", va="center", fontsize=6.5,
                    color="white" if A[i][j] else "#bbbbbb")
    dau = 0
    for k, c in enumerate(cac_tp):
        ax.add_patch(plt.Rectangle((dau - .5, dau - .5), len(c), len(c), fill=False,
                                   ec=MAU[k], lw=2.5))
        dau += len(c)
    ax.set_xticks(range(n), thu_tu, rotation=90, fontsize=8)
    ax.set_yticks(range(n), thu_tu, fontsize=8)
    ax.xaxis.tick_top()
    fig.tight_layout()
    fig.savefig(tep)
    plt.close(fig)
