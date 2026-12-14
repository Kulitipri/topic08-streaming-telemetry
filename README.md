# Topic 08 · Streaming Telemetry
Lab môn Mạng thế hệ mới. Hai host gửi lưu lượng qua router Nokia SR Linux. Grafana hiển thị trạng thái cổng, bit/s, gói/s và lịch sử cảnh báo. Prometheus thu song song qua gNMIc và SNMP để đo cùng bộ đếm.

[Bàn giao ngày 14/12](docs/handoffs/final.md) · [Ảnh và log](evidence/final/) · [Video bản tích hợp 5 phút 48 giây](docs/demo-final.mp4)

## Cài đặt và chạy
Dùng Linux có Docker daemon cục bộ, hỗ trợ container đặc quyền và mạng ảo. Dự trù theo máy đã chạy với 10 CPU logic, khoảng 16 GiB RAM khả dụng cho Docker và chừa ít nhất 10 GiB đĩa cho image, lớp tạm và dữ liệu. Đây là mức dự trù, chưa đo cấu hình tối thiểu.

Ngày 14/12/2026 đã kiểm trên macOS 27.2.1, OrbStack 2.2.5, Ubuntu 24.04.5 ARM64, Docker 27.5.1, Compose 5.8.1, Containerlab 0.83.0, Python 3.12.3, iperf3 3.19.1 và Net-SNMP 5.9.4. [Danh sách image và digest](evidence/final/system.log) ghi cả phiên bản SR Linux, Alpine và bốn dịch vụ. Để tái lập, ưu tiên cài sẵn đúng bản Docker, Compose và Containerlab, cấp nhóm docker và clab_admins cho người dùng lab rồi đăng nhập lại.

Trên Mac đã có OrbStack, nếu chưa có VM, chạy `orb create ubuntu:24.04 topic08`. Trên VM mới cần cài công cụ trong VM, không dùng daemon của Mac. Trên Linux thuần bỏ qua bước OrbStack. Từ thư mục cha khi chưa có repo, chạy `git clone https://github.com/Kulitipri/topic08-streaming-telemetry.git` rồi `cd topic08-streaming-telemetry`. Nếu dùng ZIP, giải nén và mở thư mục chứa docker-compose.yml. Cần Git khi clone, Bash, curl, Python 3, sudo khi cài, truy cập mirror Alpine và registry nếu chưa có image.

VM mới topic08-check trên cùng Mac dùng gói Docker và binary Containerlab cục bộ, nạp sáu image qua docker save/load. Đã chạy setup, start, collect, stop, start, stop. [Chi tiết và lỗi chuẩn bị](evidence/final/README.md). Nhánh setup tự tải công cụ khi thiếu phụ thuộc vào trình cài upstream, chưa kiểm cài trực tuyến từ đầu. Không dùng chung .env giữa hai lab.

## Chạy trên máy triển khai
Chừa mạng quản trị 172.20.8.0/24 và các cổng loopback 3000, 9090, 9804.

```bash
./scripts/setup.sh
./scripts/start.sh
./scripts/collect.sh
./scripts/experiment.sh
```

Chạy trong Terminal từ thư mục repo. Trên Mac, mở OrbStack trước. Các script chuyển vào VM đã có. Nếu cài công cụ lần đầu, cần quyền sudo và đăng nhập lại để nhận nhóm Docker. Trên bản đã cài, chạy lại `./scripts/setup.sh` rồi `./scripts/start.sh` để nâng cấp ngay trên VM. Setup lưu mật khẩu trong `.env` quyền 600 và giữ mật khẩu Grafana hiện có. Khi dùng tài khoản admin mặc định của image, setup sinh mật khẩu router riêng và start áp dụng mật khẩu này cho admin trên SR Linux. Giữ bản sao riêng của `.env` cùng dữ liệu lab.

gNMIc xác minh chứng chỉ và IP của router bằng CA do Containerlab tạo cho topology. Chỉ chứng chỉ CA công khai được gắn vào collector. SNMP dùng IF-MIB qua SNMPv3 với xác thực SHA-256 và mã hóa AES-128. Start vô hiệu hóa nhóm community mặc định trên router. Exporter chỉ có cổng nội bộ. Grafana yêu cầu đăng nhập bằng `admin` và giá trị `GRAFANA_ADMIN_PASSWORD` trong `.env`. Nếu đã đổi mật khẩu trong giao diện, đồng bộ giá trị này trước khi chạy script. Các cổng HTTP vẫn chỉ công bố trên loopback của VM; giữ mạng quản trị dành riêng cho lab.

