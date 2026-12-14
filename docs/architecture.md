# Hai đường đi trong lab
**Đường dữ liệu.** Host A (10.10.1.10/24) gửi đến B (10.10.2.10/24) qua gateway 10.10.1.1 ở ethernet-1/1. Router chuyển gói ra ethernet-1/2 (10.10.2.1). B có route ngược. Cả hai eth1 dùng MTU 1500. Khi chạy iperf3 -R, vai trò gửi và nhận đảo lại. ACK TCP vẫn tạo một ít traffic ngược.

**Đường quản trị.** SR Linux 25.10.5-111 ở 172.20.8.11; gNMI qua TLS cổng 57400, SNMPv3 qua UDP 161. Capabilities cho biết phiên bản/model/encoding, Get đọc trạng thái tức thời, Subscribe STREAM/SAMPLE gửi mẫu mỗi 5 s theo đăng ký. ON_CHANGE gửi khi giá trị thay đổi nếu path hỗ trợ. gNMI là giao thức, gNMIc 0.50.0 là client. Client mở /metrics ở 9804. SNMP exporter 0.31.0 nhận yêu cầu từ Prometheus rồi hỏi agent theo IF-MIB. Prometheus 3.17.0 scrape mỗi 5 s; Grafana 13.4.0 truy vấn Prometheus. Rule đánh giá trong Prometheus, Grafana vẽ ALERTS. Cấu hình hiện tại phục vụ cảnh báo tại dashboard.

| Đại lượng | gNMI trên /interface[name=…] | SNMP IF-MIB |
|---|---|---|
| RX byte | statistics/in-octets | ifHCInOctets · .1.3.6.1.2.1.31.1.1.1.6.K |
| TX byte | statistics/out-octets | ifHCOutOctets · .1.3.6.1.2.1.31.1.1.1.10.K |
| Cổng | name | ifName · .1.3.6.1.2.1.31.1.1.1.1.K |

K là ifIndex lấy từ ifName mỗi lần dựng. Ngày 11/12 hai cổng vật lý có K = 16382 và 49150. Counter đếm tích lũy; trạng thái cổng là gauge 0/1. Công thức PromQL cho bit/s là rate(counter_octets[30s]) * 8. Số gói/s lấy rate(counter_packets[30s]). Byte tại interface gồm overhead, do đó có thể khác throughput ứng dụng.

## So sánh thực nghiệm
### Vì sao phải chờ sau khi phát tải?

Ngày 13/12, RX cổng 1/1 ghi nhận nhiều hơn 2.193.248 byte qua gNMI trong pha thuận, rồi ít hơn 2.207.366 byte ở pha ngược. Phần chênh còn lại là 14.118 byte ở pha dừng. Chênh lệch đổi dấu và tổng bằng 0 phù hợp với việc các nguồn ghi nhận byte ở hai phía của biên chuyển pha. Khi đảo chiều, mức tăng RX của cổng này chỉ còn 3.292.927 byte theo gNMI, nên 2.207.366 byte chênh lệch tương ứng 67,03%.

Prometheus đọc mỗi 5 giây, còn [phép đọc trực tiếp từ router](../experiments/raw/20261214T024629779991Z/snmp-direct.csv) mỗi 2 giây cho thấy bộ đếm RX qua SNMP đổi khoảng 20 giây một lần khi có tải. Nhịp này đã xuất hiện trước tầng exporter. Chưa tách được cơ chế bên trong router hay phần đóng góp chính xác của từng nguồn vào sai lệch cũ.

### Cách chốt từng đợt

Sau 60 giây đo nền, phát 4 Mbit/s trong 75 giây mỗi chiều. Sau mỗi lần iperf3 kết thúc (`load_end`), chờ ít nhất 30 giây. Chỉ chốt khi tốc độ trung bình 30 giây gần nhất của cả tám chuỗi (hai nguồn × hai cổng × RX/TX) không vượt tốc độ 30 giây cuối pha nền tương ứng quá 1 kbit/s. Script đặt thời hạn kiểm tra 90 giây. Tiêu chí này độc lập với tỷ lệ sai lệch. Chốt xong mới đảo chiều hoặc bắt đầu pha dừng 60 giây. Tổng byte bao gồm lưu lượng nền trong lúc chờ.

