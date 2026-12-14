# Task D · SNMP và thực nghiệm

## Cập nhật bàn giao ngày 14/12/2026

Lượt kiểm tra script lúc 04:30 UTC có mã riêng 20261214T043023939243Z, exit 0 và chờ 36,0 rồi 41,1 giây. Lượt này nằm ngoài thống kê năm lượt gốc. Xem [hồ sơ cuối](final.md) và [ảnh, log](../../evidence/final/README.md).

## Tổng hợp năm lượt gốc

Mã lượt dẫn tới JSON từng pha, gồm mốc đầu và cuối theo giây Unix. CSV ghi các mốc mẫu thực mỗi nguồn. Cột tốc độ lấy từ `end.sum_received.bits_per_second` trong hai tệp iperf3, chia 10⁶. Mỗi lượt có 16 dòng, trong đó tám dòng thuộc hai pha tải. Dấu — ở đối chứng nghĩa là lượt cũ chưa ghi riêng load_end.

| Lượt UTC và JSON | CSV | Thuận / ngược (Mbit/s) | Dưới 5% khi chốt ngay | Dưới 5% theo CSV | Lệch tải tối đa theo CSV |
|---|---|---:|---:|---:|---:|
| [20261213T140531805176Z](../../experiments/raw/20261213T140531805176Z/) | [CSV](../../experiments/results/20261213T140531805176Z.csv) | 4,0124 / 4,0125 | — | 4/8 | 26,33076% |
| [20261213T143454816167Z](../../experiments/raw/20261213T143454816167Z/) | [CSV](../../experiments/results/20261213T143454816167Z.csv) | 4,0124 / 4,0125 | — | 2/8 | 67,03355% |
| [20261214T024629779991Z](../../experiments/raw/20261214T024629779991Z/) | [CSV](../../experiments/results/20261214T024629779991Z.csv) | 4,0123 / 4,0124 | 0/8 | 8/8 | 0,01879% |
| [20261214T025244284948Z](../../experiments/raw/20261214T025244284948Z/) | [CSV](../../experiments/results/20261214T025244284948Z.csv) | 4,0125 / 4,0125 | 4/8 | 8/8 | 0,00000% |
| [20261214T025903894253Z](../../experiments/raw/20261214T025903894253Z/) | [CSV](../../experiments/results/20261214T025903894253Z.csv) | 4,0124 / 4,0124 | 4/8 | 8/8 | 0,00018% |

[Log đối chiếu](../../evidence/final/replay.log) theo thứ tự mã, số dòng dưới 5%, độ lệch lớn nhất (%), tốc độ nhận hai chiều (Mbit/s), thời gian chờ hai chiều (giây), số dòng dưới 5% và độ lệch lớn nhất khi chốt ngay. Hai số 0 cuối của lượt 13/12 là giá trị mặc định khi không có load_end, không dùng để so sánh. Giữ nguyên cả hai lần đo cũ.

## Phân tích ba lượt gốc và lịch sử thử nghiệm

Cập nhật 14/12/2026 sau ba lần chạy bản tích hợp trên VM topic08 · Đề xuất PASS WITH LIMITATIONS. Trạng thái cuối do thành viên nghiệm thu quyết định.

## 1. Mục tiêu
So sánh mức tăng bộ đếm byte (Δ) trên cùng cổng và hướng trong bốn pha. RX là nhận, TX là gửi.

## 2. Đã hoàn thành

Ngày 14/12/2026, cả **24/24 dòng có tải** dưới 5%. Mỗi lần phát 4 Mbit/s trong 75 giây mỗi chiều. Mỗi dòng so sánh tổng byte của một cổng và hướng sau khi chờ ổn định. Tỷ lệ dưới đây làm tròn đến năm chữ số thập phân.

[CSV ngày 13/12](../../experiments/results/20261213T143454816167Z.csv) · [CSV lần 1](../../experiments/results/20261214T024629779991Z.csv) · [CSV lần 2](../../experiments/results/20261214T025244284948Z.csv) · [CSV lần 3](../../experiments/results/20261214T025903894253Z.csv)

| Pha | Cổng | Hướng | 13/12 | Lần 1 | Lần 2 | Lần 3 |
|---|---|---|---:|---:|---:|---:|
| Thuận | ethernet-1/1 | RX | 5,92577% | 0% | 0% | 0% |
| Thuận | ethernet-1/1 | TX | 5,6154% | 0,01777% | 0% | 0% |
| Thuận | ethernet-1/2 | RX | 5,6175% | 0% | 0% | 0% |
| Thuận | ethernet-1/2 | TX | 5,92565% | 0,00048% | 0% | 0% |
| Ngược | ethernet-1/1 | RX | 67,03355% | 0% | 0% | 0% |
| Ngược | ethernet-1/1 | TX | 1,64482% | 0,00048% | 0% | 0% |
| Ngược | ethernet-1/2 | RX | 1,63636% | 0% | 0% | 0,00018% |
| Ngược | ethernet-1/2 | TX | 65,93547% | 0,01879% | 0% | 0% |

Mức lệch lớn nhất trong ba lần mới ở TX cổng 1/2 pha ngược lần 1. gNMI ghi 1.016.585 byte và SNMP ghi 1.016.776 byte, chênh 191 byte (0,01879%). Ở RX cổng 1/1 pha ngược, mức lệch 67,03% ngày 13/12 về 0% cả ba lần.

