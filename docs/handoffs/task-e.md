# Task E · Đóng gói và bàn giao
Ngày 12/12/2026 · Codex tổng hợp từ phiên lab của nhóm · Đề xuất PASS WITH LIMITATIONS.

## 1. Mục tiêu
Có cấu hình, hướng dẫn, gói Git và kiểm tra tái áp dụng.

## 2. Đã hoàn thành
README, các script, sổ quyết định, hướng dẫn demo, bằng chứng lần bật lại trước tích hợp tại evidence/phase-e/restart.txt.

## 3. Chưa hoàn thành
Xác minh tái áp dụng bản có SNMP trên VM, thu log. Chưa thử máy thứ hai.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
README.md, scripts/, docs/, evidence/, experiments/. Commit liên quan trong gói Git: 59ebf02, cc8d4da, 98beede, b07bfe2. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
T-E1: bản cũ stop/start và start lần hai đều rc=0. Bản tích hợp cần start.sh → collect.sh, lặp lại không xóa dữ liệu.

## 8. Blocker
12/12: phiên đóng gói bị từ chối truy cập socket OrbStack. Không thể xác nhận lần chạy mới qua VM.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Xác minh tái áp dụng bản có SNMP trên VM, thu log. Chưa thử máy thứ hai.

## 11. Cần quyết định
Hai thành viên duyệt hồ sơ, tự viết báo cáo và xác nhận nơi nộp.

## 12. Kết luận
PASS WITH LIMITATIONS — Xác minh tái áp dụng bản có SNMP trên VM, thu log. Chưa thử máy thứ hai.