Dùng cùng router, cùng cổng, hướng, đơn vị byte và biên UTC. Ghi các mốc bắt đầu và kết thúc khi chạy tải. Sau pha cuối, đợi Prometheus ghi xong một lượt scrape thành công có timestamp muộn hơn biên cuối cho mỗi nguồn. Truy vấn range vector ở các mốc đã ghi và chọn mẫu cuối tại hoặc trước mỗi biên. Xuất cả bốn timestamp thực để thấy độ lệch. Loại cửa sổ có reset nhìn thấy, đứt mẫu lớn hơn 10 s hoặc lệch biên giữa hai nguồn quá 5 s. Công thức là Δ = cuối − đầu; % = 100 × |ΔSNMP − ΔgNMI| / ΔgNMI. Mẫu số bằng 0 thì không tính %. Trong CSV, `ok` cho biết đủ mẫu hợp lệ để tính tỷ lệ. Ngưỡng 5% là mục tiêu nghiên cứu. Reset và tăng lại giữa hai scrape có thể không phát hiện được.

Để đối chứng, với mỗi tệp `forward.json` và `reverse.json` của ba lượt gốc ngày 14/12 (02:46, 02:52 và 02:59 UTC), dùng hàm `compare` trong [experiment.py](../scripts/experiment.py) với cùng `counters` và `start`. Thay `end` bằng `load_end` để chốt ngay lúc lệnh kết thúc. Khi đó 8/24 dòng dưới 5% (cao nhất 16,42828%). Dùng `end` sau khi ổn định cho 24/24 dòng dưới 5% (cao nhất 0,01879%). Phép đối chứng chỉ thay biên cuối trên dữ liệu đã tách pha. Xem [kết quả chi tiết](handoffs/task-d.md).

### Giới hạn của mẫu thử ban đầu

Ngày 11/12, khi đã dừng tải, RX cổng 1/1 tăng 26.183.858 B ở cả hai nguồn. Trong khi tải đang chạy, increase trên cửa sổ 30 s cho giá trị khác nhau. Streaming, SNMP polling, cập nhật counter bên trong DUT và scrape lấy mẫu ở các thời điểm riêng. Timestamp của truy vấn instant lưu trong log thử là giờ đánh giá, không chứng minh hai thiết bị đọc cùng nano giây. Một cửa sổ và một lần scrape SNMP 0,319 s chưa đủ kết luận công nghệ nào nhanh hơn hay tốn ít CPU hơn. Đo overhead cần lặp lại cùng tải, thu CPU/RAM và byte quản trị của từng collector theo cùng khoảng thời gian.

## Hướng dẫn đọc kết quả từng bước

### Vì sao chiều ít tải lại lệch tới 67,03%?

Hãy đứng ở phía router và nhìn cổng 1/1 nối với máy A. Khi A gửi dữ liệu sang B, cổng này nhận luồng chính. Khi B gửi ngược lại, cổng 1/1 chủ yếu gửi dữ liệu ra A. Nó vẫn nhận các gói xác nhận TCP từ A và lưu lượng nền. Vì thế, cùng một cổng nhưng số byte nhận ở hai pha rất khác nhau.

#### Lần theo số byte qua ba pha ngày 13/12

[CSV ngày 13/12](../experiments/results/20261213T143454816167Z.csv) có 16 dòng. Bảng dưới chỉ xét RX cổng 1/1. Hai cột giữa là số byte tăng thêm trong từng pha. Cột cuối lấy gNMI trừ SNMP và giữ dấu để thấy nguồn nào ghi nhận nhiều hơn.

| Pha | gNMI (byte) | SNMP (byte) | Chênh (B) |
|---|---:|---:|---:|
| Thuận | 37.012.030 | 34.818.782 | +2.193.248 |
| Ngược | 3.292.927 | 5.500.293 | −2.207.366 |
| Dừng | 66.129 | 52.011 | +14.118 |
| Tổng | 40.371.086 | 40.371.086 | 0 |

Ở pha thuận, 2.193.248 byte chênh lệch chia cho 37.012.030 byte chỉ chiếm 5,93%. Sang pha ngược, mức chênh gần như cũ nhưng mẫu số giảm còn 3.292.927 byte. Tính 100 × 2.207.366 / 3.292.927 cho kết quả 67,03%. Đây là tỷ lệ chênh giữa hai phép đếm. Không thể dùng nó để kết luận mạng làm mất 67% số gói.

#### Vì sao cần xem cả dấu lẫn tỷ lệ?

Hai số chênh lớn trái dấu gần như bù nhau. Cộng thêm pha dừng thì hai tổng bằng nhau. Điều này gợi ý rằng hai nguồn ghi nhận một phần lưu lượng ở các pha khác nhau. Nếu chỉ xem phần trăm, ta sẽ bỏ qua dấu hiệu ấy. Muốn kiểm tra giả thuyết, ta cần xem khi nào từng nguồn thực sự đổi giá trị.

