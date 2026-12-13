# Task D · SNMP và thực nghiệm
Cập nhật 13/12/2026 sau lần chạy bản tích hợp trên VM topic08 · Đề xuất PASS WITH LIMITATIONS. Trạng thái cuối do thành viên nghiệm thu quyết định.

## 1. Mục tiêu
So Δcùng interface/counter trên bốn cửa sổ có mẫu gốc.

## 2. Đã hoàn thành
experiments/raw/20261213T140531805176Z và experiments/results/20261213T140531805176Z.csv: đủ bốn cửa sổ (baseline 60 s, thuận 75 s, ngược 75 s, dừng 60 s), hai cổng, hai hướng, 16 dòng trạng thái ok. Cộng cả lần chạy, ΔgNMI = ΔSNMP đến từng byte trên cả 4 bộ đếm (ví dụ ethernet-1/1 RX 40.361.374 B).

## 3. Chưa hoàn thành
So theo từng cửa sổ lệch theo thời điểm đọc: baseline 0%, thuận ~4,8%, ngược 12–26%, dừng ~88% (giả thuyết: giá trị gNMI cập nhật trễ hơn SNMP vài giây nên phần tải cuối chiều ngược rơi sang cửa sổ dừng; chưa đo riêng độ trễ). Gộp ngược + dừng, chiều tải chính còn lệch ~0,11%. Ngưỡng 5% (DEC-006) chỉ đạt ở cửa sổ thuận.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
docker-compose.yml, configs/prometheus/prometheus.yml, scripts/experiment.*, experiments/. Commit liên quan trong gói Git: 98beede, b07bfe2. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
T-D1: experiment.sh exit 0, mọi kiểm hướng, firing và phục hồi trong script đạt. Dữ liệu gốc experiments/raw/20261213T140531805176Z và experiments/results/20261213T140531805176Z.csv.

## 8. Blocker
12/12: phiên đóng gói không vào được socket OrbStack. 13/12 đã chạy được trên VM. Sau khi VM khởi động lại, lab mất dây eth1 nên start.sh không thông A → B; đã sửa start.sh để tự dựng lại lab khi thiếu dây. collect.sh gọi sai đường dẫn gnmic trong container; đã sửa thành /app/gnmic.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Khi báo cáo, so trên cửa sổ có biên rơi vào lúc không tải, hoặc giải thích độ trễ cập nhật của mỗi nguồn; không kết luận nguồn nào nhanh hơn khi chưa đo riêng độ trễ.

## 11. Cần quyết định
Nghiệm thu sau khi CSV và JSON cùng run có đủ cả hai cổng, hai hướng.

## 12. Kết luận
PASS WITH LIMITATIONS — So theo từng cửa sổ lệch theo thời điểm đọc: baseline 0%, thuận ~4,8%, ngược 12–26%, dừng ~88% (giả thuyết: giá trị gNMI cập nhật trễ hơn SNMP vài giây nên phần tải cuối chiều ngược rơi sang cửa sổ dừng; chưa đo riêng độ trễ). Gộp ngược + dừng, chiều tải chính còn lệch ~0,11%. Ngưỡng 5% (DEC-006) chỉ đạt ở cửa sổ thuận.
