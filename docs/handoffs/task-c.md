# Task C · Dashboard và cảnh báo
Ngày 12/12/2026 · Codex tổng hợp từ phiên lab của nhóm · Đề xuất PASS WITH LIMITATIONS.

## 1. Mục tiêu
Hướng RX/TX đúng, cảnh báo firing và phục hồi.

## 2. Đã hoàn thành
evidence/phase-c/iperf.txt, grafana-2314.jpg, grafana-2318.jpg; phase-d/rehearsal.txt có hai lần firing. Hai rule và đồ thị ALERTS đã đưa vào repo.

## 3. Chưa hoàn thành
Chụp rule inactive và đồ thị ALERTS trên stack tích hợp; lưu JSON sau phục hồi.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
grafana/dashboards/topic08.json, configs/prometheus/alerts.yml. Commit liên quan trong gói Git: cc8d4da, 98beede. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
T-C1: iperf3 hai chiều khoảng 4,01 Mbit/s. T-C2: trong rehearsal, LuuLuongCao ở cổng 1/1, CongRouterBiNgat ở 1/2; truy vấn sau phục hồi rỗng.

## 8. Blocker
12/12: phiên đóng gói bị từ chối truy cập socket OrbStack. Không thể xác nhận lần chạy mới qua VM.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Chụp rule inactive và đồ thị ALERTS trên stack tích hợp; lưu JSON sau phục hồi.

## 11. Cần quyết định
Duyệt bằng chứng khi có run mới.

## 12. Kết luận
PASS WITH LIMITATIONS — Chụp rule inactive và đồ thị ALERTS trên stack tích hợp; lưu JSON sau phục hồi.
