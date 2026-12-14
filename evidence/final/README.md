# Minh chứng tích hợp ngày 14/12/2026

Tất cả số liệu được ghi trên cùng MacBook Pro M5. VM **topic08** là lab chính. VM **topic08-check** chỉ dùng để thử triển khai và dừng. Giờ dưới đây theo Việt Nam (UTC+7). Log có UTC hoặc Z dùng giờ quốc tế. Cột giờ ảnh ghi lúc lưu ảnh, kể cả khi ảnh trình bày lại log cũ. Đường dẫn gốc là `evidence/final/`.

[Video có chú thích](../../docs/demo-final.mp4) ghép ghi hình Grafana thực tế với ảnh UI, đầu ra lệnh và bảng số liệu. Đoạn tải tua 4×, ngắt cổng tua 2×. Đã cắt chờ. Hai lần phát 16 giây là lệnh minh họa riêng, không dùng thay dữ liệu của các lượt đo 75 giây.

## Ảnh theo kịch bản

| Giờ lưu 14/12 | Ảnh | Nội dung và nguồn |
|---|---|---|
| 11:37:16 | [host.png](host.png) | Máy Mac, VM Ubuntu, phiên bản công cụ từ system.log, setup.log và environment.txt. |
| 11:37:16 | [containers.png](containers.png) | Các container thực tế, tag và trạng thái Docker từ system.log. |
| 11:37:16 | [topology.png](topology.png) | Sơ đồ cổng, IP từ router.txt, system.log và các link trong check-start.log. |
| 11:37:16 | [path.png](path.png) | Tuyến A tới B, traceroute và ping từ route.txt, system.log và ping.txt. |
| 11:37:16 | [rpc.png](rpc.png) | Capabilities, model interface và Get từ capabilities.txt và get.json. |
| 11:37:16 | [stream.png](stream.png) | Bốn timestamp của STREAM/SAMPLE trên cổng 1/1 từ stream.txt. |
| 11:37:16 | [metrics.png](metrics.png) | Mười chuỗi xuất ra tại gNMIc từ metrics.txt. |
| 11:37:16 | [identity.png](identity.png) | Xác minh certificate và IP, HTTP 401 và datasource OK từ system.log và health.json. |
| 11:31:29 | [targets.png](targets.png) | Prometheus Target health, gnmic và snmp đều UP. |
| 11:33:36 | [gnmi.png](gnmi.png) | Prometheus truy vấn số byte gNMI hai hướng trên hai cổng. |
| 11:33:39 | [snmp.png](snmp.png) | Prometheus truy vấn ifHCInOctets và ifHCOutOctets qua SNMP. |
| 11:31:45 | [datasource.png](datasource.png) | Grafana kiểm tra nguồn Prometheus. Xem thông báo xanh cuối trang và health.json. |
| 11:31:05 | [idle.png](idle.png) | Toàn bộ chín panel Grafana trước tải. Tốc độ nền có thể khác 0. |
| 11:37:31 | [thuan.png](thuan.png) | Đầu ra trực tiếp của test-traffic.sh thuan 16 4M, xem thuan.log. |
| 11:32:19 | [forward.png](forward.png) | Dashboard trong pha thuận 75 giây, RX 1/1 và TX 1/2 tăng. |
| 11:32:22 | [forward-alert.png](forward-alert.png) | LuuLuongCao firing trên 1/1 trong pha thuận. |
| 11:37:48 | [nguoc.png](nguoc.png) | Đầu ra trực tiếp của test-traffic.sh nguoc 16 4M, xem nguoc.log. |
| 11:34:22 | [reverse.png](reverse.png) | Dashboard trong pha ngược 75 giây, RX 1/2 và TX 1/1 tăng. |
| 11:34:24 | [reverse-alert.png](reverse-alert.png) | LuuLuongCao firing trên 1/2 trong pha ngược. |
| 11:36:05 | [stop.png](stop.png) | Dashboard sau tải, tốc độ đã về nền. |
| 11:36:07 | [stop-alert.png](stop-alert.png) | Cảnh báo lưu lượng phục hồi, cả hai rule inactive. |
| 11:37:16 | [port.png](port.png) | Trích lệnh tắt và bật cổng, diễn biến rule và ping từ port.log. |
| 11:36:50 | [down.png](down.png) | Dashboard khi cổng 1/2 DOWN. |
| 11:36:52 | [down-alert.png](down-alert.png) | CongRouterBiNgat firing trong khi cổng 1/2 bị tắt. |
| 11:37:07 | [up.png](up.png) | Dashboard khi hai cổng trở lại UP. |
| 11:37:09 | [up-alert.png](up-alert.png) | Cả hai rule inactive sau khi bật lại cổng. |
| 11:37:16 | [mapping.png](mapping.png) | SNMPv3 authPriv, ánh xạ ifIndex với ifName và byte từ ifName.txt và forward-snmp.json. |
| 11:35:40 | [compare-in.png](compare-in.png) | Biểu đồ Prometheus so RX 1/1 qua hai nguồn, đơn vị bit/s. |
| 11:35:42 | [compare-out.png](compare-out.png) | Biểu đồ Prometheus so TX 1/1 qua hai nguồn. Thông báo vàng nói về quy ước tên counter. |
| 11:37:16 | [results.png](results.png) | Bảng tổng hợp tính từ CSV của năm lượt gốc và đối chứng trong replay.log. |
| 11:37:16 | [wait.png](wait.png) | Mốc hết tải và chốt từng chiều từ sáu JSON pha tải của ba lượt gốc ngày 14/12. |
| 11:37:17 | [scope.png](scope.png) | Phạm vi kết luận và đường dẫn repository dùng ở cuối video. |

