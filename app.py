"""Giao diện web của công cụ kiểm tra liên thông (chỉ dùng thư viện chuẩn).

Chạy:  python app.py            rồi trình duyệt tự mở http://127.0.0.1:8000
       python app.py --port 8123 --no-browser
Máy chủ chỉ nghe trên 127.0.0.1 (máy của người dùng).  Mọi tính toán dùng đúng
các hàm trong do_thi.py và thuat_toan.py; trang web chỉ làm nhiệm vụ vẽ.
"""
import argparse
import json
import math
import os
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from do_thi import LOAI_DINH, DoThi, LoiDuLieu, doc_do_thi, doc_song
from thuat_toan import (bfs, cau_va_khop, de_xuat_du_phong, de_xuat_tuyen, dfs,
                        he_so_vong, kcn_bi_co_lap, thanh_phan_lien_thong)

THU_MUC = Path(__file__).resolve().parent
DINH_TOI_DA = 300
KICH_THUOC_TOI_DA = 1_000_000


def du_lieu_mau():
    return {ten: (THU_MUC / "data" / tep).read_text(encoding="utf-8-sig")
            for ten, tep in (("nodes_csv", "nodes.csv"),
                             ("edges_csv", "edges.csv"),
                             ("river_csv", "river.csv"))}


def _nap(nodes_csv, edges_csv, river_csv):
    """Ghi nội dung CSV ra thư mục tạm rồi dùng đúng bộ kiểm tra của chương trình."""
    with tempfile.TemporaryDirectory() as tm:
        tm = Path(tm)
        tep = {"nodes.csv": nodes_csv, "edges.csv": edges_csv}
        if river_csv:
            tep["river.csv"] = river_csv
        for ten, noi_dung in tep.items():
            (tm / ten).write_text(noi_dung, encoding="utf-8", newline="")
        try:
            g = doc_do_thi(tm / "nodes.csv", tm / "edges.csv")
            song = doc_song(tm / "river.csv") if river_csv else []
        except ValueError as e:          # LoiDuLieu là lớp con của ValueError
            raise LoiDuLieu(str(e).replace(str(tm) + os.sep, ""))   # ẩn thư mục tạm
    if g.so_dinh > DINH_TOI_DA:
        raise LoiDuLieu(f"Giao diện chỉ vẽ tối đa {DINH_TOI_DA} đỉnh "
                        "(dùng main.py cho đồ thị lớn hơn)")
    return g, song


def _sua_mang(g, dong, them):
    """Mô phỏng: bỏ các đoạn đường bị đóng, thêm các đoạn đường mới."""
    kappa = he_so_vong(g)
    bo = {frozenset(c) for c in dong}
    moi = DoThi()
    for d in g.dinh.values():
        moi.them_dinh(d)
    for u, v, w in g.danh_sach_canh():
        if frozenset((u, v)) not in bo:
            moi.them_canh(u, v, w)
    da_them = []
    for u, v in them:
        if u in moi.dinh and v in moi.dinh and u != v and v not in moi.ke[u]:
            d = g.khoang_cach_thang(u, v)
            w = max(math.ceil(max(kappa, 1.0) * d * 10) / 10, 0.1)
            moi.them_canh(u, v, w)
            da_them.append((u, v))
    return moi, da_them


def _them_tuyen(g, tuyen):
    moi, _ = _sua_mang(g, [], [])
    for t in tuyen:
        if t["v"] not in moi.ke[t["u"]]:
            moi.them_canh(t["u"], t["v"], max(t["dai"], 0.1))
    return moi


def _do_tin_cay(g):
    cau, khop = cau_va_khop(g)
    return {"so_tp": len(thanh_phan_lien_thong(g)), "cau": cau, "khop": khop}


