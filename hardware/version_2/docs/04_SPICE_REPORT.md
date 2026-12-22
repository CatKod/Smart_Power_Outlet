# Smart Power Outlet `version_2` — Báo cáo Mô phỏng SPICE (Gate 4)

- **Công cụ giải thực tế:** `ngspice-47` 64-bit KLU (`D:\PCB\tools\ngspice\Spice64\bin\ngspice_con.exe`, nhiệt độ chuẩn `27 °C`)
- **Ngày chạy:** 2026-12-21
- **Thư mục dữ liệu:** [`../sim/`](../sim/) (4 netlist `.cir`, 4 log `.log`, 4 bảng sóng `.dat`)
- **Kết quả tổng thể:** **4 / 4 mạch trọng yếu ĐẠT (PASS)** — không có lỗi thiết kế điện học nghiêm trọng nào trước khi sang bước Placement (Gate 5).

---

## Tổng hợp kết quả đo thực tế (`ngspice-47`)

| # | Mạch mô phỏng | Netlist | Thông số đo thực tế | Ngưỡng thiết kế | Kết luận |
| --- | --- | --- | --- | --- | :---: |
| **1** | **Mạch lái Relay + Flyback** (`PC817` CTR=50% + `S8050` + `G5LE-14` + `1N4148`) | [`01_relay_driver_flyback.cir`](../sim/01_relay_driver_flyback.cir) | `I_LED = 1.93 mA`<br>`V_ce(sat) = 0.199 V`<br>`I_coil = 76.2 mA` (`V_coil = 4.80 V`)<br>`V_spike_max = 5.82 V`<br>`V_be(idle) = 53.2 nV`, `I_coil(idle) = 10.5 pA` | `V_ce(sat) < 0.3 V`<br>`V_coil ≥ 3.75 V`<br>`V_spike < 25 V` (`V_CEO`)<br>`I_coil(idle) ≈ 0` | **✅ ĐẠT** |
| **2** | **Mạch RC khởi động `EN / RESET`** (`R7 = 10 kΩ`, `C13 = 100 nF`) | [`02_en_reset_rc.cir`](../sim/02_en_reset_rc.cir) | `t(3V3 = 2.8V) = 0.848 ms`<br>`t(EN = 2.475V) = 1.928 ms`<br>Trễ sau ổn định: **`1.08 ms`**<br>*(Tham chiếu `1 µF`: `13.5 ms`)* | Trễ `EN` ≥ `50 µs` sau khi `3V3` ổn định (ESP32-S3 datasheet) | **✅ ĐẠT** |
| **3** | **Power Tree & Load Step** (`HLK-5M05` + `D9 1N5819` + `AMS1117-3.3` + bước tải WiFi 250 mA + 3 Relay 240 mA) | [`03_power_oring_ldo.cir`](../sim/03_power_oring_ldo.cir) | **Chế độ AC:** `+5V_min = 4.959 V`, `+3V3_min = 3.288 V`<br>**Chế độ chỉ USB-C:** `+5V_USB = 4.689 V`, `+3V3_USB = 3.288 V`<br>Tổn hao LDO ≈ **`0.42 W`** | `+3V3 > 3.0 V` (tránh brown-out)<br>Biên dropout LDO > `1.15 V` | **✅ ĐẠT** |
| **4** | **Level Shifter `BSS138`** (`3.3V ↔ 5V` cho `PZEM-004T` @ `9600 bps`, `R = 4.7 kΩ`) | [`04_pzem_level_shifter.cir`](../sim/04_pzem_level_shifter.cir) | **3.3V→5V:** `V_OL = 0.091 V`, `V_OH = 5.000 V`, **`t_r = 0.712 µs`**<br>**5V→3.3V:** `V_OL = 0.089 V`, `V_OH = 3.300 V`, **`t_r = 0.182 µs`** | `V_OL < 0.4 V`<br>`t_r << 104 µs` (chu kỳ 1 bit 9600 bps) | **✅ ĐẠT** |

---

## Nhận xét kỹ thuật & Lưu ý chuyển sang Gate 5 (Placement)

1. **Độ bền lão hóa Opto `PC817` (tùy chọn tối ưu):** Với `R_OP = 1 kΩ` ở `3.3V`, dòng LED `I_LED = 1.93 mA` đủ kéo bão hòa `S8050` ngay cả ở trường hợp xấu `CTR = 50%` (`V_ce(sat) = 0.199 V`). Nếu muốn tăng biên an toàn lão hóa quang sau nhiều năm sử dụng, có thể chọn `R_OP = 330 Ω` hoặc `470 Ω` (khi hàn tay gói `1206` có thể đổi bất kỳ lúc nào mà không cần sửa footprint!).
2. **Tản nhiệt `AMS1117-3.3`:** Công suất tiêu tán ~`0.42 W` ở chế độ WiFi TX đỉnh — sang **Gate 5/6** cần bố trí vùng đồng tản nhiệt rộng (copper pour + thermal vias) cho tab `OUT` của `U3`.
3. **Giới hạn của SPICE:** SPICE không mô phỏng **creepage/clearance AC 220V (IEC 60664-1)**, độ rộng đường đồng chịu dòng **10A**, hay phân bố nhiệt PCB — các hạng mục này sẽ được kiểm soát chặt ở **Gate 5 (Placement duyệt tay)**, **Gate 6 (Saturn PCB Toolkit + `excludeNets`)**, và **Gate 7 (KiPI)**.
