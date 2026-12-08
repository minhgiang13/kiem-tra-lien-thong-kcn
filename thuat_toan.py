"""BFS, DFS, thanh phan lien thong, de xuat tuyen bo sung, canh cau / dinh khop."""
from collections import deque
from itertools import combinations


def bfs(g, s, da_tham=None, vet=None):
    """Duyet theo chieu rong tu s.  Tra ve (thu_tu, cha, muc).
    vet (neu truyen list): ghi (u_lay_ra, [dinh moi], hang_doi_sau_buoc)."""
    if s not in g.dinh:
        raise KeyError(f"Không có đỉnh {s}")
    da_tham = set() if da_tham is None else da_tham
    da_tham.add(s)                      # danh dau NGAY KHI dua vao hang doi
    thu_tu, cha, muc = [], {s: None}, {s: 0}
    hang_doi = deque([s])
    while hang_doi:
        u = hang_doi.popleft()          # O(1)
        thu_tu.append(u)
        moi = []
        for v in g.lang_gieng(u):
            if v not in da_tham:
                da_tham.add(v)
                cha[v], muc[v] = u, muc[u] + 1
                hang_doi.append(v)
                moi.append(v)
        if vet is not None:
            vet.append((u, moi, list(hang_doi)))
    return thu_tu, cha, muc


def dfs(g, s, da_tham=None, vet=None):
    """Duyet theo chieu sau tu s, dung ngan xep tuong minh (khong de quy)
    nhung cho DUNG thu tu cua ban de quy.  Tra ve (thu_tu, cha, do_sau).
    vet: ghi (hanh_dong, dinh, ngan_xep_sau_buoc)."""
    if s not in g.dinh:
        raise KeyError(f"Không có đỉnh {s}")
    da_tham = set() if da_tham is None else da_tham
    da_tham.add(s)
    thu_tu, cha, do_sau = [s], {s: None}, {s: 0}
    ngan_xep = [(s, iter(g.lang_gieng(s)))]
    if vet is not None:
        vet.append(("thăm", s, [s]))
    while ngan_xep:
        u, con_lai = ngan_xep[-1]
        for v in con_lai:               # tiep tuc tu vi tri dang do cua u
            if v not in da_tham:
                da_tham.add(v)
                thu_tu.append(v)
                cha[v], do_sau[v] = u, do_sau[u] + 1
                ngan_xep.append((v, iter(g.lang_gieng(v))))
                if vet is not None:
                    vet.append(("thăm", v, [x for x, _ in ngan_xep]))
                break
        else:                           # u het lang gieng chua tham
            ngan_xep.pop()
            if vet is not None:
                vet.append(("lùi", u, [x for x, _ in ngan_xep]))
    return thu_tu, cha, do_sau


def thanh_phan_lien_thong(g, duyet=bfs):
    """Tra ve cac thanh phan lien thong, sap xep: lon truoc, ma nho truoc."""
    da_tham, ket_qua = set(), []
    for s in sorted(g.dinh):
        if s not in da_tham:
            thu_tu = duyet(g, s, da_tham)[0]
            ket_qua.append(sorted(thu_tu))
    return sorted(ket_qua, key=lambda c: (-len(c), c[0]))


def kcn_bi_co_lap(g, cac_tp):
    """Cac KCN khong thuoc thanh phan lien thong lon nhat."""
    return [u for c in cac_tp[1:] for u in c if g.dinh[u].loai == "kcn"]


# ---------------- De xuat tuyen bo sung -------------------------------------
def _huong(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def cat_song(g, u, v, song):
    """Doan thang u-v co cat duong gap khuc 'song' khong?"""
    a, b = (g.dinh[u].x, g.dinh[u].y), (g.dinh[v].x, g.dinh[v].y)
    return any(_huong(a, b, c) * _huong(a, b, d) < 0 and
               _huong(c, d, a) * _huong(c, d, b) < 0
               for c, d in zip(song, song[1:]))


def he_so_vong(g):
    """kappa = trung binh (chieu dai duong / khoang cach thang) cua canh hien co."""
    ds = [w / g.khoang_cach_thang(u, v) for u, v, w in g.danh_sach_canh()
          if g.khoang_cach_thang(u, v) > 0]     # bo qua hai diem trung toa do
    return sum(ds) / len(ds) if ds else 1.0


def ung_vien(g, u, v, song, tau, kappa):
    thang = g.khoang_cach_thang(u, v)
    qua_song = cat_song(g, u, v, song)
    dai = kappa * thang
    return {"u": u, "v": v, "thang": thang, "qua_song": qua_song,
            "dai": dai, "chi_phi": dai * (tau if qua_song else 1.0)}


def cap_tot_nhat(g, cac_tp, song, tau=2.5):
    """Voi moi cap thanh phan (i, j): cap dinh co chi phi quy doi nho nhat."""
    kappa = he_so_vong(g)
    bang = {}
    for i, j in combinations(range(len(cac_tp)), 2):
        tat_ca = [ung_vien(g, u, v, song, tau, kappa)
                  for u in cac_tp[i] for v in cac_tp[j]]
        bang[i, j] = sorted(tat_ca, key=lambda e: (e["chi_phi"], e["u"], e["v"]))
    return bang


def de_xuat_tuyen(g, cac_tp, song, tau=2.5):
    """Kruskal tren do thi RUT GON (moi thanh phan = 1 dinh) -> k-1 tuyen."""
    bang = cap_tot_nhat(g, cac_tp, song, tau)
    goc = list(range(len(cac_tp)))

    def tim(i):
        while goc[i] != i:
            goc[i] = goc[goc[i]]
            i = goc[i]
        return i

    chon = []
    for (i, j), ds in sorted(bang.items(), key=lambda kv: kv[1][0]["chi_phi"]):
        a, b = tim(i), tim(j)
        if a != b:
            goc[a] = b
            chon.append(dict(ds[0], tp=(i, j)))
    return chon


def de_xuat_du_phong(g, cac_tp, song, chinh, tau=2.5):
    """Voi moi tuyen chinh: tuyen thu hai re nhat giua cung 2 thanh phan.
    Uu tien khong dung chung dau mut; neu mot vung chi co 1 dinh thi cho phep
    chung dau mut do; neu khong con tuyen nao khac thi bo qua."""
    bang = cap_tot_nhat(g, cac_tp, song, tau)
    ket_qua = []
    for t in chinh:
        khac = [e for e in bang[t["tp"]]
                if (e["u"], e["v"]) != (t["u"], t["v"])]
        roi = [e for e in khac if not {e["u"], e["v"]} & {t["u"], t["v"]}]
        if khac:
            ket_qua.append(dict((roi or khac)[0], tp=t["tp"]))
    return ket_qua


# ---------------- Mo rong: canh cau va dinh khop (Tarjan) -------------------
def cau_va_khop(g):
    tin, low, cau, khop = {}, {}, [], set()

    def tham(u, cha):
        tin[u] = low[u] = len(tin)
        so_con = 0
        for v in g.lang_gieng(u):
            if v == cha:
                continue
            if v in tin:
                low[u] = min(low[u], tin[v])
            else:
                so_con += 1
                tham(v, u)
                low[u] = min(low[u], low[v])
                if low[v] > tin[u]:
                    cau.append(tuple(sorted((u, v))))
                if cha is not None and low[v] >= tin[u]:
                    khop.add(u)
        if cha is None and so_con > 1:
            khop.add(u)

    for s in sorted(g.dinh):
        if s not in tin:
            tham(s, None)
    return sorted(cau), sorted(khop)