### Đọc mỗi 5 giây, vì sao số byte vẫn đứng yên?

Có ba thời điểm cần phân biệt. Gói tin đi qua cổng, giá trị mới xuất hiện qua giao thức giám sát, rồi Prometheus đọc và lưu giá trị đó. Mỗi lần Prometheus đọc dữ liệu được gọi là một lượt scrape. Hai lượt đọc thành công liên tiếp vẫn có thể trả về cùng một giá trị.

#### Nhóm đã kiểm tra ở đâu?

Với gNMI, router gửi mẫu theo đăng ký 5 giây của gNMIc. Với SNMP, Prometheus gọi `snmp_exporter` mỗi 5 giây để hỏi router. Để kiểm tra riêng đường SNMP, trong lần 1 nhóm còn dùng `snmpget` từ máy A hỏi thẳng router qua SNMPv3 mỗi 2 giây. Hai lần sau không có truy vấn bổ sung này.

Trong [tệp snmp-direct.csv](../experiments/raw/20261214T024629779991Z/snmp-direct.csv), cột `ifHCInOctets.16382` bắt đầu pha thuận ở 608 byte. Bảng ghi các lần thấy giá trị RX mới trên cổng 1/1 ở pha thuận lần 1. Thời gian tính từ lúc bắt đầu lệnh phát tải, làm tròn đến 0,1 giây. Các lượt đọc lặp lại cùng giá trị đã được lược bỏ.

| Sau khi bắt đầu | RX tích lũy (B) | Tăng từ lần trước (B) | Cách nhau |
|---|---:|---:|---:|
| 6,5 giây | 3.017.224 | 3.016.616 | — |
| 26,5 giây | 13.709.308 | 10.692.084 | 20 giây |
| 46,5 giây | 24.401.462 | 10.692.154 | 20 giây |
| 66,5 giây | 34.408.156 | 10.006.694 | 20 giây |
| 86,5 giây | 39.343.894 | 4.935.738 | 20 giây |

#### Điều gì xảy ra ở giây thứ 75?

Lệnh phát tải đã kết thúc nhưng giá trị mới nhất khi đó vẫn là 34.408.156 byte. Khoảng 11,5 giây sau, phép đọc trực tiếp mới thấy thêm 4.935.738 byte. Nếu đổi chiều ngay, số byte này có thể rơi vào phép tính của pha sau.

Nhịp khoảng 20 giây đã xuất hiện khi hỏi trực tiếp router. Tăng tần suất đọc của Prometheus chưa chắc làm số liệu mới xuất hiện sớm hơn. Đây là quan sát trên lab này. Nhóm chưa xác định cơ chế bên trong router và chưa có căn cứ coi 20 giây là đặc tính chung của SNMP.

### Script quyết định lúc nào được chuyển pha?

Mở [scripts/experiment.py](../scripts/experiment.py) và bắt đầu từ hàm `measure_phases`. Hàm này điều khiển thứ tự đo nền, phát thuận, phát ngược và theo dõi sau khi dừng. Mỗi đợt có hai mốc kết thúc riêng. `load_end` ghi lúc lệnh iperf3 kết thúc. `end` là biên cuối dùng để tính tổng byte sau khi kiểm tra cả hai nguồn.

#### Bước 1. Đo nền trước khi tạo tải

Trong 60 giây đầu, hai máy chưa phát tải thử. Hàm `tail_rates` lấy mức tăng byte trong 30 giây cuối, nhân 8 để đổi sang bit rồi chia cho khoảng cách thực giữa hai mẫu tính bằng giây. Mỗi cổng có RX và TX, mỗi hướng được đo bằng hai nguồn. Như vậy có tám tốc độ nền riêng để đối chiếu.

#### Bước 2. Phát tải rồi chờ từng chuỗi về nền

Sau 75 giây ở mức đặt 4 Mbit/s, hàm `settled_end` chờ ít nhất 30 giây. Khoảng này bao phủ một chu kỳ cập nhật SNMP đã quan sát và thêm hai lượt đọc 5 giây. Hàm `recovery_problems` kiểm tra lại tốc độ của từng chuỗi trong 30 giây gần nhất.

Ví dụ, nếu tốc độ nền của một chuỗi là 51 bit/s, mức chấp nhận là 1.051 bit/s vì script cho phép dao động thêm 1.000 bit/s. Nếu còn một chuỗi vượt mức riêng của nó, script chờ và kiểm tra lại. Vòng kiểm tra có thời hạn 90 giây. Nếu chưa ổn định khi hết thời hạn, script báo lỗi.

