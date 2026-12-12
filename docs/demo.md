# Demo và chuẩn bị vấn đáp
## Video
[Video 1 phút 13 giây](demo-topic08.webm) dùng ảnh Grafana và log của ngày 11/12 tại máy triển khai, có phụ đề tiếng Việt. Cảnh SNMP và alert là lần diễn tập bằng dịch vụ tạm trên cùng máy. Khi quay trực tiếp bản tích hợp, dùng luồng sau (7–8 phút).
1. 0:00–0:50 — Chỉ đường A → router → B trên topology, rồi chỉ mạng quản trị tách riêng.
2. 0:50–1:50 — Mở kết quả collect.sh. Chỉ model từ Capabilities, giá trị Get và hai timestamp Subscribe nối tiếp.
3. 1:50–2:40 — Mở targets, tìm gnmic và snmp UP; mở dashboard, chỉ hai cổng.
4. 2:40–4:10 — Khi chạy tải thuận, theo dõi RX cổng 1/1 và TX cổng 1/2. Chỉ cảnh báo LuuLuongCao sau thời gian giữ điều kiện.
5. 4:10–5:40 — Đảo chiều. Dừng tải, chỉ rate trở về nền và rule inactive sau đủ thời gian.
6. 5:40–7:30 — Mở CSV và JSON cùng mã lần chạy. Ghép cổng theo ifName, chỉ hai cặp timestamp và tính một Δ bằng tay. Nêu giới hạn.
## Phân bổ 15 phút trên lớp
| Phút | Nội dung | Bằng chứng trước mặt |
|---|---|---|
| 0–2 | Mục tiêu, câu hỏi làm sao biết đúng cổng nào bận | Topology |
| 2–5 | gNMI và SNMP; tại sao Prometheus vẫn scrape | Kiến trúc, Get, Subscribe, IF-MIB |
| 5–9 | Tạo tải, đảo chiều, đọc dashboard và cảnh báo | Video hoặc demo thật |
| 9–12 | Cách ghép cổng, tính Δ, mức lệch khi đang tải và sau tải | Log rehearsal và CSV |
| 12–15 | Lỗi MTU, giới hạn phép đo, hỏi đáp | Log pilot, handoff |

## Phiếu tự viết báo cáo (tối đa 20 trang)
Gợi ý phân bổ: 1 trang giới thiệu, 3 nền tảng, 2 kiến trúc, 3 triển khai, 3 demo, 4 so sánh, 1 kết luận, 2 tài liệu/tham chiếu. Thành viên phụ trách viết bằng lời của mình. Với mỗi kết luận định lượng, dẫn tên file, cổng, cửa sổ và đơn vị. Phân biệt lần pilot, lần diễn tập và bản tích hợp. Chỉ điền trạng thái nghiệm thu sau khi thành viên đối chiếu.
## Câu hỏi tự kiểm tra
- Tại sao đường A–B đi qua DUT? Hai subnet khác nhau; dùng route, ping và RX/TX đổi vai khi đảo chiều để chứng minh.
- Vì sao Prometheus vẫn scrape? Subscription kết thúc ở gNMIc; Prometheus đọc endpoint của collector theo chu kỳ riêng.
- Vì sao byte tăng cả chiều ngược? TCP có ACK; counter interface còn chứa traffic nền và overhead.
- Nếu target UP mà biểu đồ trống? Kiểm tra metric/label và dữ liệu thật qua datasource của Grafana. UP chỉ phản ánh lần scrape.
- Khi nào so sánh mất ý nghĩa? Ghép sai subinterface, counter reset hoặc biên thời gian lệch; kiểm JSON gốc và cờ trạng thái CSV.
