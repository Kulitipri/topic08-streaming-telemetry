# Bàn giao nội bộ Topic 08 ngày 14/12/2026

**Đề nghị nghiệm thu kỹ thuật có giới hạn.** Lab trên máy thành viên đã qua kiểm tra tích hợp và dựng lại trong VM riêng. Hồ sơ này dành cho thành viên viết báo cáo và chuẩn bị vấn đáp. Việc duyệt kiến trúc, commit và công bố bản nộp thuộc bước tiếp theo.

## Mở hồ sơ

- [Video 5 phút 48 giây](../demo-final.mp4) có chú thích tiếng Việt, ghi rõ khi tua và cắt. [Danh mục ảnh và log](../../evidence/final/README.md) cho biết thời điểm, kịch bản, nguồn và mã thoát.
- [Bảng năm lượt gốc](task-d.md#tổng-hợp-năm-lượt-gốc) liên kết [JSON và iperf3](../../experiments/raw/) với [CSV](../../experiments/results/). [Kiến trúc và ví dụ tính](../architecture.md) giải thích cách đọc từng dòng.
- [README](../../README.md) hướng dẫn triển khai, [sổ quyết định](../decisions.md) ghi rõ phần còn chờ duyệt. Hồ sơ từng phần gồm [A về hạ tầng](task-a.md), [B về thu thập](task-b.md), [C về dashboard](task-c.md), [D về thực nghiệm](task-d.md) và [E về đóng gói](task-e.md).
- Tài liệu học nội bộ `Giai_thich_du_an_Topic08.docx` đi riêng trong gói duyệt vì thư mục documents được loại khỏi Git. Ba trang bổ sung hướng dẫn đọc cấu hình, bảo mật và thao tác vấn đáp.

## Kết quả tại máy triển khai

| Hạng mục | Quan sát và minh chứng |
|---|---|
| Định tuyến và thiết bị | Trên Mac M5, Ubuntu ARM64 chạy SR Linux cùng hai host. A qua 10.10.1.1 tới B và ping 3/3. [Môi trường, IP, trạng thái và digest](../../evidence/final/system.log) |
| gNMI và gNMIc | Capabilities có model interface, Get đọc in-octets, STREAM ghi bốn timestamp. Endpoint và Grafana trả đủ mười chuỗi của hai cổng. [Lần thu sau phục hồi](../../evidence/run-20261214T043827Z-fK6LmX/) |
| Giám sát và xác thực | [Hai target UP](../../evidence/final/targets.png), [datasource OK](../../evidence/final/health.json), [Grafana 401 khi chưa đăng nhập và TLS 1.3 xác minh IP](../../evidence/final/system.log). [SNMPv3 authPriv](../../evidence/final/mapping.png) ánh xạ 16382 và 49150 với 1/1 và 1/2. |
| Chiều tải | [Thuận](../../evidence/final/forward.png) có RX 1/1 và TX 1/2 lớn hơn chiều ACK. [Ngược](../../evidence/final/reverse.png) đảo lại. [Kiểm cả byte và gói](../../evidence/final/direction.log). Hai lệnh minh họa 16 giây riêng đạt 4,06 Mbit/s ở đầu nhận mỗi chiều. |
| Hai cảnh báo | LuuLuongCao firing theo đúng cổng nhận và về inactive sau tải. Khi tắt cổng 1/2, CongRouterBiNgat firing rồi về inactive sau khi bật lại. [Nhật ký cổng và ping phục hồi](../../evidence/final/port.log) |
| Sáu script | Trên topic08, setup, start, collect, test-traffic hai chiều và experiment trả 0. Trên topic08-check, setup, start, collect, stop, start và stop trả 0. [Sau lần dừng cuối](../../evidence/final/check-stop2.log) còn hai volume. Lab chính được giữ nguyên. |
| Dữ liệu | Đã đối chiếu 80 dòng CSV của năm lượt gốc. [Lượt kiểm script bổ sung](../../evidence/final/experiment.log) kéo dài 6 phút 06 giây, không gộp vào thống kê gốc. |

## Diễn giải và giới hạn

Ngày 13/12, khi đảo chiều, chênh 2.207.366 byte trên mẫu số 3.292.927 byte làm RX 1/1 lệch 67,03%. Chênh lệch đổi dấu qua biên pha, phù hợp với việc ghi nhận muộn. Đây là chênh bộ đếm, không dùng để suy ra mất gói. Ngày 14/12, phép đọc trực tiếp cách 2 giây cho thấy lúc có tải, RX qua SNMP có lúc đổi khoảng 20 giây một lần. Chưa tách được độ trễ từng tầng để xếp hạng giao thức.

Trên cùng ba lượt gốc ngày 14/12 ở 4 Mbit/s trong 75 giây mỗi chiều, chốt ngay đạt 8/24 dòng tải dưới 5%. Chờ mỗi chuỗi về nền trong dung sai 1 kbit/s trên 30 giây cho 24/24 dòng, tối đa 0,01879%. Phương pháp thêm 41–51 giây mỗi đợt trong ba lượt này và tính cả byte nền. Không suy rộng sang tức thời, pha nền, tải khác hoặc thiết bị khác.

VM topic08-check là Ubuntu mới trên cùng máy, dùng gói cục bộ và sáu image đã có. Đã kiểm chứng dựng lại với phụ thuộc sẵn có. Chưa kiểm tải mới toàn bộ từ Internet hay máy vật lý khác. Tag image và trình cài upstream có thể thay đổi. So phiên bản và digest với system.log trước khi tái lập. Dịch vụ HTTP dùng loopback, người có quyền Docker vẫn có thể đọc biến môi trường. Không phát hành .env hoặc thư mục runtime.

## Trạng thái phát hành

[GitHub](https://github.com/Kulitipri/topic08-streaming-telemetry) có [commit nền 5b09b2865061e39338cab60e57612709416cf282](https://github.com/Kulitipri/topic08-streaming-telemetry/commit/5b09b2865061e39338cab60e57612709416cf282) khi đóng gói duyệt. [Quét lịch sử](../../evidence/final/security.log) không phát hiện bốn mật khẩu hiệu lực, khóa riêng PEM hay cảnh báo Gitleaks trên 11 commit. Giá trị mẫu công khai của image còn trong lịch sử cũ. Bản hiện tại chỉ so dấu băm để nhận diện cấu hình mẫu. Không viết lại lịch sử.

Gói duyệt chứa ảnh chụp cây tệp dự kiến đưa vào Git. SHA phát hành và ZIP gắn commit chỉ xác lập sau khi chủ repo đồng ý commit và push. Chưa gửi sang Chat 00 khi chưa xác định đúng cuộc trò chuyện. Không dùng bundle ngày 12/12 để nộp.
