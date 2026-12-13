# Topic 08 · Streaming Telemetry
Lab môn Mạng thế hệ mới. Hai host gửi lưu lượng qua router Nokia SR Linux. Grafana hiển thị trạng thái cổng, bit/s, gói/s và lịch sử cảnh báo. Prometheus thu song song qua gNMIc và SNMP để đo cùng bộ đếm.

## Chạy trên máy triển khai
Máy đã thử ngày 11/12/2026 là MacBook Pro M5, 32 GB RAM, có Ubuntu ARM trong OrbStack (VM tên `topic08`). Trên Linux chạy trực tiếp bằng Bash. Cần Docker Engine, Compose, Containerlab, curl, Python 3, quyền chạy container đặc quyền và kết nối registry/mirror Alpine. Hai host cài iperf3 khi dựng lab. Bản đã thử dùng Docker Engine 27.5.1 và Containerlab 0.83.0 trong VM. Các image đã ghim trong Compose và topology. Chừa mạng quản trị 172.20.8.0/24 và các cổng loopback 3000, 9090, 9804.

```bash
./scripts/setup.sh
./scripts/start.sh
./scripts/collect.sh
./scripts/experiment.sh
```

Chạy trong Terminal từ thư mục repo. Trên Mac, mở OrbStack trước. Các script chuyển vào VM đã có. Nếu cài công cụ lần đầu, cần quyền sudo và đăng nhập lại để nhận nhóm Docker. Setup sinh mật khẩu Grafana vào .env với quyền 600. Các tài khoản, community mặc định và TLS tự ký chỉ phù hợp cho mạng lab riêng. Đường quản trị SNMP dùng module if_mib và auth public_v2 tích hợp trong image exporter. Exporter chỉ có cổng nội bộ.

- Mở [Grafana](http://localhost:3000/d/topic08) để xem biểu đồ. [Prometheus Targets](http://localhost:9090/targets) cần hiển thị gnmic và snmp UP. [Prometheus Alerts](http://localhost:9090/alerts) cho biết trạng thái từng rule.
- Demo thủ công bằng `./scripts/test-traffic.sh thuan 75 4M` hoặc `./scripts/test-traffic.sh nguoc 75 4M`. Chỉ chạy một phép tạo tải tại một thời điểm.
- `collect.sh` lưu RPC, SNMP ifName, định tuyến, phiên bản, targets và truy vấn qua Grafana ở thư mục evidence/run-* mới. Script kiểm ít nhất hai mẫu STREAM đúng cổng và counter, timestamp tăng dần, cùng đủ chuỗi trạng thái, byte và gói của hai cổng qua Grafana.
- `experiment.sh` mất khoảng 4 phút rưỡi, chạy baseline 60 s, thuận 75 s, ngược 75 s và dừng 60 s. JSON gốc ở experiments/raw, bảng CSV cùng mã lần chạy ở experiments/results. Sau pha cuối, script đợi cả hai nguồn có lượt scrape thành công qua biên đo rồi đọc lại các mốc cố định. Ngoài hướng tải và cảnh báo, script so tốc độ 30 giây cuối pha dừng với 30 giây cuối pha nền cho từng nguồn, cổng và hướng. Dung sai nền là 1 kbit/s để chấp nhận dao động lưu lượng điều khiển. Dòng zero-reference có ΔgNMI bằng 0 nên để trống tỷ lệ.
- Chạy lại `./scripts/start.sh` để áp dụng thay đổi giám sát. Compose dựng lại gNMIc khi nội dung cấu hình đổi và dựng lại Grafana khi provisioning đổi. Script chờ Prometheus xác nhận nạp cấu hình, cả hai nguồn được scrape và Grafana trả đủ chuỗi. Khi thay đổi thư mục `lab/`, hãy lưu cấu hình runtime muốn giữ rồi chạy `./scripts/start.sh --reconfigure` để dựng lại các node. Với lab cũ chưa ghi nhận phiên bản triển khai, `--monitoring-only` cho phép chỉ cập nhật phần giám sát. Muốn **dừng** lab riêng này dùng `./scripts/stop.sh`. Lệnh dừng xoá container và runtime của topology topic08, giữ volume dữ liệu Prometheus/Grafana. Chỉ dùng khi đã lưu bằng chứng cần thiết.

## Khi kết quả bất thường
Nếu ping được nhưng iperf3 bằng 0, kiểm MTU 1500 của eth1 cả hai host. Nếu biểu đồ trống, lần lượt kiểm gNMI Get, /metrics, targets rồi Grafana datasource. Nếu snmp DOWN, kiểm target 172.20.8.11, SNMP Agent của SR Linux và truy vấn ifName từ host-a. Đọc cổng vật lý ethernet-1/1, không chọn subinterface .0. Khi router im lặng, metric gNMI hết hạn sau 30 s. Thiếu chuỗi khác với trạng thái DOWN. Cảnh báo lưu lượng cần đủ mẫu trong cửa sổ rate 30 s, điều kiện giữ 10 s, đánh giá mỗi 5 s.

## Hồ sơ
- [Kiến trúc và cách tính](docs/architecture.md) · [Quyết định](docs/decisions.md)
- [Hồ sơ và trạng thái nghiệm thu](docs/handoffs/) · [Kịch bản trình bày và tự viết báo cáo](docs/demo.md) · [Video demo 1:13](docs/demo-topic08.webm)
- [Bằng chứng chạy trên máy thành viên](evidence/) · [Kết quả đối chiếu](experiments/results/)
- Kế hoạch gốc ở documents/. Các log ngày 11/12 ghi rõ pilot, lab chính hoặc container thử. Bằng chứng tích hợp ngày 13/12 lấy trực tiếp từ VM topic08.
