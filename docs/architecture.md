# Hai đường đi trong lab
**Đường dữ liệu.** Host A (10.10.1.10/24) gửi đến B (10.10.2.10/24) qua gateway 10.10.1.1 ở ethernet-1/1. Router chuyển gói ra ethernet-1/2 (10.10.2.1). B có route ngược. Cả hai eth1 dùng MTU 1500. Khi chạy iperf3 -R, vai trò gửi và nhận đảo lại. ACK TCP vẫn tạo một ít traffic ngược.

**Đường quản trị.** SR Linux 25.10.5-111 ở 172.20.8.11; gNMI qua TLS cổng 57400, SNMPv2c qua UDP 161. Capabilities cho biết phiên bản/model/encoding, Get đọc trạng thái tức thời, Subscribe STREAM/SAMPLE gửi mẫu mỗi 5 s theo đăng ký. ON_CHANGE gửi khi giá trị thay đổi nếu path hỗ trợ. gNMI là giao thức, gNMIc 0.50.0 là client. Client mở /metrics ở 9804. SNMP exporter 0.31.0 nhận yêu cầu từ Prometheus rồi hỏi agent theo IF-MIB. Prometheus 3.17.0 scrape mỗi 5 s; Grafana 13.4.0 truy vấn Prometheus. Rule đánh giá trong Prometheus, Grafana vẽ ALERTS. Cấu hình hiện tại phục vụ cảnh báo tại dashboard.

| Đại lượng | gNMI trên /interface[name=…] | SNMP IF-MIB |
|---|---|---|
| RX byte | statistics/in-octets | ifHCInOctets · .1.3.6.1.2.1.31.1.1.1.6.K |
| TX byte | statistics/out-octets | ifHCOutOctets · .1.3.6.1.2.1.31.1.1.1.10.K |
| Cổng | name | ifName · .1.3.6.1.2.1.31.1.1.1.1.K |

K là ifIndex lấy từ ifName mỗi lần dựng. Ngày 11/12 hai cổng vật lý có K = 16382 và 49150. Counter đếm tích lũy; trạng thái cổng là gauge 0/1. Công thức PromQL cho bit/s là rate(counter_octets[30s]) * 8. Số gói/s lấy rate(counter_packets[30s]). Byte tại interface gồm overhead, do đó có thể khác throughput ứng dụng.

## So sánh thực nghiệm
Dùng cùng router, cùng cổng, hướng, đơn vị byte và biên UTC. Ghi các mốc bắt đầu và kết thúc khi chạy tải. Sau pha cuối, đợi Prometheus ghi xong một lượt scrape thành công có timestamp muộn hơn biên cuối cho mỗi nguồn. Truy vấn range vector ở các mốc đã ghi và chọn mẫu cuối tại hoặc trước mỗi biên. Xuất cả bốn timestamp thực để thấy độ lệch. Loại cửa sổ có reset nhìn thấy, đứt mẫu lớn hơn 10 s hoặc lệch biên giữa hai nguồn quá 5 s. Công thức là Δ = cuối − đầu; % = 100 × |ΔSNMP − ΔgNMI| / ΔgNMI. Mẫu số bằng 0 thì không tính %. Trong CSV, `ok` cho biết đủ mẫu hợp lệ để tính tỷ lệ. Ngưỡng 5% là mục tiêu nghiên cứu. Reset và tăng lại giữa hai scrape có thể không phát hiện được.

Ngày 11/12, khi đã dừng tải, RX cổng 1/1 tăng 26.183.858 B ở cả hai nguồn. Trong khi tải đang chạy, increase trên cửa sổ 30 s cho giá trị khác nhau. Streaming, SNMP polling, cập nhật counter bên trong DUT và scrape lấy mẫu ở các thời điểm riêng. Timestamp của truy vấn instant lưu trong log thử là giờ đánh giá, không chứng minh hai thiết bị đọc cùng nano giây. Một cửa sổ và một lần scrape SNMP 0,319 s chưa đủ kết luận công nghệ nào nhanh hơn hay tốn ít CPU hơn. Đo overhead cần lặp lại cùng tải, thu CPU/RAM và byte quản trị của từng collector theo cùng khoảng thời gian.
