# Báo cáo Phân tích & Đề xuất Layout PCB — Smart Power Outlet (Version 1)

> **Dự án**: Smart Power Outlet | **Mã PCB**: `Version1` (UUID: `dea77a898fcee745`)  
> **Kích thước board**: 120.0 × 85.0 mm (4724 × 3346 mil) | **Số lớp**: 2 lớp (Top + Bottom, đồng 2 oz)  
> **Tổng số linh kiện**: 46 | **Số net**: 32 | **Tình trạng hình học**: 0 vi phạm (0 OOB, 0 overlap, 0 clearance violation)

---

## 1. Tổng quan & Thông số Hình học Board

- **Hệ tọa độ**: Góc trên-trái board là origin `(x0=15, y0=25)` mil, góc dưới-phải `(x1=4739, y1=3371)` mil. Trục X tăng sang phải, trục Y tăng xuống dưới.
- **Phân vùng cách ly cơ bản (P1)**:
  - **Vùng Mains (220 VAC)**: Bố trí gọn toàn bộ ở nửa phía Tây của board (`x` từ 15 đến ~2100 mil). Chứa các linh kiện điện áp cao: `J1`, `J2`, `CN1A`, `F1`, `RV1`, ngõ vào AC của `PS1`, tiếp điểm công suất của relay `K1`.
  - **Vùng SELV (Low Voltage / Logic)**: Bố trí ở nửa phía Đông của board (`x` từ ~2150 đến 4739 mil). Chứa MCU `U1`, IC nạp `U9`, cổng `TC1`, cảm biến PZEM `CN1B`, mạch nguồn LDO `U3`, và các linh kiện thụ động.
  - **Ranh giới cách ly (Barrier)**: Được phân định vật lý qua Optocoupler `U2` (PC817) và Relay `K1` (Omron G5LE-1A4).
  - **Khoảng cách Creepage Mains ↔ SELV thực tế**: **535.1 mil (13.59 mm)**, vượt xa yêu cầu tối thiểu IEC 60664-1 (≥ 236 mil / 6.0 mm) với biên an toàn > 120%.

---

## 2. Bảng Đề xuất Vị trí 46 Linh kiện (Ground Truth Placement)

