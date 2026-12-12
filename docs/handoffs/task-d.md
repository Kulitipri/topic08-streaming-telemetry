# Task D · SNMP và thực nghiệm
Ngày 12/12/2026 · Codex tổng hợp từ phiên lab của nhóm · Đề xuất FAIL.

## 1. Mục tiêu
So Δcùng interface/counter trên bốn cửa sổ có mẫu gốc.

## 2. Đã hoàn thành
Exporter chính dùng if_mib; script thu mẫu và tính CSV. evidence/phase-d/rehearsal.txt, experiments/results/rehearsal.csv xác minh một lần RX cổng 1/1.

## 3. Chưa hoàn thành
Chưa có bộ raw bốn cửa sổ của cấu hình tích hợp.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
docker-compose.yml, configs/prometheus/prometheus.yml, scripts/experiment.*, experiments/. Commit liên quan trong gói Git: 98beede, b07bfe2. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
T-D1: thử chiều thuận, Δ = 26.183.858 B mỗi nguồn. Bộ test bốn cửa sổ chờ chạy ./scripts/experiment.sh.

## 8. Blocker
12/12: phiên đóng gói bị từ chối truy cập socket OrbStack. Không thể xác nhận lần chạy mới qua VM.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Chưa có bộ raw bốn cửa sổ của cấu hình tích hợp.

## 11. Cần quyết định
Nghiệm thu sau khi CSV và JSON cùng run có đủ cả hai cổng, hai hướng.

## 12. Kết luận
FAIL — Chưa có bộ raw bốn cửa sổ của cấu hình tích hợp.
