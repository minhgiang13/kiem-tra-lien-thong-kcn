# Kiểm tra tính liên thông mạng đường bộ kết nối các khu công nghiệp

Bài tập lớn môn Cấu trúc rời rạc, đề tài 1 (BFS/DFS).

Ứng dụng đọc dữ liệu mạng đường từ tệp CSV, duyệt đồ thị bằng BFS và DFS, tìm các
thành phần liên thông, chỉ ra khu công nghiệp bị cô lập và đề xuất tuyến đường bổ sung.

## Chạy giao diện

Cần Python 3.8 trở lên, **không cần cài thêm thư viện**.

    python app.py                  # tự mở trình duyệt tại http://127.0.0.1:8000
    python app.py --port 8080      # đổi cổng nếu 8000 đang bận
    python app.py --no-browser     # không tự mở trình duyệt

Trên một số máy dùng lệnh `python3` hoặc `py` thay cho `python`. Dừng bằng `Ctrl + C`.

| Thẻ | Chức năng |
|---|---|
| Tổng quan | Sơ đồ tô màu theo thành phần liên thông, danh sách KCN bị cô lập |
| Duyệt BFS / DFS | Chạy từng bước, xem hàng đợi hoặc ngăn xếp, cây duyệt |
| Đề xuất tuyến | Tuyến ưu tiên, tuyến dự phòng, đổi hệ số vượt sông, cạnh cầu, đỉnh khớp |
| Đóng / thêm đường | Mô phỏng sự cố hoặc phương án đầu tư |

Nút **Nạp CSV…** để dùng dữ liệu khác, **Xuất kết quả** để lưu ra tệp văn bản.

## Chạy bằng dòng lệnh

    python main.py                     # xuất phát từ K01, lưu hình vào ket_qua/
    python main.py --start K08         # chọn đỉnh xuất phát
    python main.py --vet               # in vết hàng đợi BFS và ngăn xếp DFS
    python main.py --tau 1.5           # đổi hệ số chi phí vượt sông
    python main.py --no-plot           # không vẽ hình

    # ví dụ trong hình của đề (mạng liên thông)
    python main.py --nodes data/vidu_nodes.csv --edges data/vidu_edges.csv --river none
    # minh hoạ kiểm tra dữ liệu sai
    python main.py --edges data/vidu_canh_loi.csv

Việc lưu hình cần matplotlib (`pip install matplotlib`). Chưa cài thì chương trình
vẫn chạy và bỏ qua phần vẽ.

## Kiểm thử và đo hiệu năng

    python -m unittest kiem_thu -v     # 23 kiểm thử
    python do_hieu_nang.py             # đo thời gian chạy (ghi hieu_nang.csv)

Một kiểm thử đối chiếu với NetworkX chỉ chạy khi đã cài `networkx`, nếu không sẽ được bỏ qua.

## Định dạng dữ liệu đầu vào

- Tệp đỉnh: `code,name,type,x,y` với `type` là `kcn`, `nutgiao` hoặc `cang`; toạ độ tính bằng km.
- Tệp cạnh: `u,v,length_km`.
- Tệp sông (không bắt buộc): `x,y`, là các điểm của đường gấp khúc mô phỏng sông.

## Cấu trúc thư mục

| Tệp | Nội dung |
|---|---|
| `do_thi.py` | Lớp đồ thị (danh sách kề), đọc và kiểm tra CSV |
| `thuat_toan.py` | BFS, DFS, thành phần liên thông, đề xuất tuyến (Kruskal), cạnh cầu và đỉnh khớp (Tarjan) |
| `app.py`, `web/index.html` | Máy chủ cục bộ và giao diện |
| `main.py`, `ve_do_thi.py` | Chạy dòng lệnh và vẽ hình |
| `kiem_thu.py`, `do_hieu_nang.py` | Kiểm thử, đo hiệu năng |
| `data/` | Dữ liệu chính, ví dụ trong đề, tệp sai để minh hoạ |

Dữ liệu trong `data/` là dữ liệu mô phỏng, không phải số liệu khảo sát.