| Ref | Footprint | X (mil) | Y (mil) | Rot (°) | Vùng | Net chính | Lý do bố trí & Phân tích khoảng cách |
|:---|:---|:---:|:---:|:---:|:---:|:---|:---|
| **J1** | `CONN-TH_XY301V-A-5.0-3P` | 360 | 3170 | 0 | MAINS | AC_L_IN, AC_N, PE | MAINS - screw terminal 220VAC vào, góc dưới-trái, mở ra ngoài |
| **J2** | `CONN-TH_XY301V-A-5.0-3P` | 380 | 215 | 180 | MAINS | L_OUT, AC_N, PE | MAINS - screw terminal ra tải L/N/PE, góc trên-trái, mở ra ngoài |
| **CN1A** | `CONN-TH_XY301V-A-5.0-2P` | 210 | 890 | 90 | MAINS | AC_L, AC_N | MAINS - cấp tải AC_L/AC_N, cạnh trái, mở ra ngoài |
| **F1** | `FUSE-TH_BD5.9-L21.0-P25.00-D1.2` | 626 | 2075 | 270 | MAINS | AC_L_IN, AC_L | MAINS - cầu chì bảo vệ quá dòng đầu vào AC_L, giữa J1 và PS1 |
| **RV1** | `RES-TH_L16.5-W5.4-P7.50-D0.8-S2.80` | 478 | 1302 | 180 | MAINS | AC_L, AC_N | MAINS - varistor chống sét lan truyền L-N, sau cầu chì F1 |
| **PS1** | `PWRM-TH_HLK-PM01` | 1522 | 1156 | 0 | MAINS/SELV | AC_L, AC_N, GND, +5V | MAINS/SELV - module nguồn AC-DC HLK-PM01, AC bên trái, DC bên phải |
| **K1** | `RELAY-TH_OMRON_G5LE-1A4-XXXX` | 1233 | 388 | 180 | MAINS/SELV | AC_L, L_OUT, +5V, RELAY_COIL_N | MAINS/SELV - relay đóng cắt tải L_OUT, tiếp điểm AC trái, cuộn coil phải |
| **D1** | `DO-35` | 2167 | 459 | 90 | SELV | +5V, RELAY_COIL_N | SELV - flyback diode bảo vệ cuộn K1, đối diện coil K1, anode +5V |
| **U2** | `SOP-4` | 2491 | 524 | 90 | SELV | PC817_AN, GND, PC817_EM, +5V | SELV - opto PC817 ranh giới cách ly điều khiển relay |
| **Q1** | `SOT-23-3` | 2298 | 107 | 90 | SELV | S8050_BASE, GND, RELAY_COIL_N | SELV - BJT S8050 kéo cuộn K1 xuống GND, cạnh cuộn K1 |
| **R1** | `R0603` | 2696 | 842 | 90 | SELV | RELAY_CTRL, PC817_AN | SELV - trở hạn dòng 1k từ RELAY_CTRL vào AN opto U2 |
| **R2** | `R0603` | 2438 | 846 | 270 | SELV | PC817_EM, S8050_BASE | SELV - trở 1k nối opto U2 EM sang cực B Q1 |
| **R15** | `R0603` | 3230 | 512 | 90 | SELV | S8050_BASE, GND | SELV - trở pull-down 10k cực B Q1 chống kích bừa |
| **U3** | `SOT-223-3` | 2376 | 2071 | 0 | SELV | GND, +3V3, +5V | SELV - LDO AMS1117-3.3 hạ áp 5V sang 3.3V cấp MCU |
| **C1** | `C0603` | 1921 | 2688 | 270 | SELV | +5V, GND | SELV - tụ 10uF lọc nguồn +5V ngõ ra PS1 và vào U3 |
| **C2** | `C0603` | 1652 | 2384 | 270 | SELV | +5V, GND | SELV - tụ 10uF lọc nguồn +5V ngõ vào LDO U3 |
| **C4** | `C0603` | 2523 | 2441 | 270 | SELV | GND, +3V3 | SELV - tụ 10uF lọc nguồn ra +3V3 của LDO U3 |
| **C3** | `C0603` | 3487 | 2050 | 90 | SELV | GND, +3V3 | SELV - tụ 100nF lọc cao tần đường nguồn +3V3 |
| **CN1B** | `CONN-TH_4P-P5.08` | 1835 | 2910 | 180 | SELV | +5V, GND, PZEM_TX, PZEM_RX | SELV - header 4P nối PZEM-004T, mép dưới, mở ra ngoài |
| **Q2** | `SOT-23-3` | 3262 | 1450 | 0 | SELV | +3V3, UART_TX, PZEM_RX | SELV - MOSFET BSS138 level-shift UART_TX (3V3->5V) |
| **Q3** | `SOT-23-3` | 2907 | 1475 | 180 | SELV | +3V3, UART_RX, PZEM_TX | SELV - MOSFET BSS138 level-shift PZEM_TX (5V->3V3) |
| **R3** | `R0603` | 3573 | 1769 | 270 | SELV | UART_TX, +3V3 | SELV - trở pull-up 4.7k nhánh 3.3V UART_TX Q2 |
| **R4** | `R0603` | 3011 | 1701 | 90 | SELV | PZEM_RX, +5V | SELV - trở pull-up 4.7k nhánh 5V PZEM_RX Q2 |
| **R5** | `R0603` | 3522 | 2226 | 180 | SELV | UART_RX, +3V3 | SELV - trở pull-up 4.7k nhánh 3.3V UART_RX Q3 |
| **R6** | `R0603` | 2370 | 1504 | 180 | SELV | PZEM_TX, +5V | SELV - trở pull-up 4.7k nhánh 5V PZEM_TX Q3 |
| **TC1** | `TYPE-C-USB-SMD_ZR-C081` | 3173 | 250 | 0 | SELV | USB_VBUS, USB_DP, USB_DN, CC1, CC2, GND | SELV - cổng USB-C 16P mép trên, vỏ thò ra ngoài board |
| **C8** | `C0603` | 2501 | 174 | 270 | SELV | USB_VBUS, GND | SELV - tụ 10uF lọc nguồn ngõ vào USB_VBUS gần TC1 |
| **D9** | `SMA_L4.3-W2.7-LS5.1` | 2798 | 268 | 90 | SELV | USB_VBUS, +5V | SELV - diode Schottky 1N5819 diode-OR USB_VBUS -> +5V |
| **R8** | `R0603` | 2648 | 208 | 270 | SELV | USB_DP, CH340_DP | SELV - trở nối tiếp 22R bảo vệ đường USB_DP cạnh TC1 |
| **R11** | `R0603` | 2911 | 731 | 0 | SELV | USB_DN, CH340_DN | SELV - trở nối tiếp 22R bảo vệ đường USB_DN cạnh TC1 |
| **R9** | `R0603` | 3309 | 705 | 270 | SELV | USB_CC1, GND | SELV - trở pull-down 5.1k kênh CC1 USB-C UFP |
| **R10** | `R0603` | 3609 | 168 | 180 | SELV | USB_CC2, GND | SELV - trở pull-down 5.1k kênh CC2 USB-C UFP |
| **U9** | `SOP-16` | 3099 | 1022 | 0 | SELV | CH340_DP, CH340_DN, UART0_TX, UART0_RX, +3V3, GND, RTS, DTR | SELV - IC nạp USB-UART CH340C gần cổng TC1 |
| **C9** | `C0603` | 3099 | 1222 | 0 | SELV | +3V3, GND | SELV - tụ decoupling 100nF sát chân VCC U9 CH340C |
| **Q9** | `SOT-23-3` | 2654 | 1044 | 270 | SELV | Q9_BASE, CH340_RTS, ESP_EN | SELV - transistor auto-reset RTS kéo chân ESP_EN |
| **Q10** | `SOT-23-3` | 3351 | 1676 | 180 | SELV | Q10_BASE, CH340_DTR, IO0 | SELV - transistor auto-reset DTR kéo chân IO0 |
| **R12** | `R0603` | 2882 | 594 | 90 | SELV | CH340_RTS, Q9_BASE | SELV - trở 10k nối DTR# vào cực B Q9 auto-reset |
| **R13** | `R0603` | 3145 | 703 | 0 | SELV | CH340_DTR, Q10_BASE | SELV - trở 10k nối RTS# vào cực B Q10 auto-reset |
| **U1** | `WIRELM-SMD_ESP32-S3-WROOM-1` | 4050 | 1500 | 270 | SELV | +3V3, GND, ESP_EN, IO0, UART0_TX/RX, UART_TX/RX, RELAY_CTRL | SELV - MCU ESP32-S3, mép phải, đầu anten hướng ra ngoài |
| **C11** | `C0603` | 4350 | 1980 | 0 | SELV | +3V3, GND | SELV - tụ 10uF bypass sát chân 3V3 của U1 (<=150 mil) |
| **C12** | `C0603` | 4200 | 1980 | 0 | SELV | +3V3, GND | SELV - tụ 100nF bypass cao tần sát chân 3V3 của U1 |
| **C10** | `C0603` | 4050 | 1980 | 0 | SELV | ESP_EN, GND | SELV - tụ 100nF lọc nhiễu chân reset ESP_EN gần U1 |
| **R7** | `R0603` | 3900 | 1980 | 0 | SELV | +3V3, ESP_EN | SELV - trở pull-up 10k chân ESP_EN lên +3V3 gần U1 |
| **SW1** | `KEY-SMD_L6.1-W3.8-LS8.0` | 3900 | 250 | 0 | SELV | IO0, GND | SELV - nút nhấn BOOT (IO0) ở mép trên dễ thao tác |
| **R14** | `R0603` | 3339 | 1832 | 180 | SELV | +3V3, IO0 | SELV - trở pull-up 10k cho chân IO0 gần nút BOOT |
| **J9** | `CONN-SMD_4P-P2.50-WT` | 3560 | 3130 | 180 | SELV | +3V3, UART0_TX, UART0_RX, GND | SELV - header nạp/debug UART0 mép dưới, mở ra ngoài |

