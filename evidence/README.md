# Nguồn bằng chứng
Ngày và giờ nêu dưới đây dùng giờ Việt Nam. Các tệp ngày 11/12/2026 được khôi phục từ đầu ra lệnh và ảnh màn hình trong phiên Claude trên chính máy triển khai. Đã bỏ phần đường dẫn phiên, kiểm tra GitHub và log ngoài phạm vi. Không tái tạo số liệu. Các mốc UTC bên trong log được giữ nguyên.

| Tệp | Nguồn và phạm vi |
|---|---|
| phase-a/host.txt | Khảo sát Mac ngày 11/12 trước khi cài |
| phase-a/pilot-rpc-ifmib.txt | Lab pilot; DUT 172.20.20.4, STREAM 2 s. Repo cuối dùng 172.20.8.11, chu kỳ 5 s |
| phase-b/rates.txt | Kết quả Prometheus truy vấn chuỗi RX/TX ở lab chính sau khi test hai chiều |
| phase-c/iperf.txt và grafana-*.jpg | Hai đầu ra receiver và hai ảnh dashboard lab chính lúc 23:14, 23:18 |
| phase-d/rehearsal.txt | Lệnh thử ở các container giám sát tạm trên VM chính, DUT của lab chính. Có targets UP, ifIndex, alert và số đọc. Dòng trống sau ngừng tải là truy vấn ALERTS không có kết quả, không phải số đo bằng 0 |
| phase-e/restart.txt | Bản trước khi bổ sung SNMP/rule trong Compose; start, stop/start, kiểm tra cổng và mất nguồn telemetry |
| ../experiments/results/rehearsal.csv | Phép trừ từ giá trị đầu/cuối trong phase-d/rehearsal.txt. Timestamp là thời điểm truy vấn. Chưa đủ bốn cửa sổ có đầy đủ mẫu scrape |
| run-* | collect.sh sinh trên VM khi chạy mới. Các tệp mang timestamp của lần chạy thực |
| run-20261213T141045Z-FPu8gl | collect.sh trên bản tích hợp ngày 13/12, 21:10 giờ VN: RPC tại 172.20.8.11, ifName, targets, truy vấn Grafana |
| phase-c/portdown-20261213T140346Z | Thử CongRouterBiNgat ngày 13/12: tắt rồi bật ethernet-1/2, trạng thái rule mỗi 5 s (giờ UTC trong log) |
| ../experiments/raw/20261213T140531805176Z | experiment.sh trên bản tích hợp ngày 13/12: bốn cửa sổ, JSON gốc, iperf3, firing và phục hồi; CSV cùng mã ở experiments/results |
| run-20261213T143431Z-3PStyP | Lần thu thứ hai sau khi giới hạn thời gian ngay trong container, có 4 timestamp STREAM và 10 chuỗi trạng thái/byte/gói qua Grafana. |
| ../experiments/raw/20261213T143454816167Z | Lần đo sau khi đợi cả hai scrape qua biên cuối. Bảng CSV cùng mã tái tạo được từ Prometheus trên đủ 16 dòng. |
| [Dữ liệu gốc 20261214T024629779991Z](../experiments/raw/20261214T024629779991Z/) | [CSV lần 1 ngày 14/12](../experiments/results/20261214T024629779991Z.csv) có 8/8 dòng tải dưới 5%, cao nhất 0,01879%. |
| [Dữ liệu gốc 20261214T025244284948Z](../experiments/raw/20261214T025244284948Z/) | [CSV lần 2 ngày 14/12](../experiments/results/20261214T025244284948Z.csv) có 8/8 dòng tải dưới 5%, cao nhất 0%. |
| [Dữ liệu gốc 20261214T025903894253Z](../experiments/raw/20261214T025903894253Z/) | [CSV lần 3 ngày 14/12](../experiments/results/20261214T025903894253Z.csv) có 8/8 dòng tải dưới 5%, cao nhất 0,00018%. |

[Phép đọc SNMPv3 trực tiếp](../experiments/raw/20261214T024629779991Z/snmp-direct.csv) chỉ thực hiện trong lần 1, mỗi 2 giây trên bộ đếm nhận của hai cổng vật lý. Hai lần còn lại dùng hệ giám sát sẵn có. Xem [bảng đối chiếu và giới hạn](../docs/handoffs/task-d.md).

## Bản tích hợp ngày 14/12/2026

[Danh mục 32 ảnh, log, mã thoát và JSON theo kịch bản](final/README.md) · [Video 5 phút 48 giây](../docs/demo-final.mp4) · [Bàn giao](../docs/handoffs/final.md).

Lần thu [11:29:47](run-20261214T042947Z-Mer8uo/) có RPC, route, ping, SNMP, metrics, targets và truy vấn Grafana. Lần [11:38:27](run-20261214T043827Z-fK6LmX/) kiểm lại sau phục hồi. Đây là giờ Việt Nam, mã thư mục dùng UTC.

[Bảng năm lượt gốc](../docs/handoffs/task-d.md#tổng-hợp-năm-lượt-gốc) liên kết từng CSV với JSON và iperf3 hai chiều. [JSON lúc 11:30:23](../experiments/raw/20261214T043023939243Z/) và [CSV tương ứng](../experiments/results/20261214T043023939243Z.csv) là lượt kiểm tra tích hợp bổ sung, tách khỏi mẫu năm lượt.
