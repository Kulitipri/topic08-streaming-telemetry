# Task D · SNMP và thực nghiệm
Cập nhật 13/12/2026 sau lần chạy bản tích hợp trên VM topic08 · Đề xuất PASS WITH LIMITATIONS. Trạng thái cuối do thành viên nghiệm thu quyết định.

## 1. Mục tiêu
So Δcùng interface/counter trên bốn cửa sổ có mẫu gốc.

## 2. Đã hoàn thành
experiments/raw/20261213T140531805176Z và experiments/results/20261213T140531805176Z.csv: đủ bốn cửa sổ (baseline 60 s, thuận 75 s, ngược 75 s, dừng 60 s), hai cổng, hai hướng, 16 dòng trạng thái ok. Tổng trong CSV gốc bằng nhau trên bốn bộ đếm. Khi truy vấn lại Prometheus tại cùng các mốc sau khi scrape hoàn tất, hai bộ đếm TX phía SNMP tăng thêm 191 B mỗi bộ ở pha dừng. Kết luận bằng nhau đến từng byte chỉ áp dụng cho bản chụp ban đầu.

## 3. Chưa hoàn thành
Trong CSV gốc, độ lệch là 0% ở nền, khoảng 4,8% ở chiều thuận, 12–26% ở chiều ngược và khoảng 88% ở pha dừng. Khi đang tải, nhiều giá trị SNMP giữ nguyên qua bốn lần scrape 5 s. Timestamp scrape và thời điểm bộ đếm thay đổi có thể khác nhau. Chưa đo riêng độ trễ của từng nguồn.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
docker-compose.yml, configs/prometheus/prometheus.yml, scripts/experiment.*, experiments/. Commit liên quan trong gói Git: 98beede, b07bfe2. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
T-D1: experiment.sh exit 0, mọi kiểm hướng, firing và phục hồi trong script đạt. Dữ liệu gốc experiments/raw/20261213T140531805176Z và experiments/results/20261213T140531805176Z.csv.

Lần kiểm lại `20261213T143454816167Z` dùng bản sửa đợi scrape qua biên. Truy vấn lại bốn cửa sổ trong Prometheus tái tạo đủ timestamp, số byte và trạng thái của cả 16 dòng CSV. Trong 30 giây cuối pha dừng, hai nguồn đều ghi nhận RX 0 bit/s, TX xấp xỉ 51 bit/s mỗi cổng, tương đương nền. Hai dòng RX nền có mức tăng bằng 0 nên để trống tỷ lệ. Sai lệch từng cửa sổ vẫn phụ thuộc nhịp cập nhật của mỗi nguồn.

## 8. Blocker
12/12: phiên đóng gói không vào được socket OrbStack. 13/12 đã chạy được trên VM. Sau khi VM khởi động lại, lab mất dây eth1 nên start.sh không thông A → B; đã sửa start.sh để tự dựng lại lab khi thiếu dây. collect.sh gọi sai đường dẫn gnmic trong container; đã sửa thành /app/gnmic.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Khi báo cáo, so trên cửa sổ có biên rơi vào lúc không tải, hoặc giải thích độ trễ cập nhật của mỗi nguồn; không kết luận nguồn nào nhanh hơn khi chưa đo riêng độ trễ.

## 11. Cần quyết định
Nghiệm thu sau khi CSV và JSON cùng run có đủ cả hai cổng, hai hướng.

## 12. Kết luận
PASS WITH LIMITATIONS — Số liệu đủ để so hướng tải và mức tăng byte quan sát được. Cần giữ các mốc scrape và giới hạn về nhịp cập nhật khi diễn giải sai lệch từng pha.