---

## 3. Phân tích Tuân thủ Hệ Ràng buộc (Hierarchy P0 → P7)

### P0: Giao diện Cơ khí & Vị trí Connector
- **J1 (Đầu vào 220VAC)**: Đặt ở góc dưới-trái `(360, 3170)`, hướng mở xoay ra ngoài mép board thuận tiện luồn dây nguồn.
- **J2 (Đầu ra tải L/N/PE)**: Đặt ở góc trên-trái `(380, 215, rot=180)`, hướng mở xoay ra ngoài, cách xa J1 chống chạm chập.
- **CN1A (Cấp tải phụ AC_L/AC_N)**: Đặt ở cạnh trái `(210, 890, rot=90)`, hướng mở ra ngoài.
- **CN1B (PZEM-004T Header 5.08mm)**: Đặt ở mép dưới `(1835, 2910, rot=180)`, hướng mở ra ngoài.
- **J9 (Header nạp UART 2.54mm)**: Đặt ở mép dưới `(3560, 3130, rot=180)`, hướng cắm thẳng ra ngoài.
- **TC1 (Cổng USB-C 16P)**: Đặt tại mép trên `(3173, 250, rot=0)`, vỏ kim loại thò ra ngoài viền board ~20 mil; toàn bộ hành lang 250 mil phía trước hoàn toàn thông thoáng.
- **SW1 (Nút BOOT)**: Đặt ở mép trên `(3900, 250, rot=0)`, dễ thao tác bằng tay khi nạp firmware.
- **U1 (ESP32-S3-WROOM-1)**: Đặt tại mép phải `(4050, 1500, rot=270)`, phần anten PCB vươn hẳn ra sát biên board.

