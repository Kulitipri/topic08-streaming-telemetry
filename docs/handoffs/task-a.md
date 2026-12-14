# Task A · Hạ tầng và RPC

## Cập nhật bàn giao ngày 14/12/2026

Trên topic08, traceroute qua 10.10.1.1, ping 3/3, Capabilities và Get thành công. STREAM trả bốn mẫu cách nhau 5 giây qua TLS đã xác minh. Xem [hồ sơ cuối](final.md) và [ảnh, log](../../evidence/final/README.md).

## Hồ sơ giai đoạn trước

Cập nhật 13/12/2026 sau lần chạy bản tích hợp trên VM topic08 · Đề xuất PASS. Trạng thái cuối do thành viên nghiệm thu quyết định.

## 1. Mục tiêu
G1–G5: DUT, đường dữ liệu, RPC, IF-MIB và hướng traffic.

## 2. Đã hoàn thành
evidence/run-20261213T141045Z-FPu8gl: capabilities.txt (gNMI 0.10.0, model srl_nokia-interfaces), get.json, stream.txt (4 update cách 5 s, mỗi update một timestamp) tại 172.20.8.11; route.txt (10.10.2.10 qua 10.10.1.1, eth1); ifName.txt (16382 = ethernet-1/1, 49150 = ethernet-1/2); environment.txt (storage driver, Docker root, image). G5 xem CSV thực nghiệm task D. Bằng chứng pilot cũ giữ nguyên ở evidence/phase-a.

## 3. Chưa hoàn thành
Không còn hạng mục của G1–G5. Chưa thử trên máy thứ hai.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
lab/, scripts/collect.sh. Commit liên quan trong gói Git: 59ebf02. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
T-A1: route.txt, ping.txt. T-A2/T-A3: capabilities.txt, get.json, stream.txt. T-A4: ifName.txt. G5: experiments/raw/20261213T140531805176Z và experiments/results/20261213T140531805176Z.csv, cổng vào có RX lớn hơn TX ở cả hai chiều.

## 8. Blocker
12/12: phiên đóng gói không vào được socket OrbStack. 13/12 đã chạy được trên VM. Sau khi VM khởi động lại, lab mất dây eth1 nên start.sh không thông A → B; đã sửa start.sh để tự dựng lại lab khi thiếu dây. collect.sh gọi sai đường dẫn gnmic trong container; đã sửa thành /app/gnmic.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Địa chỉ 172.20.8.11, cổng ethernet-1/1 (ifIndex 16382), ethernet-1/2 (ifIndex 49150), chu kỳ sample 5 s.

## 11. Cần quyết định
Xác nhận GO và G1–G5 tại 172.20.8.11.

## 12. Kết luận
PASS — Đủ bằng chứng từ bản tích hợp ngày 13/12.
