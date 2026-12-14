# Sổ quyết định
Nguồn ban đầu là kế hoạch v3.0. Cập nhật phần đo sai lệch ngày 14/12/2026. Hai thành viên tự xác nhận vai trò và ký nghiệm thu.

| ID | Vấn đề và phương án | Quyết định trong kế hoạch | Lý do, tác động và trạng thái |
|---|---|---|---|
| DEC-001 | Phạm vi | Topic 08 | Tập trung vào streaming telemetry, đã thống nhất |
| DEC-002 | Quản lý | Handoff A–E, duyệt từng chặng | Chờ người nghiệm thu xác nhận các hồ sơ |
| DEC-003 | Nguồn số liệu | Máy thành viên kỹ thuật | Giữ provenance từng log và ảnh |
| DEC-004 | DUT | Thí điểm Containerlab + SR Linux | Đã chạy trên Mac thành viên ngày 11/12 |
| DEC-005 | DUT dự phòng | Linux Router | Chưa kích hoạt |
| DEC-006 | Ngưỡng lệch | 5% sơ bộ | Mục tiêu nghiên cứu cho tổng byte từng đợt có tải sau khi ổn định. [Ba lần ngày 14/12](handoffs/task-d.md) đạt 24/24 dòng dưới 5%. Không dùng làm điều kiện nghiệm thu bắt buộc hoặc cam kết sai số tức thời. |
| DEC-007 | Khóa kiến trúc | Sau G1–G5 | Pilot có bằng chứng; chờ đối chiếu đầy đủ trên bản tích hợp |
| Đề xuất 12/12 | SNMP/cảnh báo | Tích hợp bản đã diễn tập vào Compose chính | Giữ IP, topology và phiên bản. Chờ chạy bản tích hợp và quyết định nghiệm thu. |

## Đối chiếu ngày 14/12/2026

Bảng trên giữ trạng thái lúc đề xuất. Phạm vi Topic 08 đã thống nhất. Các lựa chọn dưới đây đã triển khai và kiểm tra kỹ thuật. Quyết định khóa kiến trúc DEC-007 và nghiệm thu A–E vẫn chờ hai thành viên, kể cả đề xuất lấy 5% làm ngưỡng bắt buộc.

| Hiện tượng | Cách xử lý đã dùng và đánh đổi |
|---|---|
| Ping qua nhưng TCP không truyền được gói lớn | Đồng bộ MTU eth1 từ 9500 xuống 1500 theo IP MTU router trong topology. Kiểm bằng cả iperf3 hai chiều và ping. |
| Sau restart VM có container nhưng thiếu eth1 | start.sh kiểm cả hai host, chỉ tự dựng lại khi dấu cấu hình khớp. Dựng lại mất runtime nên lưu cấu hình riêng trước. Nếu cấu hình khác, người vận hành chọn chế độ rõ ràng. |
| Cần kiểm soát truy cập | Đã tích hợp SNMPv3 authPriv, TLS với CA và kiểm IP, tắt anonymous Grafana. Setup nhận diện mật khẩu mẫu cũ bằng SHA-256 để thay thế tự động. Cần bảo vệ .env, CA và quyền Docker. |
| Chốt tại biên tải làm lệch tổng từng pha | Đã áp dụng chờ từng chuỗi về nền thay vì chỉ chờ scrape. Mất thêm thời gian, có tính byte nền. Xem [năm lượt](handoffs/task-d.md). |
| Tái lập phiên bản | Lưu digest thực ở [system.log](../evidence/final/system.log), giữ tag đã kiểm. docker save/load theo tag có thể thiếu RepoDigest. Đổi topology để ghim sẽ làm đổi dấu triển khai. Chưa duyệt đổi cơ chế cài đặt hoặc thử trên máy vật lý khác. |