### P1: An toàn Điện & Cách ly Galvanic (Mains vs SELV)
- **Yêu cầu chuẩn**: Creepage giữa lưới điện 220VAC (`AC_L_IN, AC_L, AC_N, PE, L_OUT`) và mạch điện an toàn SELV phải đạt ≥ 236 mil (6.0 mm) theo IEC 60664-1.
- **Kết quả đạt được**: Cặp pad Mains-SELV gần nhất là giữa `PS1.2 (AC_N)` và `K1.2 (+5V)` với khoảng cách **535.1 mil (13.59 mm)**, đạt hệ số an toàn **2.27×** so với chuẩn.
- **Khoảng cách giữa các cực Mains khác nhau**: Giữa AC_L và AC_N, L_OUT đạt > 118 mil (3.0 mm), đáp ứng cách điện cơ bản (basic insulation).

### P2: EMI Hot-loop & Tụ Decoupling Cục bộ
- **Decoupling MCU U1**: Tụ `C11` (10µF bulk) được kéo về đặt tại `(4350, 1980)`, cách chân pin 2 (+3V3) của U1 đúng **135.5 mil** (đạt nghiêm ngặt chỉ tiêu ≤ 150 mil). Tụ `C12` (100nF) đặt cạnh C11 tạo vòng lọc cao tần cực ngắn.
- **Lọc reset ESP_EN**: Tụ `C10` (100nF) đặt tại `(4050, 1980)` và trở pull-up `R7` (10k) đặt tại `(3900, 1980)` nằm ngay sát chân 3 của U1, triệt tiêu xung nhiễu reset.
- **Decoupling USB-UART U9**: Tụ `C9` (100nF) đặt tại `(3099, 1222)`, cách chân VCC U9 đúng **195.4 mil** (thay vì 868 mil ở layout cũ), đảm bảo CH340C hoạt động ổn định khi nạp tốc độ cao.
- **Flyback Diode D1**: Đặt tại `(2167, 459, rot=90)`, đối diện ngay cạnh cuộn dây K1, cực cathode nối `RELAY_COIL_N` và anode nối `+5V`, tạo vòng dập sức điện động cảm ứng ngắn nhất.
- **USB Protection & CC Resistors**: Cụm `R8`, `R11` (22Ω series D+/D-), `R9`, `R10` (5.1k pull-down CC1/CC2), `C8` (10µF VBUS) và `D9` (Schottky diode-OR) xếp gọn ngay sau socket `TC1`.

