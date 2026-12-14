# Task E · Đóng gói và bàn giao

## Cập nhật bàn giao ngày 14/12/2026

Đã thử trên VM Ubuntu mới cùng Mac với bộ công cụ và image cục bộ. Setup, start, collect, stop, start và stop đều exit 0. Chưa kiểm trình cài tự tải từ Internet hoặc máy thứ hai. GitHub gần nhất khi kiểm là 5b09b28. Bản nộp xác định theo SHA sau khi chủ repo duyệt commit. Không dùng bundle cũ làm bản nộp. Xem [hồ sơ cuối](final.md) và [ảnh, log](../../evidence/final/README.md).

## Hồ sơ giai đoạn trước

Cập nhật 13/12/2026 sau lần chạy bản tích hợp trên VM topic08 · Đề xuất PASS WITH LIMITATIONS. Trạng thái cuối do thành viên nghiệm thu quyết định.

## 1. Mục tiêu
Có cấu hình, hướng dẫn, gói Git và kiểm tra tái áp dụng.

## 2. Đã hoàn thành
README, script, sổ quyết định, hướng dẫn demo. 13/12: start.sh chạy được sau khi VM khởi động lại (tự dựng lại lab, bật thêm snmp-exporter, promtool kiểm cấu hình, nạp 2 rule), collect.sh và experiment.sh chạy hết trên bản tích hợp.

## 3. Chưa hoàn thành
Chưa thử trên máy thứ hai. Bản Git đã push ngày 13/12 kết thúc ở `1cd5e1a`. Gói offline trong delivery/ hiện chỉ tới `5a42412` ngày 12/12.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
README.md, scripts/, docs/, evidence/, experiments/. Commit liên quan trong gói Git: 59ebf02, cc8d4da, 98beede, b07bfe2. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
Đã đổi chu kỳ collector từ 5 s sang 8 s rồi về 5 s trên VM. Cả hai lần start.sh đều hoàn tất, SubscribeRequest ghi nhận đúng chu kỳ. Prometheus và SNMP exporter giữ cùng container.

T-E1: start.sh exit 0 sau khi VM khởi động lại; evidence/run-20261213T141045Z-FPu8gl và experiments/raw/20261213T140531805176Z và experiments/results/20261213T140531805176Z.csv sinh từ stack vừa dựng lại.

## 8. Blocker
12/12: phiên đóng gói không vào được socket OrbStack. 13/12 đã chạy được trên VM. Sau khi VM khởi động lại, lab mất dây eth1 nên start.sh không thông A → B; đã sửa start.sh để tự dựng lại lab khi thiếu dây. collect.sh gọi sai đường dẫn gnmic trong container; đã sửa thành /app/gnmic.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Sửa 13/12: scripts/start.sh (dựng lại lab khi host mất eth1), scripts/collect.sh (/app/gnmic).

## 11. Cần quyết định
Hai thành viên duyệt hồ sơ, tự viết báo cáo và xác nhận nơi nộp.

## 12. Kết luận
PASS WITH LIMITATIONS — Chưa thử trên máy thứ hai. Bản Git đã push ngày 13/12 kết thúc ở `1cd5e1a`. Gói offline trong delivery/ hiện chỉ tới `5a42412` ngày 12/12.

## Kết luận cập nhật ngày 14/12

Các mã Git và giới hạn ở mục 12 phản ánh hồ sơ ngày 13/12. [Bản bàn giao](final.md) ghi trạng thái mới. Trên VM riêng cùng Mac, hai lần dừng đều giữ volume và lần khởi động xen giữa đã qua kiểm tra sẵn sàng. [Nhật ký](../../evidence/final/README.md) phân biệt lỗi chuẩn bị và kết quả sáu script. Quét lịch sử không phát hiện mật khẩu đang dùng. Cần giữ riêng .env và không phát hành bundle cũ.
