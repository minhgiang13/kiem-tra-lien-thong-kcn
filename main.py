"""Cong cu kiem tra lien thong mang duong bo KCN.
Chay:  python main.py                (du lieu mac dinh, xuat phat K01)
       python main.py --start K08    (doi dinh xuat phat)
       python main.py --edges data/tep_khac.csv --nodes data/dinh_khac.csv"""
import argparse
import sys
from pathlib import Path

from do_thi import LoiDuLieu, doc_do_thi, doc_song
from thuat_toan import (bfs, cap_tot_nhat, cau_va_khop, de_xuat_du_phong,
                        de_xuat_tuyen, dfs, he_so_vong, kcn_bi_co_lap,
                        thanh_phan_lien_thong)

THU_MUC = Path(__file__).resolve().parent


def in_cay(g, goc, cha):
    con = {u: [v for v in cha if cha[v] == u] for u in cha}

    def tham(u, truoc, nhanh):
        print(f"{truoc}{nhanh}{u}  {g.dinh[u].ten}")
        sau = truoc + ("" if not nhanh else ("    " if nhanh == "└── " else "│   "))
        for i, v in enumerate(con[u]):
            tham(v, sau, "└── " if i == len(con[u]) - 1 else "├── ")

    tham(goc, "", "")


def tieu_de(s):
    print(f"\n{'=' * 70}\n{s}\n{'=' * 70}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nodes", default=THU_MUC / "data/nodes.csv")
    ap.add_argument("--edges", default=THU_MUC / "data/edges.csv")
    ap.add_argument("--river", default=THU_MUC / "data/river.csv",
                    help="tệp toạ độ sông; truyền 'none' để bỏ qua")
    ap.add_argument("--start", help="đỉnh xuất phát (mặc định: đỉnh có mã nhỏ nhất)")
    ap.add_argument("--tau", type=float, default=2.5, help="hệ số chi phí vượt sông")
    ap.add_argument("--out", default="ket_qua", help="thư mục lưu hình")
    ap.add_argument("--no-plot", action="store_true")
    ap.add_argument("--vet", action="store_true",
                    help="in từng bước của hàng đợi BFS và ngăn xếp DFS")
    if hasattr(sys.stdout, "reconfigure"):      # in tieng Viet tren Windows
        sys.stdout.reconfigure(encoding="utf-8")
    a = ap.parse_args()

    try:
        g = doc_do_thi(a.nodes, a.edges)
        song = [] if str(a.river) == "none" else doc_song(a.river)
    except (LoiDuLieu, OSError) as e:
        sys.exit(f"LỖI DỮ LIỆU ĐẦU VÀO:\n{e}")
    s = a.start or min(g.dinh)
    if s not in g.dinh:
        sys.exit(f"Không có đỉnh '{s}'. Các mã hợp lệ: {', '.join(sorted(g.dinh))}")

    tieu_de("1. ĐỒ THỊ")
    n, m = g.so_dinh, g.so_canh
    print(f"|V| = {n}, |E| = {m}, tổng bậc = {sum(map(g.bac, g.dinh))} = 2|E|")
    if n > 1:
        print(f"Mật độ = {2 * m / (n * (n - 1)):.4f}")
    for u in sorted(g.dinh):
        print(f"  {u:<4} bậc {g.bac(u)}: " +
              ", ".join(f"{v}({g.ke[u][v]:g})" for v in g.lang_gieng(u)))

    tieu_de(f"2. DUYỆT ĐỒ THỊ TỪ {s} ({g.dinh[s].ten})")
    cay = {}
    for ten, ham in (("BFS", bfs), ("DFS", dfs)):
        thu_tu, cha, muc = ham(g, s)
        cay[ten] = (cha, muc)
        print(f"\nThứ tự {ten} ({len(thu_tu)} đỉnh): {' → '.join(thu_tu)}")
        print(f"Cây {ten}:")
        in_cay(g, s, cha)

    if a.vet:
        v1, v2 = [], []
        bfs(g, s, vet=v1)
        dfs(g, s, vet=v2)
        print("\nVết BFS (lấy ra | đỉnh mới | hàng đợi sau bước):")
        for i, (u, moi, q) in enumerate(v1, 1):
            print(f"  {i:>2}. {u:<4}| {' '.join(moi) or '-':<16}| {' '.join(q) or '-'}")
        print("\nVết DFS (thao tác | ngăn xếp từ đáy đến đỉnh):")
        for i, (viec, u, nx) in enumerate(v2, 1):
            print(f"  {i:>2}. {viec} {u:<4}| {' '.join(nx) or '-'}")

    tieu_de("3. THÀNH PHẦN LIÊN THÔNG")
    cac_tp = thanh_phan_lien_thong(g, bfs)
    assert cac_tp == thanh_phan_lien_thong(g, dfs), "BFS và DFS cho kết quả khác nhau"
    print(f"Số thành phần liên thông: {len(cac_tp)} (BFS và DFS cho cùng kết quả)")
    for i, c in enumerate(cac_tp, 1):
        print(f"  C{i} ({len(c)} đỉnh): " + ", ".join(f"{u}={g.dinh[u].ten}" for u in c))
    print("=> Mạng lưới " + ("LIÊN THÔNG." if len(cac_tp) == 1 else "KHÔNG liên thông."))

    chinh, du_phong = [], []
    if len(cac_tp) > 1:
        tieu_de("4. KHU VỰC BỊ CÔ LẬP VÀ ĐỀ XUẤT TUYẾN")
        co_lap = kcn_bi_co_lap(g, cac_tp)
        print(f"KCN không thuộc thành phần lớn nhất ({len(co_lap)}): " +
              ", ".join(g.dinh[u].ten for u in co_lap))
        print(f"Hệ số vòng kappa = {he_so_vong(g):.3f}; hệ số vượt sông tau = {a.tau}")
        for (i, j), ds in cap_tot_nhat(g, cac_tp, song, a.tau).items():
            print(f"\n  Ứng viên C{i + 1}–C{j + 1} (3 phương án rẻ nhất):")
            for e in ds[:3]:
                print(f"    {e['u']}–{e['v']}: thẳng {e['thang']:.2f} km, ước tính "
                      f"{e['dai']:.1f} km, vượt sông: {'có' if e['qua_song'] else 'không'}, "
                      f"chi phí quy đổi {e['chi_phi']:.1f}")
        chinh = de_xuat_tuyen(g, cac_tp, song, a.tau)
        print(f"\nGiai đoạn 1 – cần đúng {len(chinh)} = k − 1 tuyến:")
        for e in chinh:
            print(f"  + {g.dinh[e['u']].ten} – {g.dinh[e['v']].ten}: ≈ {e['dai']:.1f} km")
        print(f"  Tổng ≈ {sum(e['dai'] for e in chinh):.1f} km")
        du_phong = de_xuat_du_phong(g, cac_tp, song, chinh, a.tau)
        print("Giai đoạn 2 – tuyến dự phòng (khuyến nghị thêm):")
        for e in du_phong:
            print(f"  + {g.dinh[e['u']].ten} – {g.dinh[e['v']].ten}: ≈ {e['dai']:.1f} km")

    tieu_de("5. CẠNH CẦU VÀ ĐỈNH KHỚP (phân tích độ tin cậy)")

    def bao_cao(nhan):
        cau, khop = cau_va_khop(g)
        print(f"{nhan}: cầu = {cau}; khớp = {khop}")

    bao_cao("Hiện trạng")
    if not a.no_plot:
        try:
            from ve_do_thi import ve_ban_do, ve_cay, ve_ma_tran
        except ImportError:
            print("\n(Chưa cài matplotlib nên bỏ qua phần vẽ hình.)")
        else:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            ve_ban_do(g, cac_tp, song, out / "ban_do_thanh_phan.png")
            ve_ban_do(g, cac_tp, song, out / "ban_do_de_xuat.png", chinh, du_phong)
            ve_cay(g, s, *cay["BFS"], out / "cay_bfs.png", ten="BFS")
            ve_cay(g, s, *cay["DFS"], out / "cay_dfs.png", mau="#6a3d9a", ten="DFS")
            ve_ma_tran(g, cac_tp, out / "ma_tran_ke.png")
            print(f"\nĐã lưu hình vào thư mục: {out}")

    for nhan, ds in (("Sau giai đoạn 1", chinh), ("Sau giai đoạn 2", du_phong)):
        if ds:
            for e in ds:
                g.them_canh(e["u"], e["v"], round(e["dai"], 1))
            print(f"{nhan}: số thành phần = {len(thanh_phan_lien_thong(g))}")
            bao_cao(nhan)


if __name__ == "__main__":
    main()