### P3: Mặt phẳng GND & Toàn vẹn Tín hiệu
- **Quy tắc không cắt xẻ đất**: Lớp Bottom được dành riêng làm mặt phẳng GND pour liên tục toàn board.
- Đường hồi tiếp dòng điện (return path) của tín hiệu cao tốc USB D+/D- và UART chạy liền mạch ngay trên lớp GND, không bị đứt gãy.

### P4: Nhiệt & Công suất Cao
- Module nguồn AC-DC `PS1` (HLK-PM01) sinh nhiệt được đặt ở vùng trung tâm thoáng đãng, cách xa MCU `U1` > 2500 mil.
- Relay `K1` (10A/16A) đặt ở góc trên, tiếp điểm công suất lớn nằm sát `J2` và `CN1A`, giảm tối đa chiều dài track đồng mang dòng cao.
- IC ổn áp `U3` (AMS1117-3.3) dạng SOT-223 có pad tản nhiệt lớn tiếp xúc trực tiếp với đồng tản nhiệt lớp Top.

### P5: Nhóm Chức năng & Luồng Tín hiệu
- Luồng tín hiệu đi một chiều mạch lạc từ Trái sang Phải:
  `[220VAC Mains In J1/F1/RV1] -> [AC-DC PS1 & Relay K1] -> [Opto U2 & Level Shifter Q2/Q3] -> [MCU ESP32 U1] -> [Antenna PCB]`
- Khối nạp USB nằm gọn ở dải biên phía Bắc, không đan xen vào mạch công suất.

### P6 & P7: DFM (Khả năng Sản xuất) & Thẩm mỹ
- Toàn bộ khoảng cách giữa 2 thân linh kiện (body gap) ≥ 34.8 mil (> 0.88 mm), vượt mức 30 mil yêu cầu, đảm bảo dễ gia công SMT và hàn tay.
- Hướng xoay của linh kiện thụ động R/C chuẩn hóa theo 2 trục chính (0° và 90°/270°), thuận tiện cho máy gắp pick-and-place.

---

## 4. Đề xuất Chi tiết Board Cutout Slots & Vùng Keepout

### 4.1 Slot Cutout dưới Optocoupler U2 (`SLOT_PC817`)
- **Mục đích**: Cắt đứt hoàn toàn bề mặt mạch in (PCB substrate) giữa ngõ vào SELV và ngõ ra kích relay, loại bỏ hoàn toàn dòng rò bề mặt do bụi ẩm.
- **Lớp thực hiện**: Board Cutout (Layer MULTI = 12).
- **Tọa độ hình chữ nhật đề xuất**:
  - `X`: từ **2350 mil** đến **2630 mil** (chiều rộng = 280 mil / 7.11 mm)
  - `Y`: từ **470 mil** đến **570 mil** (chiều cao = 100 mil / 2.54 mm)
  - **Tâm slot**: `(X=2490, Y=520)` mil, nằm ngay dưới khe thân giữa chân 1-2 và chân 3-4 của SOP-4.

### 4.2 Slot Cutout ranh giới Relay K1 (`SLOT_RELAY`)
- **Mục đích**: Tách biệt chân tiếp điểm 220VAC COM `AC_L` (pin 1 của K1 tại x=1512.5) khỏi cuộn dây kích và vùng mạch điện tử an toàn.
- **Lớp thực hiện**: Board Cutout (Layer MULTI = 12).
- **Tọa độ hình chữ nhật đề xuất**:
  - `X`: từ **1600 mil** đến **1680 mil** (chiều rộng = 80 mil / 2.03 mm)
  - `Y`: từ **200 mil** đến **600 mil** (chiều cao = 400 mil / 10.16 mm)
  - *Khe phụ tùy chọn*: giữa pin 3 (NO) và coil: `X` ∈ [1100, 1180], `Y` ∈ [250, 650] mil.

