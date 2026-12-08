"""Kiem thu tu dong.  Chay:  python -m unittest kiem_thu -v"""
import importlib.util
import random
import tempfile
import unittest
from itertools import combinations
from pathlib import Path

import app

from do_thi import Dinh, DoThi, LoiDuLieu, doc_do_thi, doc_song
from thuat_toan import (bfs,
                        cau_va_khop,
                        de_xuat_tuyen,
                        dfs,
                        he_so_vong,
                        thanh_phan_lien_thong,
                        ung_vien)

D = Path(__file__).resolve().parent / "data"


def do_thi_ngau_nhien(rng, n, p):
    g = DoThi()
    for i in range(n):
        g.them_dinh(Dinh(f"v{i:02d}", f"v{i}", "kcn", rng.random(), rng.random()))
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                g.them_canh(f"v{i:02d}", f"v{j:02d}", 10.0)
    return g


def tap_mau(nhieu=500):
    rng = random.Random(2026)
    for _ in range(nhieu):
        yield do_thi_ngau_nhien(rng, rng.randint(1, 14), rng.choice([.05, .15, .3, .6]))


def union_find(g):
    """Cach thu ba, doc lap voi BFS/DFS, de doi chieu."""
    cha = {u: u for u in g.dinh}

    def tim(u):
        while cha[u] != u:
            u = cha[u]
        return u

    for u, v, _ in g.danh_sach_canh():
        cha[tim(u)] = tim(v)
    nhom = {}
    for u in g.dinh:
        nhom.setdefault(tim(u), []).append(u)
    return {frozenset(c) for c in nhom.values()}


def dfs_de_quy(g, s):
    thu_tu = []

    def tham(u):
        thu_tu.append(u)
        for v in g.lang_gieng(u):
            if v not in thu_tu:
                tham(v)

    tham(s)
    return thu_tu


class KiemThuDuLieu(unittest.TestCase):
    def setUp(self):
        self.g = doc_do_thi(D / "nodes.csv", D / "edges.csv")
        self.song = doc_song(D / "river.csv")

    def test_dat_yeu_cau_de_bai(self):
        self.assertGreaterEqual(self.g.so_dinh, 15)
        self.assertGreaterEqual(self.g.so_canh, 20)
        self.assertGreater(len(thanh_phan_lien_thong(self.g)), 1)
        self.assertEqual(sum(d.loai == "kcn" for d in self.g.dinh.values()), 12)

    def test_bo_de_bat_tay(self):
        self.assertEqual(sum(map(self.g.bac, self.g.dinh)), 2 * self.g.so_canh)

    def test_de_xuat_k_tru_1_tuyen_thi_lien_thong(self):
        tp = thanh_phan_lien_thong(self.g)
        chon = de_xuat_tuyen(self.g, tp, self.song)
        self.assertEqual(len(chon), len(tp) - 1)
        for e in chon:
            self.g.them_canh(e["u"], e["v"], e["dai"])
        self.assertEqual(len(thanh_phan_lien_thong(self.g)), 1)

    def test_de_xuat_re_nhat_theo_vet_can(self):
        """Liet ke MOI cach them 2 tuyen lam lien thong: co n*n1*n2*n3 = 3600 cach."""
        tp = thanh_phan_lien_thong(self.g)
        nhan = {u: i for i, c in enumerate(tp) for u in c}
        kappa = he_so_vong(self.g)
        canh = [ung_vien(self.g, u, v, self.song, 2.5, kappa)
                for u, v in combinations(sorted(self.g.dinh), 2) if nhan[u] != nhan[v]]
        hop_le = [a["chi_phi"] + b["chi_phi"] for a, b in combinations(canh, 2)
                  if len({nhan[a["u"]], nhan[a["v"]], nhan[b["u"]], nhan[b["v"]]}) == 3]
        self.assertEqual(len(hop_le), 20 * 12 * 5 * 3)
        chon = de_xuat_tuyen(self.g, tp, self.song)
        self.assertAlmostEqual(min(hop_le), sum(e["chi_phi"] for e in chon))

    def test_vi_du_trong_de_la_lien_thong(self):
        g = doc_do_thi(D / "vidu_nodes.csv", D / "vidu_edges.csv")
        self.assertEqual(len(thanh_phan_lien_thong(g)), 1)


class KiemThuThuatToan(unittest.TestCase):
    def test_bfs_dfs_union_find_cung_phan_hoach(self):
        for g in tap_mau():
            chuan = union_find(g)
            for ham in (bfs, dfs):
                self.assertEqual({frozenset(c) for c in thanh_phan_lien_thong(g, ham)}, chuan)

    def test_muc_bfs_la_so_canh_it_nhat(self):
        for g in tap_mau(200):
            s = min(g.dinh)
            d = {u: (0 if u == s else 10 ** 9) for u in g.dinh}
            for _ in g.dinh:                       # Bellman-Ford tren so canh
                for u, v, _w in g.danh_sach_canh():
                    d[v], d[u] = min(d[v], d[u] + 1), min(d[u], d[v] + 1)
            self.assertEqual(bfs(g, s)[2], {u: k for u, k in d.items() if k < 10 ** 9})

    def test_canh_ngoai_cay_dfs_noi_to_tien_voi_hau_due(self):
        for g in tap_mau():
            _, cha, _ = dfs(g, min(g.dinh))

            def to_tien(u):
                while u is not None:
                    yield u
                    u = cha[u]

            for u, v, _w in g.danh_sach_canh():
                if u in cha:
                    self.assertTrue(u in to_tien(v) or v in to_tien(u))

    def test_dfs_ngan_xep_giong_dfs_de_quy(self):
        for g in tap_mau():
            s = min(g.dinh)
            self.assertEqual(dfs(g, s)[0], dfs_de_quy(g, s))

    def test_canh_cau_khop_voi_vet_can(self):
        for g in tap_mau(300):
            k = len(thanh_phan_lien_thong(g))
            vet_can = []
            for u, v, w in g.danh_sach_canh():
                h = DoThi()
                for d in g.dinh.values():
                    h.them_dinh(d)
                for a, b, c in g.danh_sach_canh():
                    if (a, b) != (u, v):
                        h.them_canh(a, b, c)
                if len(thanh_phan_lien_thong(h)) > k:
                    vet_can.append((u, v))
            self.assertEqual(cau_va_khop(g)[0], vet_can)


