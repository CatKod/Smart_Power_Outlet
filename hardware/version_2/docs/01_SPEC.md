# Smart Power Outlet `version_2` — Đặc tả Yêu cầu Kỹ thuật (Gate 1: `01_SPEC.md`)

- **Dự án EasyEDA Pro:** `SmartOutlet_v2`
- **Trang sơ đồ khối:** `0_BLOCK_DIAGRAM` (trong `Schematic1`)
- **Ngày lập:** 2026-12-20
- **Cơ sở:** Nâng cấp từ `../version_1/` theo 5 góp ý của giảng viên hướng dẫn.

---

## 1. Năm (5) nâng cấp bắt buộc so với `version_1`

| # | Góp ý của thầy | Yêu cầu kỹ thuật cụ thể trên `version_2` | Mức độ |
| --- | --- | --- | --- |
| **1** | Silkscreen ghi thêm thông tin | Ghi rõ tên từng khối chức năng (viền phân vùng), cảnh báo cao áp `AC 220V / HIGH VOLTAGE`, ký hiệu kênh `CH1`/`CH2`, hướng & tên từng chân cho toàn bộ header (`I2C`, `GPIO EXP`, `UART0`, `PZEM`, `AC IN`, `LOAD 1/2`), điện áp định mức (`250VAC / 10A`), tên dự án & version (`SmartOutlet v2.0`). | **Must-have** |
| **2** | Linh kiện dán ưu tiên `1206` | Toàn bộ điện trở, tụ gốm, LED chỉ thị SMD ưu tiên dùng gói **`1206`** (sẵn có, dễ hàn tay/sửa chữa). Gói **`0603`** chỉ dùng khi bắt buộc theo footprint/mật độ ở lab (nếu có). | **Must-have** |
| **3** | Thêm relay (tổng **3 relay**) | Nâng từ 1 kênh lên **3 kênh Relay độc lập (`K1` = CH1, `K2` = CH2, `K3` = CH3)**: `Omron G5LE-1A4` (SPST-NO, 10A / 250VAC), mỗi kênh có opto cách ly `PC817` riêng, transistor lái riêng, diode dập xung ngược (flyback) riêng và LED báo trạng thái đóng/cắt. | **Must-have** |
| **4** | Header mở rộng GPIO 3 hàng `2.54 mm` | Tất cả các chân GPIO **không dùng đến** của ESP32-S3 (tránh chân strapping/PSRAM/USB) được kéo ra hàng rào cắm `2.54 mm` **3 hàng song song**: 1 hàng **Signal (GPIO)** + 1 hàng **`GND`** + 1 hàng **`VCC` (`3V3`)** để cắm trực tiếp module/cảm biến ngoài. | **Must-have** |
| **5** | Header mở rộng **I2C 4 chân** | Trích riêng 1 header **`1×4` (`2.54 mm`)** chuẩn I2C: **`3V3` / `GND` / `SDA` / `SCL`**, gắn sẵn điện trở kéo lên (`4.7 kΩ`, gói `1206`) lên `3V3`. | **Must-have** |

---

## 2. Cấu trúc khối chức năng (Must-have — Kế thừa từ `v1` + nâng cấp `v2`)

1. **Khối nguồn sơ cấp & Bảo vệ AC 220V (HV):**
   - Terminal đầu vào `AC 220V` (`L`, `N`, `PE`).
   - Cầu chì bảo vệ quá dòng `F1` + tụ chống sét/quá áp MOV `RV1` (`14D471K`).
   - Nguồn cách ly `PS1`: `HLK-PM01` (`85–265 VAC → 5V / 600 mA / 3W`).
2. **Khối đóng cắt 3 tải AC 220V (`K1`, `K2`, `K3`):**
   - 3× Relay `G5LE-1A4` (10A / 250VAC SPST-NO) → 3 cặp terminal đầu ra `LOAD1`, `LOAD2`, `LOAD3`.
   - Cách ly quang hoàn toàn qua 3× `PC817` nằm ngay ranh giới cách ly sơ cấp ↔ thứ cấp.
3. **Khối đo điện năng (`PZEM-004T V3.0`):**
   - Header 4 chân (`5V / GND / TX / RX`), qua mạch chuyển mức hai chiều `5V ↔ 3.3V` (BSS138/NPN tương đương) vào UART của ESP32-S3.
