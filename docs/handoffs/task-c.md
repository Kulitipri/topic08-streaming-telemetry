# Task C · Dashboard và cảnh báo

## Cập nhật bàn giao ngày 14/12/2026

Đã bổ sung ảnh và video. Lưu lượng cao firing trên 1/1 khi thuận và 1/2 khi ngược, sau đó inactive. Tắt cổng 1/2 lúc 04:36:29 UTC, ghi nhận firing lúc 04:36:45, bật lại lúc 04:36:53 và inactive lúc 04:37:02. Ping lại đạt 3/3. Xem [hồ sơ cuối](final.md) và [ảnh, log](../../evidence/final/README.md).

## Hồ sơ giai đoạn trước

Cập nhật 13/12/2026 sau lần chạy bản tích hợp trên VM topic08 · Đề xuất PASS. Trạng thái cuối do thành viên nghiệm thu quyết định.

## 1. Mục tiêu
Hướng RX/TX đúng, cảnh báo firing và phục hồi.

## 2. Đã hoàn thành
evidence/phase-c/portdown-20261213T140346Z: poll.log, rules-firing.json, rules-recovery.json. Tắt ethernet-1/2 lúc 14:03:46 UTC, CongRouterBiNgat pending sau ~11 s, firing sau ~22 s, inactive ~10 s sau khi bật lại. experiments/raw/20261213T140531805176Z và experiments/results/20261213T140531805176Z.csv: LuuLuongCao firing ở cổng vào cả chiều thuận và ngược (forward.json, reverse.json), recovery.json cả hai rule inactive. iperf3 4,012 Mbit/s mỗi chiều.

## 3. Chưa hoàn thành
Chưa có ảnh chụp Grafana/Prometheus của bản tích hợp; cần chụp khi quay video. Log và JSON đã đủ để truy vết.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
grafana/dashboards/topic08.json, configs/prometheus/alerts.yml. Commit liên quan trong gói Git: cc8d4da, 98beede. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
T-C1: forward-iperf.json, reverse-iperf.json và hướng RX/TX trong CSV. T-C2: evidence/phase-c/portdown-20261213T140346Z/poll.log và recovery.json của thực nghiệm.

## 8. Blocker
12/12: phiên đóng gói không vào được socket OrbStack. 13/12 đã chạy được trên VM. Sau khi VM khởi động lại, lab mất dây eth1 nên start.sh không thông A → B; đã sửa start.sh để tự dựng lại lab khi thiếu dây. collect.sh gọi sai đường dẫn gnmic trong container; đã sửa thành /app/gnmic.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Ngưỡng LuuLuongCao 3 Mbit/s, for 10 s, rate 30 s, đánh giá 5 s; tải demo 4M vượt ngưỡng.

## 11. Cần quyết định
Duyệt bằng chứng khi có run mới.

## 12. Kết luận
PASS — Đủ bằng chứng từ bản tích hợp ngày 13/12.
