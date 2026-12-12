# Task B · Telemetry pipeline
Ngày 12/12/2026 · Codex tổng hợp từ phiên lab của nhóm · Đề xuất PASS WITH LIMITATIONS.

## 1. Mục tiêu
Chứng minh có mẫu từ router tới Grafana.

## 2. Đã hoàn thành
evidence/phase-b/rates.txt và evidence/phase-c/grafana-2314.jpg hiển thị hai cổng có dữ liệu.

## 3. Chưa hoàn thành
Lưu thêm JSON truy vấn datasource sau lần triển khai mới.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
configs/gnmic/, configs/prometheus/, grafana/provisioning/. Commit liên quan trong gói Git: cc8d4da. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
T-B: so chuỗi rate từ Prometheus với ảnh Grafana; collect.sh truy vấn datasource proxy và xác minh cả hai cổng.

## 8. Blocker
12/12: phiên đóng gói bị từ chối truy cập socket OrbStack. Không thể xác nhận lần chạy mới qua VM.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Lưu thêm JSON truy vấn datasource sau lần triển khai mới.

## 11. Cần quyết định
Xác nhận phiên bản tích hợp sau collect.sh.

## 12. Kết luận
PASS WITH LIMITATIONS — Lưu thêm JSON truy vấn datasource sau lần triển khai mới.