def phan_tich(yc):
    """Nhận yêu cầu (dict) từ giao diện, trả về toàn bộ kết quả phân tích."""
    goc, song = _nap(yc.get("nodes_csv", ""), yc.get("edges_csv", ""),
                     yc.get("river_csv", ""))
    g, da_them = _sua_mang(goc, yc.get("dong", []), yc.get("them", []))
    tau = float(yc.get("tau", 2.5))
    if not (math.isfinite(tau) and tau >= 1):
        raise LoiDuLieu("Hệ số vượt sông τ phải là số không nhỏ hơn 1")
    s = yc.get("start") if yc.get("start") in g.dinh else min(g.dinh)

    cac_tp = thanh_phan_lien_thong(g, bfs)
    assert cac_tp == thanh_phan_lien_thong(g, dfs)
    thu_tu_tp = {u: i for i, c in enumerate(cac_tp) for u in c}
    moi = {frozenset(c) for c in da_them}

    thong_tin_tp = []
    for c in cac_tp:
        loai = [g.dinh[u].loai for u in c]
        canh = [w for u, _, w in g.danh_sach_canh() if u in c]
        thong_tin_tp.append({
            "dinh": c, "kcn": loai.count("kcn"), "cang": loai.count("cang"),
            "nut": loai.count("nutgiao"), "so_canh": len(canh),
            "km": round(sum(canh), 1)})

    vet_b, vet_d = [], []
    tt_b, cha_b, muc_b = bfs(g, s, vet=vet_b)
    tt_d, cha_d, muc_d = dfs(g, s, vet=vet_d)

    chinh = de_xuat_tuyen(g, cac_tp, song, tau)
    du_phong = de_xuat_du_phong(g, cac_tp, song, chinh, tau)
    gd1 = _them_tuyen(g, chinh)
    gd2 = _them_tuyen(gd1, du_phong)

    return {
        "ok": True, "start": s, "song": song,
        "dinh": [{"ma": d.ma, "ten": d.ten, "loai": d.loai, "ten_loai": LOAI_DINH[d.loai],
                  "x": d.x, "y": d.y, "tp": thu_tu_tp[d.ma]}
                 for d in sorted(g.dinh.values(), key=lambda d: d.ma)],
        "canh": [{"u": u, "v": v, "km": w, "moi": frozenset((u, v)) in moi}
                 for u, v, w in g.danh_sach_canh()],
        "dong": [list(c) for c in yc.get("dong", [])],
        "them": [list(c) for c in da_them],
        "so_tp_goc": len(thanh_phan_lien_thong(goc)),
        "tp": thong_tin_tp,
        "co_lap": kcn_bi_co_lap(g, cac_tp),
        "khong_toi_cang": [u for t in thong_tin_tp if not t["cang"]
                           for u in t["dinh"] if g.dinh[u].loai == "kcn"],
        "bfs": {"thu_tu": tt_b, "cha": cha_b, "muc": muc_b,
                "buoc": [{"lay": u, "moi": m, "ds": q} for u, m, q in vet_b]},
        "dfs": {"thu_tu": tt_d, "cha": cha_d, "muc": muc_d,
                "buoc": [{"viec": a, "dinh": u, "ds": q} for a, u, q in vet_d]},
        "de_xuat": chinh, "du_phong": du_phong,
        "tin_cay": [_do_tin_cay(g), _do_tin_cay(gd1), _do_tin_cay(gd2)],
    }


class XuLy(BaseHTTPRequestHandler):
    def _gui(self, ma, noi_dung, kieu="application/json"):
        if not isinstance(noi_dung, bytes):
            noi_dung = json.dumps(noi_dung, ensure_ascii=False).encode("utf-8")
        self.send_response(ma)
        self.send_header("Content-Type", f"{kieu}; charset=utf-8")
        self.send_header("Content-Length", str(len(noi_dung)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(noi_dung)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._gui(200, (THU_MUC / "web/index.html").read_bytes(), "text/html")
        elif self.path == "/api/mau":
            self._gui(200, du_lieu_mau())
        else:
            self._gui(404, {"ok": False, "loi": ["Không tìm thấy trang"]})

    def do_POST(self):
        if self.path != "/api/phan-tich":
            return self._gui(404, {"ok": False, "loi": ["Không tìm thấy trang"]})
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= KICH_THUOC_TOI_DA:
                raise LoiDuLieu("Dữ liệu rỗng hoặc lớn hơn 1 MB")
            self._gui(200, phan_tich(json.loads(self.rfile.read(n))))
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            self._gui(200, {"ok": False, "loi": str(e).splitlines() or ["Lỗi dữ liệu"]})

    def log_message(self, *a):      # không in nhật ký từng yêu cầu
        pass


def main():
    ap = argparse.ArgumentParser(description="Giao diện kiểm tra liên thông mạng đường bộ")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    try:
        may_chu = ThreadingHTTPServer(("127.0.0.1", a.port), XuLy)
    except OSError:
        raise SystemExit(f"Cổng {a.port} đang bận. Thử: python app.py --port {a.port + 1}")
    url = f"http://127.0.0.1:{may_chu.server_port}"
    print(f"Đang chạy tại {url}  (nhấn Ctrl+C để dừng)", flush=True)
    if not a.no_browser:
        threading.Timer(0.6, webbrowser.open, (url,)).start()
    try:
        may_chu.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng.")


if __name__ == "__main__":
    main()