| Thời gian chờ | Lần 1 | Lần 2 | Lần 3 |
|---|---:|---:|---:|
| Sau pha thuận | 46,1 giây | 50,1 giây | 51,1 giây |
| Sau pha ngược | 41,1 giây | 41,0 giây | 41,1 giây |

#### Bước 3. Chốt mẫu rồi mới tính sai lệch

Hàm `wait_for_scrapes` đợi Prometheus ghi thành công mẫu sau biên ở cả hai nguồn. Hàm `boundary_delta` vẫn dùng mẫu cuối tại hoặc trước mỗi biên. Nhờ vậy, script có thể đọc đủ dữ liệu đã ghi mà không cộng mẫu sau biên vào tổng. Sau đó, hàm `compare` tính phần trăm. Ngưỡng 5% không tham gia quyết định lúc dừng chờ.

### Tự kiểm tra một dòng CSV từ dữ liệu gốc

Chọn lần 1 có mã 20261214T024629779991Z. Mở [CSV lần 1](../experiments/results/20261214T024629779991Z.csv) và tìm dòng forward, ethernet-1/1, RX. Mở [forward.json](../experiments/raw/20261214T024629779991Z/forward.json) trong thư mục cùng mã ở experiments/raw. Hai tệp mô tả cùng một đợt phát thuận.

#### Tìm đúng cổng và đúng thời điểm

Trong `counters`, tìm `srl_interface_statistics_in_octets` của gNMI và `ifHCInOctets` của SNMP. Chọn `interface_name` hoặc `ifName` bằng ethernet-1/1. Chỉ số `ifIndex` của cổng này là 16382. Tránh chọn ethernet-1/1.0 vì đó là cổng con. Mỗi cặp trong `values` gồm thời điểm và số byte tích lũy.

| Mốc trong JSON | gNMI (byte) | SNMP (byte) | Lệch Δ |
|---|---:|---:|---:|
| `start`, bắt đầu | 608 | 608 | — |
| `load_end`, hết tải | 38.794.652 | 34.408.156 | 11,31% |
| `end`, ổn định | 39.343.894 | 39.343.894 | 0% |

#### Tính hai lần, chỉ đổi mốc cuối

Nếu chốt ngay, lấy mỗi số ở hàng `load_end` trừ 608. Hai nguồn tăng 38.794.044 và 34.407.548 byte. Hai nguồn chênh 4.386.496 byte. Lấy 100 × 4.386.496 / 38.794.044 được 11,31%. Nếu chốt sau khi ổn định, cả hai cùng tăng 39.343.894 − 608 = 39.343.286 byte. Đây là số ghi ở hai cột `delta_B` trong CSV.

Lặp lại trên sáu đợt phát của ba lần chạy, cùng dữ liệu và cùng mốc đầu, số dòng dưới 5% tăng từ 8/24 lên 24/24. Phép tính này chỉ thay mốc cuối. Trong lần chạy cũ ngày 13/12, các pha còn nối tiếp nhau ngay nên chỉ 2/8 dòng đạt. Hai kết quả đối chứng trả lời hai câu hỏi khác nhau.

#### Khi trình bày, cần nói đủ điều kiện nào?

Ba lần đo ở 4 Mbit/s cho thấy hai nguồn thống nhất về tổng byte từng đợt sau khi ổn định, kể cả byte nền trong lúc chờ. Biểu đồ Grafana lại thể hiện tốc độ trong cửa sổ trượt 30 giây. Hai đường tốc độ vẫn có thể khác nhau dù tổng byte cuối đợt bằng nhau.

### Đọc các cột còn lại mà không nhầm ý nghĩa

Tiếp tục với dòng RX cổng 1/1 pha thuận lần 1. Trong tên cột, gnmi và snmp cho biết nguồn nào cung cấp số liệu. Hậu tố B chỉ byte, s chỉ giây. CSV dùng dấu chấm cho phần thập phân, còn phần diễn giải ở đây dùng dấu phẩy.

#### Hai nguồn có đọc cùng một lúc không?

Các cột `t0` và `t1` ghi thời điểm thực của mẫu đầu và mẫu cuối dưới dạng số giây tính từ mốc Unix. Ở đầu đợt, lấy `gnmi_t0` trừ `snmp_t0` được 2,630 giây. Hai mẫu lệch thời gian nhưng đều ghi 608 byte vì chưa có tải. Đó là lý do nên đặt biên vào khoảng ít biến động.

