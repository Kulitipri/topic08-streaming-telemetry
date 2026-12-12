# Task A · Hạ tầng và RPC
Ngày 12/12/2026 · Codex tổng hợp từ phiên lab của nhóm · Đề xuất PASS WITH LIMITATIONS.

## 1. Mục tiêu
G1–G5: DUT, đường dữ liệu, RPC, IF-MIB và hướng traffic.

## 2. Đã hoàn thành
evidence/phase-a/host.txt, pilot-rpc-ifmib.txt; ảnh và rates của lab chính.

## 3. Chưa hoàn thành
Khảo sát mới image store, route, bộ RPC có timestamp riêng trên địa chỉ cuối.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
lab/, scripts/collect.sh. Commit liên quan trong gói Git: 59ebf02. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
T-A1..A4: pilot chạy iperf3 qua DUT, nhận Capabilities/Get/STREAM, ifName. Ghi địa chỉ pilot tách biệt; collect.sh thu tại lab cuối.

## 8. Blocker
12/12: phiên đóng gói bị từ chối truy cập socket OrbStack. Không thể xác nhận lần chạy mới qua VM.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Khảo sát mới image store, route, bộ RPC có timestamp riêng trên địa chỉ cuối.

## 11. Cần quyết định
Xác nhận GO và G1–G5 tại 172.20.8.11.

## 12. Kết luận
PASS WITH LIMITATIONS — Khảo sát mới image store, route, bộ RPC có timestamp riêng trên địa chỉ cuối.