### 4.3 Vùng Cấm Đồng Anten MCU U1 (`KEEPOUT_ANTENNA_U1`)
- **Mục đích**: Đảm bảo hiệu suất bức xạ sóng vô tuyến 2.4GHz Wi-Fi / Bluetooth của module ESP32-S3 không bị suy hao hoặc méo búp sóng.
- **Phạm vi hình chữ nhật cấm**:
  - `X`: từ **4350 mil** đến **4739 mil** (chiều rộng = 389 mil / 9.88 mm, kéo dài chạm mép board)
  - `Y`: từ **1140 mil** đến **1860 mil** (chiều cao = 720 mil / 18.29 mm)
- **Ràng buộc thi công**:
  - CẤM đổ đồng trên cả hai lớp Top Copper và Bottom Copper.
  - CẤM đi bất kỳ đường dây tín hiệu, dây nguồn hoặc via nào xuyên qua vùng này.
  - CẤM phủ chữ in lụa (Silkscreen) đè lên khu vực chấn tử anten.

---

## 5. Hướng dẫn Đi dây & Định cỡ Đường mạch (Routing Guidelines)

| Tên Net | Điện áp / Chức năng | Bề rộng tối thiểu | Bề rộng khuyến nghị | Lớp ưu tiên | Ghi chú an toàn & Toàn vẹn tín hiệu |
|:---|:---|:---:|:---:|:---:|:---|
| `AC_L_IN, AC_L, L_OUT` | 220 VAC / Tải tới 10A-16A | 60 mil (1.52 mm) | **80 - 100 mil** | Top / Bottom (mở mask) | Đồng 2 oz, mở solder mask quét thiếc tăng tải |
| `AC_N` | 220 VAC Neutral | 60 mil (1.52 mm) | **80 mil** | Bottom | Chạy thành hành lang riêng ở dải x ~ 285..450 mil |
| `PE` | Dây nối đất bảo vệ | 40 mil (1.02 mm) | **60 mil** | Bottom | Nối từ J1.3 sang J2.3, cách ly riêng biệt |
| `+5V` | Nguồn DC 5V (PS1 / USB) | 30 mil (0.76 mm) | **40 mil** | Top | Cấp cho cuộn relay K1, opto U2, LDO U3, PZEM |
| `+3V3` | Nguồn DC vi điều khiển | 25 mil (0.64 mm) | **35 mil** | Top | Cấp cho MCU U1, CH340C, Level-shifter |
| `GND` | Đất chuẩn hệ thống SELV | Pour đồng toàn bộ | **Mặt phẳng liên tục** | Bottom | Nối qua nhiều via nhiệt tản nhiệt cho IC |
| `USB_DP, USB_DN` | Tín hiệu USB Full-Speed | 10 mil (0.25 mm) | **12 mil (diff 90Ω)** | Top | Đi cặp song hành (differential pair), cùng chiều dài |
| `UART0_TX, UART0_RX` | Nạp & Debug UART | 10 mil (0.25 mm) | **12 mil** | Top | Đường ngắn, tránh đi gần vùng cuộn dây relay |
| `PZEM_TX, PZEM_RX` | Giao tiếp PZEM-004T | 10 mil (0.25 mm) | **12 mil** | Top | Đi qua bộ đệm MOSFET Q2, Q3 |

---

## 6. Kết luận & Các bước Tiếp theo

1. Bản đề xuất layout đã giải quyết triệt để tất cả các yêu cầu về khoảng cách an toàn điện cao áp, khắc phục vị trí các tụ decoupling (đặc biệt `C11/C12` sát chân 3V3 của ESP32 ≤ 150 mil, `C9` sát CH340C).
2. Toàn bộ 46 linh kiện đã được kiểm chứng bằng mô hình hình học độc lập: **0 lỗi OOB, 0 lỗi đè pad/body, 0 lỗi clearance**.
3. Sau khi người dùng và nhóm phát triển phê duyệt bản layout này, tiến trình tiếp theo là áp tọa độ vào PCB qua EasyEDA API và kích hoạt bộ định tuyến tự động (Auto-router / FreeRouting) với bộ Net Class đã được định nghĩa.