Hàm `boundary_delta` loại cửa sổ nếu thiếu mẫu gần biên, có khoảng trống trên 10 giây hoặc thấy bộ đếm giảm. Hàm `compare` cũng loại trường hợp hai nguồn lệch nhau quá 5 giây tại một trong hai biên. Những kiểm tra này giúp phát hiện dữ liệu không đủ tin cậy để tính.

#### Có thể dùng `first_s` và `last_s` để xếp hạng tốc độ không?

Script tìm các lần tăng bộ đếm vượt 1 kbit/s giữa hai mẫu liên tiếp. `first_s` tính từ lúc bắt đầu lệnh tới mẫu tăng đầu tiên. `last_s` lấy thời điểm mẫu tăng cuối cùng trừ lúc lệnh kết thúc. Nếu mẫu đó nằm trước lúc lệnh kết thúc thì giá trị có thể âm.

| Mốc quan sát | gNMI | SNMP | Tính từ |
|---|---:|---:|---:|
| Mẫu tăng đầu tiên | 4,496 giây | 6,866 giây | Bắt đầu |
| Mẫu tăng cuối cùng | 4,457 giây | 11,830 giây | Hết tải |

Các số này phụ thuộc vào thời điểm phát lệnh, nhịp cập nhật của router và lịch đọc của Prometheus. Phép đọc SNMP trực tiếp thấy lần tăng cuối sau khoảng 11,5 giây, còn Prometheus ghi nhận sau 11,83 giây. Hai mốc thuộc hai đường quan sát khác nhau. Một dòng như vậy chưa đủ để xếp hạng hai giao thức.

#### Vì sao dòng ghi `ok` vẫn có thể lệch 100%?

Cột `status` ghi `ok` khi đủ dữ liệu tính tỷ lệ. Ở pha nền lần 1, gNMI tăng 70 byte và SNMP tăng 140 byte. Cột `abs_diff_B` ghi 70, còn `diff_pct` là 100%. Nếu gNMI tăng 0 byte, phép chia không xác định. Khi đó `status` ghi `zero-reference` và ô phần trăm để trống, kể cả khi hai nguồn cùng tăng 0 byte.

## Tra cứu cấu hình đang chạy ngày 14/12

Trên mạng quản trị topic08-mgmt, eth0 của A và B lần lượt là 172.20.8.21 và 172.20.8.22. Hai đường eth1 nối e1-1 và e1-2 dành cho tải. [Kết quả traceroute](../evidence/final/system.log) và [địa chỉ router](../evidence/final/router.txt) xác nhận hop giữa. Grafana đọc qua datasource UID prometheus tại http://prometheus:9090. Prometheus lấy dữ liệu tại gnmic:9804/metrics và snmp-exporter:9116/snmp với module if_mib, profile topic08_v3. Exporter truy vấn 172.20.8.11:161/UDP. Chỉ 9804, 9090 và 3000 được bind loopback trên VM.

Với mỗi tên vật lý ethernet-1/1 và ethernet-1/2, [gNMIc](../configs/gnmic/gnmic.yml) đăng ký `/interface[name=…]/statistics` và `/interface[name=…]/oper-state`. Các lá in-octets, out-octets, in-packets và out-packets thành `srl_interface_statistics_{in,out}_{octets,packets}` theo từng tổ hợp, nhãn interface_name. Trạng thái up thành 1, trạng thái khác thành 0 trong srl_interface_oper_state. Sau 30 giây không cập nhật, metric hết hạn. Vì vậy khi rule hết firing phải kiểm tra thêm cổng UP và nguồn còn hoạt động.

Containerlab cấp CA riêng. Trước khi cấu hình router, lab_security.py xác minh chứng chỉ và IP qua TLS. gNMIc mount chỉ đọc ca.pem vào /etc/gnmic-ca.pem. Khi CA đổi, start.sh tính lại dấu vân tay cấu hình để Compose nạp lại collector. SNMPv3 authPriv dùng SHA-256 xác thực và AES-128 bảo mật nội dung. Nhóm community mặc định bị vô hiệu hóa. Các khóa tạm được truyền qua stdin tới tmpfs và dọn khi thoát. .env quyền 600 nằm ngoài Git, người có quyền Docker vẫn có thể xem biến môi trường. Không gửi file runtime, khóa riêng hoặc đầu ra Compose đã nội suy. [Kiểm tra TLS và quyền truy cập](../evidence/final/system.log) và [kết quả datasource](../evidence/final/health.json) ghi nhận hai lớp kiểm tra riêng.