4. **Khối nguồn thứ cấp SELV (`5V → 3.3V`):**
   - Nguồn `5V` chọn từ `HLK-PM01` hoặc `USB-C` (có diode chống ngược).
   - LDO `AMS1117-3.3` cấp `3V3` ổn định cho ESP32-S3, I2C và header mở rộng (có tụ bypass gói `1206`).
5. **Khối vi điều khiển (`ESP32-S3-WROOM-1-N16R8`):**
   - Nút nhấn `BOOT` (`IO0`), `RESET` (`EN`), tụ lọc sát chân nguồn (1206), vùng Keepout ăng-ten mép trên.
6. **Khối nạp & Debug (`USB-C` + `CH340C`):**
   - `USB-C` + bảo vệ ESD `USBLC6-2SC6`.
   - `CH340C` (SOP-16) + mạch auto-reset 2 transistor.
   - Header `UART0` debug (`TX0`, `RX0`, `GND`).
7. **Khối mở rộng mới (`v2`):**
   - **I2C Expansion (`1×4`, `2.54 mm`):** `3V3`, `GND`, `SDA`, `SCL` (+ pull-up `4.7 kΩ` 1206).
   - **GPIO Expansion (`3×N`, `2.54 mm`):** Hàng `SIG` (các GPIO trống) + Hàng `GND` + Hàng `3V3`.

---

## 3. Ràng buộc an toàn điện (AC 220V — IEC 60664-1) & Gia công

- **Phân vùng vật lý:** Tách biệt hoàn toàn **Primary Zone (AC 220V)** ở bên trái và **Secondary Zone (SELV 5V/3.3V)** ở bên phải.
- **Khoảng cách cách ly (Creepage / Clearance):** Tối thiểu **`≥ 6.0 mm`** giữa mọi đường đồng sơ cấp (`HV_L`, `HV_N`, tiếp điểm relay) và thứ cấp (`GND`, `3V3`, `5V`, tín hiệu). Cân nhắc khoét rãnh cách ly (*isolation slot / milling*) dưới `PC817` và `HLK-PM01`.
- **Luật đi dây (`excludeNets`):** Các net `HV_L`, `HV_N`, `HV_L_FUSED`, `HV_L_OUT1`, `HV_L_OUT2`, `HV_L_OUT3`, `PE` bắt buộc đưa vào `excludeNets` — **không giao cho AI/autorouter**, tính độ rộng đường đồng chịu tải **10A** trên **Saturn PCB Toolkit V8.48** và đi dây tay.
- **Số lớp & độ dày đồng (cần chốt ở Gate 1):** Đề xuất giữ **2 lớp / 2 oz** (như `v1`, tối ưu chi phí & chịu dòng 10A) hoặc nâng lên **4 lớp** nếu cần mặt phẳng GND/Power tối ưu EMI.
- **Kích thước bo (cần chốt ở Gate 1):** Dự kiến khoảng **`~165–175 × 100–110 mm`** (đủ thoáng cho 3 relay `G5LE-1A4`, khoảng cách cách ly ≥ 6 mm, linh kiện `1206`, header `GPIO 3×N` và `I2C 1×4`).

---

## 4. Cấu trúc trang sơ đồ nguyên lý (theo chuẩn PDF tham khảo)

| Sheet | Tên trang | Nội dung |
| --- | --- | --- |
| **Sheet 1** | `OVERVIEW` | Sơ đồ khối tổng thể (Power Tree bên trái + `MCU` dọc trung tâm + các khối liên kết mũi tên ngang có nhãn giao thức) |
| **Sheet 2** | `POWER SUPPLY` | Nguồn AC 220V → `F1`/MOV → `HLK-PM01` → `5V` → `AMS1117-3.3` → `3.3V` + Diode OR-ing USB-C |
| **Sheet 3** | `COMMUNICATION & I2C` | `USB-C` + ESD `USBLC6-2SC6` + `CH340C`, `UART0 Debug`, `PZEM-004T` Level Shifter, `I2C 1×4` (pull-up `4.7k` 1206) |
| **Sheet 4** | `RELAY OUTPUT (3 CH)` | 3 kênh relay độc lập (`K1`, `K2`, `K3`): `PC817` + transistor lái + flyback diode + LED trạng thái |
| **Sheet 5** | `MCU (ESP32-S3)` | `ESP32-S3-WROOM-1-N16R8`, nút `BOOT`/`EN`, tụ bypass `1206`, header mở rộng **GPIO 3 hàng `2.54 mm`** (`SIG`/`GND`/`3V3`) |
