"""Cau truc du lieu do thi vo huong co trong so + doc va kiem tra du lieu CSV."""
import csv
import math
from dataclasses import dataclass

LOAI_DINH = {"kcn": "Khu công nghiệp", "nutgiao": "Nút giao", "cang": "Cảng"}


class LoiDuLieu(ValueError):
    """Gom tat ca loi du lieu dau vao, moi loi mot dong."""


@dataclass(frozen=True)
class Dinh:
    ma: str
    ten: str
    loai: str
    x: float
    y: float


class DoThi:
    """Do thi vo huong luu bang DANH SACH KE: ke[u] = {v: do_dai_km}."""

    def __init__(self):
        self.dinh = {}
        self.ke = {}
        self._ds_sap_xep = {}   # bo dem: danh sach lang gieng da sap xep

    def them_dinh(self, d):
        if d.ma in self.dinh:
            raise LoiDuLieu(f"Trùng mã đỉnh {d.ma}")
        self.dinh[d.ma] = d
        self.ke[d.ma] = {}

    def them_canh(self, u, v, w):
        if u not in self.dinh or v not in self.dinh:
            raise LoiDuLieu(f"Cạnh ({u}, {v}) chứa đỉnh chưa khai báo")
        if u == v:
            raise LoiDuLieu(f"Khuyên tại đỉnh {u} không hợp lệ")
        if v in self.ke[u]:
            raise LoiDuLieu(f"Cạnh ({u}, {v}) bị khai báo lặp")
        if not (math.isfinite(w) and w > 0):
            raise LoiDuLieu(f"Cạnh ({u}, {v}): chiều dài phải là số dương")
        self.ke[u][v] = w
        self.ke[v][u] = w
        self._ds_sap_xep.pop(u, None)
        self._ds_sap_xep.pop(v, None)

    def lang_gieng(self, u):
        """Lang gieng theo thu tu ma tang dan -> ket qua duyet luon xac dinh.
        Chi sap xep MOT LAN cho moi dinh, nen duyet lai van la O(V + E)."""
        ds = self._ds_sap_xep.get(u)
        if ds is None:
            ds = self._ds_sap_xep[u] = sorted(self.ke[u])
        return ds

    def bac(self, u):
        return len(self.ke[u])

    def danh_sach_canh(self):
        return [(u, v, w) for u in sorted(self.ke)
                for v, w in sorted(self.ke[u].items()) if u < v]

    @property
    def so_dinh(self):
        return len(self.dinh)

    @property
    def so_canh(self):
        return sum(len(a) for a in self.ke.values()) // 2

    def ma_tran_ke(self, thu_tu=None):
        thu_tu = thu_tu or sorted(self.dinh)
        return [[1 if v in self.ke[u] else 0 for v in thu_tu] for u in thu_tu]

    def khoang_cach_thang(self, u, v):
        a, b = self.dinh[u], self.dinh[v]
        return math.hypot(a.x - b.x, a.y - b.y)


def _doc_csv(duong_dan, cot_bat_buoc):
    with open(duong_dan, encoding="utf-8-sig", newline="") as f:
        doc = csv.DictReader(f)
        thieu = set(cot_bat_buoc) - set(doc.fieldnames or [])
        if thieu:
            raise LoiDuLieu(f"{duong_dan}: thiếu cột {sorted(thieu)}")
        # dong 1 la tieu de nen du lieu bat dau tu dong 2
        return [(i, {k: (r[k] or "").strip() for k in cot_bat_buoc})
                for i, r in enumerate(doc, start=2)]


def doc_do_thi(tep_dinh, tep_canh):
    """Doc 2 tep CSV, kiem tra hop le, tra ve DoThi. Bao TAT CA dong loi."""
    g, loi = DoThi(), []

    for i, r in _doc_csv(tep_dinh, ["code", "name", "type", "x", "y"]):
        try:
            if not r["code"] or not r["name"]:
                raise LoiDuLieu("mã/tên đỉnh bị trống")
            if r["type"] not in LOAI_DINH:
                raise LoiDuLieu(f"loại đỉnh '{r['type']}' không hợp lệ")
            x, y = float(r["x"]), float(r["y"])
            if not (math.isfinite(x) and math.isfinite(y)):
                raise LoiDuLieu("toạ độ không hữu hạn")
            g.them_dinh(Dinh(r["code"], r["name"], r["type"], x, y))
        except ValueError as e:
            loi.append(f"{tep_dinh}, dòng {i}: {e}")

    for i, r in _doc_csv(tep_canh, ["u", "v", "length_km"]):
        try:
            u, v, w = r["u"], r["v"], float(r["length_km"])
            g.them_canh(u, v, w)
            # Duong bo khong the ngan hon duong chim bay
            if w + 1e-9 < g.khoang_cach_thang(u, v):
                loi.append(f"{tep_canh}, dòng {i}: ({u}, {v}) dài {w} km, "
                           "ngắn hơn khoảng cách thẳng giữa hai toạ độ")
        except ValueError as e:
            loi.append(f"{tep_canh}, dòng {i}: {e}")

    if not g.dinh:
        loi.append("Không có đỉnh nào")
    if loi:
        raise LoiDuLieu("\n".join(loi))
    return g


def doc_song(tep):
    """Duong gap khuc mo phong song (chuong ngai dia ly)."""
    return [(float(r["x"]), float(r["y"])) for _, r in _doc_csv(tep, ["x", "y"])]