class KiemThuDauVao(unittest.TestCase):
    DINH = "code,name,type,x,y\nA,A,kcn,0,0\nB,B,cang,3,4\n"

    def _loi(self, canh, dinh=None):
        with tempfile.TemporaryDirectory() as t:
            fd, fc = Path(t) / "n.csv", Path(t) / "e.csv"
            fd.write_text(dinh or self.DINH, encoding="utf-8")
            fc.write_text(canh, encoding="utf-8")
            with self.assertRaises(LoiDuLieu):
                doc_do_thi(fd, fc)

    def test_khuyen(self):
        self._loi("u,v,length_km\nA,A,5\n")

    def test_canh_lap_nguoc_chieu(self):
        self._loi("u,v,length_km\nA,B,6\nB,A,6\n")

    def test_chieu_dai_am_bang_0_nan(self):
        for w in ("-1", "0", "nan"):
            self._loi(f"u,v,length_km\nA,B,{w}\n")

    def test_chieu_dai_khong_phai_so(self):
        self._loi("u,v,length_km\nA,B,nam km\n")

    def test_dinh_chua_khai_bao(self):
        self._loi("u,v,length_km\nA,Z,6\n")

    def test_thieu_cot(self):
        self._loi("u,v\nA,B\n")

    def test_ngan_hon_duong_chim_bay(self):
        self._loi("u,v,length_km\nA,B,4\n")

    def test_trung_ma_dinh(self):
        self._loi("u,v,length_km\nA,B,6\n", self.DINH + "A,A2,kcn,1,1\n")


class KiemThuGiaoDien(unittest.TestCase):
    """Hàm phan_tich() mà giao diện web gọi tới."""

    def setUp(self):
        self.yc = app.du_lieu_mau()

    def test_ket_qua_mac_dinh(self):
        kq = app.phan_tich(self.yc)
        self.assertEqual([len(t["dinh"]) for t in kq["tp"]], [12, 5, 3])
        self.assertEqual([(t["u"], t["v"]) for t in kq["de_xuat"]],
                         [("K07", "K08"), ("N3", "N5")])
        self.assertEqual([len(t["cau"]) for t in kq["tin_cay"]], [3, 5, 2])

    def test_dong_duong_tao_dinh_le(self):
        """Đóng đường vào cảng Phước An: P3 đứng một mình, không được lỗi."""
        kq = app.phan_tich(dict(self.yc, dong=[["K10", "P3"]]))
        self.assertEqual(len(kq["tp"]), 4)
        self.assertEqual(len(kq["de_xuat"]), 3)
        self.assertEqual(kq["tin_cay"][2]["so_tp"], 1)

    def test_them_duong_lam_lien_thong(self):
        kq = app.phan_tich(dict(self.yc, them=[["K07", "K08"], ["N3", "N5"]]))
        self.assertEqual((len(kq["tp"]), kq["de_xuat"]), (1, []))

    def test_bao_loi_du_lieu(self):
        loi_csv = (app.THU_MUC / "data/vidu_canh_loi.csv").read_text(encoding="utf-8")
        with self.assertRaises(LoiDuLieu) as c:
            app.phan_tich(dict(self.yc, edges_csv=loi_csv))
        dong = str(c.exception).splitlines()
        self.assertEqual(len(dong), 5)
        self.assertTrue(all(x.startswith("edges.csv, dòng") for x in dong))


@unittest.skipUnless(importlib.util.find_spec("networkx"), "chưa cài networkx")
class DoiChieuNetworkX(unittest.TestCase):
    """Đối chiếu độc lập với thư viện NetworkX trên bộ dữ liệu của nhóm."""

    def test_thanh_phan_cau_khop_va_tuyen_bo_sung(self):
        import networkx as nx
        g = doc_do_thi(app.THU_MUC / "data/nodes.csv", app.THU_MUC / "data/edges.csv")
        song = doc_song(app.THU_MUC / "data/river.csv")
        G = nx.Graph([(u, v) for u, v, _ in g.danh_sach_canh()])
        cac_tp = thanh_phan_lien_thong(g)
        self.assertEqual(sorted(map(sorted, nx.connected_components(G))), sorted(cac_tp))
        cau, khop = cau_va_khop(g)
        self.assertEqual(sorted(tuple(sorted(e)) for e in nx.bridges(G)), cau)
        self.assertEqual(sorted(nx.articulation_points(G)), khop)
        kappa = he_so_vong(g)
        kha_dung = {(u, v): ung_vien(g, u, v, song, 2.5, kappa)["chi_phi"]
                    for u, v in combinations(sorted(g.dinh), 2) if v not in g.ke[u]}
        cua_nx = sum(kha_dung[tuple(sorted(e))]
                     for e in nx.k_edge_augmentation(G, 1, avail=kha_dung))
        cua_nhom = sum(t["chi_phi"] for t in de_xuat_tuyen(g, cac_tp, song, 2.5))
        self.assertAlmostEqual(cua_nx, cua_nhom)


if __name__ == "__main__":
    unittest.main()
