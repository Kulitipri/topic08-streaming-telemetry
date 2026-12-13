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
