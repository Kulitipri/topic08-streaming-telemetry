# Task B · Telemetry pipeline

## Cập nhật bàn giao ngày 14/12/2026

Hai target UP, /metrics và Grafana có đủ mười chuỗi của hai cổng. SNMPv3 dùng authPriv. Grafana trả HTTP 401 khi chưa đăng nhập và datasource trả OK khi đã xác thực. Xem [hồ sơ cuối](final.md) và [ảnh, log](../../evidence/final/README.md).

## Hồ sơ giai đoạn trước

Cập nhật 13/12/2026 sau lần chạy bản tích hợp trên VM topic08 · Đề xuất PASS. Trạng thái cuối do thành viên nghiệm thu quyết định.

## 1. Mục tiêu
Chứng minh có mẫu từ router tới Grafana.

## 2. Đã hoàn thành
evidence/run-20261213T141045Z-FPu8gl/metrics.txt (mẫu srl_interface_* từ /metrics), targets.json (gnmic, snmp UP), grafana-query.json (truy vấn qua datasource Grafana trả hai cổng). Bằng chứng cũ: evidence/phase-b/rates.txt, phase-c/grafana-2314.jpg.

## 3. Chưa hoàn thành
Không còn.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
configs/gnmic/, configs/prometheus/, grafana/provisioning/. Commit liên quan trong gói Git: cc8d4da. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
T-B: collect.sh chạy hết, bước kiểm trong script đạt: hai target UP, Grafana trả ethernet-1/1 và ethernet-1/2.

## 8. Blocker
12/12: phiên đóng gói không vào được socket OrbStack. 13/12 đã chạy được trên VM. Sau khi VM khởi động lại, lab mất dây eth1 nên start.sh không thông A → B; đã sửa start.sh để tự dựng lại lab khi thiếu dây. collect.sh gọi sai đường dẫn gnmic trong container; đã sửa thành /app/gnmic.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Metric gNMI: srl_interface_statistics_{in,out}_octets, srl_interface_oper_state; metric SNMP: ifHCInOctets, ifHCOutOctets theo ifName.

## 11. Cần quyết định
Xác nhận phiên bản tích hợp sau collect.sh.

## 12. Kết luận
PASS — Đủ bằng chứng từ bản tích hợp ngày 13/12.