- Mở [Grafana](http://localhost:3000/d/topic08) để xem biểu đồ. [Prometheus Targets](http://localhost:9090/targets) cần hiển thị gnmic và snmp UP. [Prometheus Alerts](http://localhost:9090/alerts) cho biết trạng thái từng rule.
- Demo thủ công bằng `./scripts/test-traffic.sh thuan 75 4M` hoặc `./scripts/test-traffic.sh nguoc 75 4M`. Chỉ chạy một phép tạo tải tại một thời điểm.
- `collect.sh` lưu RPC, SNMP ifName, định tuyến, phiên bản, targets và truy vấn qua Grafana ở thư mục evidence/run-* mới. Script kiểm ít nhất hai mẫu STREAM đúng cổng và counter, timestamp tăng dần, cùng đủ chuỗi trạng thái, byte và gói của hai cổng qua Grafana.
- `experiment.sh` thường mất 6–7 phút. Đo nền 60 s, phát lần lượt chiều thuận và ngược ở 4 Mbit/s trong 75 s mỗi chiều, rồi kiểm tra phục hồi 60 s. Sau mỗi đợt tải, script chờ đến khi tốc độ 30 s cuối của từng nguồn, cổng và hướng không vượt nền tương ứng quá 1 kbit/s. Nếu sau 90 s vẫn chưa ổn định, phép đo báo lỗi. Khoảng chờ được tính vào tổng byte của pha vừa phát, kể cả lưu lượng nền. Pha dừng bắt đầu sau khi bộ đếm đã ổn định.
- JSON trong `experiments/raw` và CSV trong `experiments/results` dùng chung mã lần chạy. `load_end` là thời điểm lệnh phát tải kết thúc. Với từng nguồn, `first_s` tính từ lúc bắt đầu lệnh đến mẫu tăng trên 1 kbit/s đầu tiên, `last_s` là thời điểm mẫu tăng trên mức đó cuối cùng trừ `load_end` (có thể âm). Đây là các mốc quan sát qua Prometheus. `abs_diff_B` là chênh lệch tuyệt đối theo byte. Khi ΔgNMI bằng 0, dòng `zero-reference` để trống tỷ lệ.
- Chạy lại `./scripts/start.sh` để áp dụng thay đổi giám sát. Compose dựng lại gNMIc khi nội dung cấu hình đổi và dựng lại Grafana khi provisioning đổi. Script chờ Prometheus xác nhận nạp cấu hình, cả hai nguồn được scrape và Grafana trả đủ chuỗi. Khi thay đổi thư mục `lab/`, hãy lưu cấu hình runtime muốn giữ rồi chạy `./scripts/start.sh --reconfigure` để dựng lại các node. Với lab cũ chưa ghi nhận phiên bản triển khai, `--monitoring-only` cho phép chỉ cập nhật phần giám sát và áp dụng cấu hình bảo mật trên router hiện có. Muốn **dừng** lab riêng này dùng `./scripts/stop.sh`. Lệnh dừng xoá container và runtime của topology topic08, giữ volume dữ liệu Prometheus/Grafana. Chỉ dùng khi đã lưu bằng chứng cần thiết.

## Khi kết quả bất thường
Nếu ping được nhưng iperf3 bằng 0, kiểm MTU 1500 của eth1 cả hai host. Nếu biểu đồ trống, lần lượt kiểm gNMI Get, /metrics, targets rồi Grafana datasource. Nếu snmp DOWN, kiểm target 172.20.8.11, SNMP Agent của SR Linux và truy vấn ifName từ host-a. Đọc cổng vật lý ethernet-1/1, không chọn subinterface .0. Khi router im lặng, metric gNMI hết hạn sau 30 s. Thiếu chuỗi khác với trạng thái DOWN. Cảnh báo lưu lượng cần đủ mẫu trong cửa sổ rate 30 s, điều kiện giữ 10 s, đánh giá mỗi 5 s.

## Đối chiếu gNMI và SNMP ngày 14/12/2026
Ba lần phát 4 Mbit/s trong 75 giây mỗi chiều cho **24/24 dòng có tải dưới 5%**, cao nhất **0,01879%**. Bộ đếm SNMP trên router có thể cập nhật muộn qua biên chuyển pha. Khi chốt ngay lúc lệnh phát tải kết thúc trên cùng dữ liệu, chỉ 8/24 dòng dưới 5%. Sau khi chờ ổn định 41–51 giây, hai nguồn khớp sát hơn về tổng byte từng đợt. Kết quả này không bảo đảm độ lệch tức thời hoặc ở pha nền. Xem [bảng theo cổng và hướng](docs/handoffs/task-d.md) và [phương pháp đo](docs/architecture.md#so-sánh-thực-nghiệm).

Xem [hướng dẫn đọc kết quả từng bước](docs/architecture.md#hướng-dẫn-đọc-kết-quả-từng-bước) để tự tính lại một dòng CSV từ JSON, kiểm tra nhịp cập nhật SNMP và hiểu điều kiện chuyển pha.

## Hồ sơ
- [Kiến trúc và cách tính](docs/architecture.md) · [Quyết định](docs/decisions.md)
- [Hồ sơ và trạng thái nghiệm thu](docs/handoffs/) · [Kịch bản trình bày và tự viết báo cáo](docs/demo.md) · [Video diễn tập cũ 1:13](docs/demo-topic08.webm)
- [Bằng chứng chạy trên máy thành viên](evidence/) · [Kết quả đối chiếu](experiments/results/)
- Kế hoạch gốc ở documents/. Các log ngày 11/12 ghi rõ pilot, lab chính hoặc container thử. Bằng chứng tích hợp ngày 13–14/12 lấy trực tiếp từ VM topic08.