**Nguyên nhân và cách xử lý.** Bộ đếm RX qua SNMP đổi khoảng 20 giây một lần khi đọc trực tiếp lúc có tải. Dù Prometheus đọc mỗi 5 giây, byte có thể được ghi nhận sang pha sau nếu chuyển pha ngay. Script chờ từng chuỗi về mức nền trong dung sai 1 kbit/s trên 30 giây trước khi chốt. Khoảng chờ quan sát được là 41–51 giây. [Cách đo và đối chứng](../architecture.md#so-sánh-thực-nghiệm) giải thích vì sao chỉ đợi Prometheus đọc qua biên vẫn có thể lệch.

**Phạm vi.** Mỗi lần có 16 dòng, gồm tám dòng tải và tám dòng nền hoặc dừng. Trong 24 dòng nền và dừng của ba lần, 13 dòng lệch 0%, chín dòng có ΔgNMI bằng 0 nên không tính tỷ lệ, hai dòng RX nền lần 1 lệch 100% (70 byte so với 140 byte). Các dòng này được giữ trong CSV.

Xem [hướng dẫn đọc kết quả từng bước](../architecture.md#hướng-dẫn-đọc-kết-quả-từng-bước) để tự tính lại một dòng CSV từ JSON, kiểm tra nhịp cập nhật SNMP và hiểu điều kiện chuyển pha.

### Dữ liệu lịch sử ngày 13/12

experiments/raw/20261213T140531805176Z và experiments/results/20261213T140531805176Z.csv: đủ bốn cửa sổ (baseline 60 s, thuận 75 s, ngược 75 s, dừng 60 s), hai cổng, hai hướng, 16 dòng trạng thái ok. Tổng trong CSV gốc bằng nhau trên bốn bộ đếm. Khi truy vấn lại Prometheus tại cùng các mốc sau khi scrape hoàn tất, hai bộ đếm TX phía SNMP tăng thêm 191 B mỗi bộ ở pha dừng. Kết luận bằng nhau đến từng byte chỉ áp dụng cho bản chụp ban đầu.

## 3. Chưa hoàn thành
Chưa xác định cơ chế cập nhật bên trong router. Mốc quan sát qua Prometheus chưa tách riêng độ trễ của từng thành phần. Chưa kiểm chứng ở các mức tải khác.

## 4. Môi trường
MacBook Pro M5, RAM 32 GB; Ubuntu ARM trong VM topic08. Phiên bản và image ghim xem README, Compose và topology.

## 5. Cấu hình
Host A/B qua SR Linux ethernet-1/1, ethernet-1/2; quản trị 172.20.8.11. gNMI 57400, gNMIc /metrics 9804, SNMP 161/UDP; Prometheus 9090, Grafana 3000.

## 6. File tạo/sửa
docker-compose.yml, configs/prometheus/prometheus.yml, scripts/experiment.*, experiments/. Commit liên quan trong gói Git: 98beede, b07bfe2. Bản đóng gói cuối: git rev-parse main.

## 7. Kiểm thử
Ba lần ngày 14/12 đều qua kiểm tra hướng tải, cảnh báo và phục hồi. Đối chiếu [JSON gốc và CSV](../../evidence/README.md) tái tạo đủ 48 dòng. Chốt tại `load_end` trên cùng dữ liệu chỉ cho 8/24 dòng tải dưới 5%, cao nhất 16,42828%.

Ngày 13/12, T-D1: experiment.sh exit 0, mọi kiểm hướng, firing và phục hồi trong script đạt. Dữ liệu gốc experiments/raw/20261213T140531805176Z và experiments/results/20261213T140531805176Z.csv.

Lần kiểm lại `20261213T143454816167Z` dùng bản sửa đợi scrape qua biên. Truy vấn lại bốn cửa sổ trong Prometheus tái tạo đủ timestamp, số byte và trạng thái của cả 16 dòng CSV. Trong 30 giây cuối pha dừng, hai nguồn đều ghi nhận RX 0 bit/s, TX xấp xỉ 51 bit/s mỗi cổng, tương đương nền. Hai dòng RX nền có mức tăng bằng 0 nên để trống tỷ lệ. Sai lệch từng cửa sổ vẫn phụ thuộc nhịp cập nhật của mỗi nguồn.

## 8. Blocker
12/12: phiên đóng gói không vào được socket OrbStack. 13/12 đã chạy được trên VM. Sau khi VM khởi động lại, lab mất dây eth1 nên start.sh không thông A → B; đã sửa start.sh để tự dựng lại lab khi thiếu dây. collect.sh gọi sai đường dẫn gnmic trong container; đã sửa thành /app/gnmic.

## 9. Thay đổi
DEC-004: giữ topology; DEC-007 còn chờ nghiệm thu. Môi trường pilot và container thử được ghi riêng trong evidence/README.md.

## 10. Bàn giao
Báo cáo tổng byte từng đợt gồm cả lưu lượng nền trong khoảng chờ. Dùng cả độ lệch theo byte và tỷ lệ khi phân tích hướng ít lưu lượng.

## 11. Cần quyết định
Nghiệm thu sau khi CSV và JSON cùng run có đủ cả hai cổng, hai hướng.

## 12. Kết luận
PASS WITH LIMITATIONS — Đạt mục tiêu dưới 5% cho tổng byte của 24 dòng có tải sau ổn định trong lab này. Chưa thể suy rộng sang tốc độ tức thời hoặc mọi cửa sổ đo.