Ảnh trình duyệt chụp trực tiếp gồm Grafana, Prometheus, truy vấn, cảnh báo và đồ thị so sánh. Hai ảnh lệnh iperf3 hiển thị đầu ra của tiến trình khi chạy. Các ảnh nền xanh đậm khác là trích đoạn log hoặc bảng tổng hợp được dàn lại để dễ đọc. [Nguồn collect lúc 11:29](../run-20261214T042947Z-Mer8uo/) chứa các tệp RPC và metrics dùng trong ảnh. [Lần kiểm cuối](../run-20261214T043827Z-fK6LmX/) lặp lại truy vấn sau khi bật cổng.

## Đối chiếu dashboard với API Prometheus

Mỗi nhóm có ảnh dashboard và ảnh rule tương ứng. JSON rates lưu truy vấn rate 30 giây theo tên metric để giữ riêng byte/s và gói/s tại cùng mốc với truy vấn SNMP. Nhân byte/s với 8 để đổi sang bit/s. Các yêu cầu lấy ảnh và API cách nhau vài giây.

| Kịch bản | Byte/s và gói/s | Byte SNMP | Rule |
|---|---|---|---|
| forward | [rate](forward-rates.json) | [counter](forward-snmp.json) | [trạng thái](forward-rules.json) |
| reverse | [rate](reverse-rates.json) | [counter](reverse-snmp.json) | [trạng thái](reverse-rules.json) |
| stop | [rate](stop-rates.json) | [counter](stop-snmp.json) | [trạng thái](stop-rules.json) |
| down | [rate](down-rates.json) | [counter](down-snmp.json) | [trạng thái](down-rules.json) |
| up | [rate](up-rates.json) | [counter](up-snmp.json) | [trạng thái](up-rules.json) |

## Nhật ký và mã thoát

Mỗi log chứa mốc chạy và mã thoát, trừ các JSON phản hồi API và [trích địa chỉ router](router.txt). Các lệnh bash dưới /tmp/t08f trong log là lệnh kiểm tra cục bộ. Để chạy lại hệ thống dùng [các script trong README](../../README.md).

| Kịch bản | Nhật ký theo thứ tự |
|---|---|
| Cấu hình, phiên bản và sáu digest thực tế | [system](system.log), [setup](setup.log), [start](start.log), [collect](collect.log), [Grafana](health.json) |
| Thực nghiệm 11:30–11:36, hai hướng và cảnh báo | [experiment](experiment.log), [JSON](../../experiments/raw/20261214T043023939243Z/), [CSV](../../experiments/results/20261214T043023939243Z.csv), [kiểm hướng](direction.log), [cổng](port.log) |
| Tải thủ công 11:37 | [thuận](thuan.log), [ngược](nguoc.log) |
| Xác minh lại 11:38 sau phục hồi | [setup](final-setup.log), [start](final-start.log), [collect](final-collect.log) |
| Chuẩn bị VM mới 11:29–11:35 | [tạo VM](vm.log), [truy cập sớm](clean.log), [thử apt](offline.log), [cài bằng dpkg và nạp image](install.log) |
| Lab mới 11:35–11:37 | [setup](check-setup.log), [start](check-start.log), [collect](check-collect.log), [stop](check-stop.log), [start lại](check-restart.log), [stop lần hai](check-stop2.log) |
| Đối chiếu dữ liệu, xử lý mật khẩu mẫu và lịch sử Git | [năm lượt](replay.log), [bốn ca cấu hình](migration.log), [quét](security.log) |

**Lỗi đã gặp.** Truy cập VM lúc đang provisioning trả 1. Sau khi VM sẵn sàng, apt offline trả 100 vì không lấy đủ gói qua trình giải phụ thuộc. Cài trực tiếp bộ .deb bằng dpkg, dùng binary Containerlab 0.83.0 và nạp sáu image từ máy chính bằng docker save/load đã thành công. VM có Docker daemon riêng, không sao chép .env hay volume chính. Chưa thử tải mọi công cụ từ Internet. Khi kiểm hướng lần đầu, tệp up-rules.json chưa ghi xong nên công cụ đối chiếu trả 1. Đọc lại đủ năm nhóm trả 0. Các lần lỗi đều giữ trong log.

**Phạm vi kiểm tra.** VM mới nhận mã từ Git nền và bản cập nhật lab_security.py trước check-setup. Lượt phát tải và ghi hình trên lab chính dùng cùng cấu hình, script đo và dashboard. Thay đổi mã duy nhất liên quan nhận diện mật khẩu mẫu lúc setup. Khởi chạy và thu lại trên lab chính sau thay đổi đều trả 0. Hai lần stop chỉ chạy ở VM mới, giữ volume. Đã dừng VM thử và giữ lab chính.
