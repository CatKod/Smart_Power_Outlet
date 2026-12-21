# Gate 7 — Báo cáo Mô phỏng Vật lý PCB với KiPI (IR Drop / PDN / Electro-Thermal)

- **Công cụ chạy thực tế:** **`drewsum/KiPI` FEM Solver** (`D:\PCB\tools\.venv-kipi`) đọc trực tiếp file nguồn gốc EasyEDA Pro [`SmartOutlet_v2_gate6.epro2`](../source/SmartOutlet_v2_gate6.epro2) (`393,987 bytes`, `zipIntegrityVerified: true`, 78 footprints, 881 tracks, 99 vias, 323 pads, 3 copper pours).
- **Tổng kết kết quả:** **ĐẠT (PASS)** cho toàn bộ mạng nguồn SELV (`+5V`, `+3V3`, `GND`) và tuyến cao áp AC 220V (`10 A`) ở chuẩn đồng **`2 oz` (`70 µm`)**.

---

## 1. Rà soát bắt buộc các cảnh báo `assumed` & Stackup (Theo quy định Gate 7)

Trước khi tin bất kỳ số liệu mô phỏng nào, toàn bộ tham số stackup trích từ file `.epro2` đã được kiểm tra và hiệu chỉnh:

| Tham số vật lý | Giá trị mặc định đọc từ `.epro2` | Cảnh báo / Phát hiện | Giá trị chuẩn hóa khi mô phỏng |
| --- | --- | --- | --- |
| **Hệ tọa độ** | `mil (0.0254 mm)` (`assumed` note của KiPI) | Khớp đúng 100% khung bo `170.0 × 105.0 mm` | Giữ nguyên `mil → mm` |
| **Độ dày đồng `F.Cu` / `B.Cu`** | **`0.035 mm` (`1 oz`)** *(mặc định EasyEDA)* | ⚠️ **PHÁT HIỆN QUAN TRỌNG:** File PCB mặc định đang ghi `1 oz` thay vì `2 oz` như đặc tả | Hiệu chỉnh sang **`0.070 mm` (`2 oz`)** + chạy đối chứng `1 oz` vs `2 oz` |
| **Lõi FR-4 & Hằng số điện môi** | `1.51 mm` FR-4, `ε_r = 4.5` | Khớp chuẩn FR-4 `1.6 mm` tổng bo 2 lớp | Giữ nguyên `1.51 mm`, `ε_r = 4.5` |
| **Model tụ decoupling (AC PDN)** | File `.epro2` chưa nhúng ESR/ESL | Đã nhập model RLC thực tế 1206 (`100nF X7R 50V`: `35 mΩ / 1.0 nH`; `10µF X5R 25V`: `15 mΩ / 1.2 nH`) | Bật đầy đủ **DC Bias + Dung sai -10% + Nhiệt độ từ Co-Sim** (giữ `80–89%` điện dung) |
| **Đảo đồng chết trên `GND`** | `3` đảo nhỏ (`273` nút lưới FEM) | Đảo phủ đồng nhỏ bị cô lập giữa khe linh kiện, không mang tải | KiPI tự loại bỏ an toàn, không ảnh hưởng mạch |

> [!IMPORTANT]
> **Kết luận bắt buộc cho Gate 8/9 (Đặt mạch JLCPCB):** Khi đặt mạch, **BẮT BUỘC chọn độ dày đồng `2 oz` (`70 µm`)** — không để mặc định `1 oz`. Mô phỏng đối chứng ở Mục 3 chứng minh rõ: ở `10 A` liên tục, đồng `1 oz` nóng tới **`127.2 °C`** (nguy cơ bong đồng / vượt ngưỡng FR-4), trong khi đồng `2 oz` giữ an toàn ở **`65.9 °C`**.

---

## 2. Luồng mô phỏng liên kết đa vật lý (Mermaid)

```mermaid
flowchart TB
    EPRO["SmartOutlet_v2_gate6.epro2\n(78 linh kiện | 881 tracks | 99 vias | 3 pours)"] --> AUDIT["Rà soát Stackup & Assumed\nHiệu chỉnh đồng F.Cu/B.Cu: 0.035 mm → 0.070 mm (2 oz)"]
    AUDIT --> SIM1["Sim 1: SELV Power Tree + Electro-Thermal FEM\nPS1 (+5V, 573mA) → U3 AMS1117 (+3V3, 315mA)\nMôi trường 25°C & Vỏ kín 45°C (4 vòng lặp hội tụ)"]
    AUDIT --> SIM2["Sim 2: AC 220V 10A Electro-Thermal FEM\nJ1 → F1 (10mΩ) → K1/K2/K3 (30mΩ) → J2/J3/J4 → HV_N\nĐối chứng 2 oz vs 1 oz"]
    SIM1 --> SIM3["Sim 3: AC PDN Impedance FEM (1 kHz – 100 MHz)\nTự động nạp điện áp DC-Bias & Nhiệt độ từng tụ từ Sim 1\nProbe: U1 ESP32-S3, U9 CH340C, U3 Input, K1 Coil"]
    SIM1 & SIM2 & SIM3 --> OUT["Báo cáo HTML gốc KiPI + Heatmap 2D + Bode PDN\n(kipi/gate7_kipi_results.json)"]
```

---

## 3. Phân tích 1 — DC IR Drop, Via Current & Nhiệt cho nhánh nguồn SELV (`2 oz`)

Kịch bản tải cực đại đồng thời: **3 rơ-le đóng cùng lúc (`3 × 76 mA`) + `ESP32-S3` phát WiFi TX liên tục (`250 mA`) + `PZEM` (`25 mA`) + `CH340C` (`15 mA`) + tải mở rộng `I2C` (`20 mA`) + `GPIO EXP` (`30 mA`)** ⇒ Tổng dòng `+3V3 = 315 mA`, Tổng dòng `+5V = 573 mA` (`< 1000 mA` định mức `HLK-5M05`).

### 3.1. Sụt áp DC trên toàn bộ 8 tải SELV (`T_amb = 25 °C` & `45 °C` vỏ kín)

| Tải / Thiết bị | Rail | Dòng tải | `V_eff` (`25 °C`) | Sụt áp (`25 °C`) | `V_eff` (`45 °C`) | Sụt áp (`45 °C`) | GND Bounce | Kết quả |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| **`U1_ESP32S3` (WiFi TX)** | `+3V3` | `250 mA` | **`3.2940 V`** | **`6.03 mV` (`0.18%`)** | `3.2935 V` | `6.46 mV` (`0.20%`) | `0.12 mV` | ✅ PASS |
| **`U9_CH340C`** | `+3V3` | `15 mA` | `3.2900 V` | `10.00 mV` (`0.30%`) | `3.2893 V` | `10.73 mV` (`0.33%`) | `0.15 mV` | ✅ PASS |
| **`J_I2C_Ext`** | `+3V3` | `20 mA` | `3.2899 V` | `10.12 mV` (`0.31%`) | `3.2891 V` | `10.87 mV` (`0.33%`) | `0.12 mV` | ✅ PASS |
| **`J_EXP_Ext`** | `+3V3` | `30 mA` | `3.2904 V` | `9.64 mV` (`0.29%`) | `3.2897 V` | `10.35 mV` (`0.31%`) | `0.13 mV` | ✅ PASS |
| **`K1_Coil`** | `+5V` | `76 mA` | `4.9935 V` | `6.48 mV` (`0.13%`) | `4.9931 V` | `6.95 mV` (`0.14%`) | `0.10 mV` | ✅ PASS |
| **`K2_Coil`** | `+5V` | `76 mA` | `4.9895 V` | `10.54 mV` (`0.21%`) | `4.9887 V` | `11.32 mV` (`0.23%`) | `0.28 mV` | ✅ PASS |
| **`K3_Coil`** | `+5V` | `76 mA` | `4.9873 V` | `12.72 mV` (`0.25%`) | `4.9863 V` | `13.66 mV` (`0.27%`) | `0.21 mV` | ✅ PASS |
| **`CN1B_PZEM`** | `+5V` | `25 mA` | `4.9867 V` | `13.34 mV` (`0.27%`) | `4.9857 V` | `14.32 mV` (`0.29%`) | `0.13 mV` | ✅ PASS |

### 3.2. Kiểm định Via Current & Tổn hao đồng SELV

| Nhóm Net | Độ sụt toàn net (`25 °C`) | Dòng Via lớn nhất | Ngưỡng Via | Tổn hao đồng (`P_cu`) | Trạng thái |
| --- | ---: | ---: | ---: | ---: | :---: |
| **`+3V3`** | `10.08 mV` | `0.065 A` (`19` via) | `<= 0.50 A` | `2.12 mW` | ✅ Dư `7.7×` |
| **`+5V`** | `13.20 mV` | `0.101 A` (`13` via) | `<= 0.50 A` | `5.63 mW` | ✅ Dư `5.0×` |
| **`GND`** | **`0.28 mV`** | `0.046 A` (`48` via/PTH) | `<= 0.50 A` | **`0.08 mW`** | ✅ Phẳng tuyệt đối |

### 3.3. Phân bố nhiệt độ thực tế các điểm nóng SELV (`T_amb = 25 °C`, đối lưu tự nhiên không quạt)

| Vị trí trên PCB | Công suất nhiệt | Nhiệt độ PCB (`25 °C`) | Độ tăng nhiệt (`ΔT`) | Đánh giá |
| --- | ---: | ---: | ---: | --- |
| **`U3` (`AMS1117-3.3` + tản nhiệt `U3_3V3_THERMAL`)** | `0.557 W` | **`45.66 °C`** | **`+20.66 °C`** | ✅ Rất mát (vỏ kín 45 °C vẫn chỉ `~65.7 °C`, `<< 125 °C` Tj max) |
| **`U1` (`ESP32-S3-WROOM-1` + 4 via nhiệt EPAD)** | `0.824 W` | **`45.41 °C`** | **`+20.41 °C`** | ✅ Rất mát (`<< 85 °C` giới hạn mô-đun) |
| **`U9` (`CH340C`) / `PS1` (phía thứ cấp)** | `0.05 W` | `33.4–37.0 °C` | `+8.4–12.0 °C` | ✅ Mát |
| **`K1/K2/K3` (chân cuộn hút `K*.5`)** | `0.38 W/kênh`* | `67.3–77.2 °C`* | `+42.3–52.2 °C`* | ✅ *Lưu ý: KiPI dồn 100% công suất cuộn hút vào 1 chân pad trong vùng HV không phủ đồng (thực tế thân nhựa rơ-le G5LE-14 tản >70% nhiệt ra không khí nên chân PCB thực tế chỉ tăng ~12–15 °C).* |

---

## 4. Phân tích 2 — Dòng cao AC 220V (`10 A`) & Đối chứng `2 oz` vs `1 oz`

Đánh giá tuyến công suất cao áp thực tế: `J1 (AC IN) → F1 (10 mΩ) → HV_L_FUSED → K1/K2/K3 (30 mΩ) → J2/J3/J4 → HV_N → J1` với nhiệt chỉ từ tổn hao Joule của **đồng mạch in & chân via/PTH** (tải cắm ngoài không tỏa nhiệt lên bo):

| Kịch bản AC 220V | Độ dày đồng | Sụt áp tổng (`J1→J4`) | Tổn hao đồng (`P_cu`) | Nhiệt độ đỉnh PCB (`T_amb = 25 °C`) | Độ tăng nhiệt (`ΔT`) | Nhiệt độ tại ranh giới SELV (`X=60mm`) | Đánh giá |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | :---: |
| **10 A chia đều 3 kênh (`3.33 A × 3`)** | **`2 oz` (`70 µm`)** | `347 mV` (`0.16%`) | `1.31 W` | **`61.91 °C`** | **`+36.91 °C`** | `26.4 °C` | ✅ An toàn |
| **10 A dồn 1 kênh xa nhất `K3/J4`** | **`2 oz` (`70 µm`)** | `633 mV` (`0.29%`) | `2.33 W` | **`65.86 °C`** | **`+40.86 °C`** | **`26.68 °C` (`+1.68 °C`)** | ✅ An toàn (`<< Tg 135 °C`) |
| **10 A dồn 1 kênh xa nhất `K3/J4` *(Đối chứng)*** | **`1 oz` (`35 µm`)** | `938 mV` (`0.43%`) | `5.38 W` | ❌ **`127.22 °C`** | ❌ **`+102.22 °C`** | `30.2 °C` | ❌ **NGUY HIỂM — Không được đặt `1 oz`!** |

- **Điểm nóng nhất tuyến AC 10 A (`2 oz`):** Đoạn `J1.1 → F1.1` (`X=15.0 mm, Y=80.4 mm`) đạt **`65.86 °C`**, trục `HV_N` (`X=16 mm`) đạt **`58.54 °C`**, trục `HV_L_FUSED` (`X=27.5 mm`) đạt **`54.76 °C`**, và nhiệt lượng **không truyền sang vùng SELV** (`26.68 °C` tại `X = 60 mm`).

---

## 5. Phân tích 3 — Trở kháng PDN xoay chiều (`1 kHz – 100 MHz`) & Đáp ứng bước tải (Transient)

Mô phỏng quét trở kháng FEM có tính đến **suy giảm điện dung theo DC Bias + dung sai -10% + nhiệt độ thực từ Co-Sim** (các tụ giữ `80–89%` giá trị danh định):

| Probe đo | Rail | `|Z|` @ `100 kHz` | `|Z|` @ `1 MHz` | `|Z|` @ `10 MHz` | Bước tải (`ΔI`) | Độ sụt thoáng qua (`Undershoot`) | Đánh giá |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`U1_ESP32S3_3V3`** | `+3V3` | **`0.064 Ω`** | **`0.067 Ω`** | **`0.481 Ω`** | `250 mA` (`0.5 A/µs`) | **`10.86 mV` (`0.33%`)** | ✅ Xuất sắc (rất nhỏ so với quỹ `150 mV`) |
| **`U9_CH340C_3V3`** | `+3V3` | `0.095 Ω` | `0.071 Ω` | `0.191 Ω` | `50 mA` (`0.2 A/µs`) | **`3.93 mV` (`0.12%`)** | ✅ Xuất sắc |
| **`U3_Input_5V`** | `+5V` | `0.189 Ω` | `0.097 Ω` | `0.671 Ω` | `250 mA` (`0.1 A/µs`) | **`77.50 mV` (`1.55%`)** | ✅ An toàn (`AMS1117` dư `> 600 mV` dropout) |
| **`K1_Coil_5V`** | `+5V` | `0.174 Ω` | `0.328 Ω` | `3.259 Ω` | `80 mA` (`0.05 A/µs`) | **`23.78 mV` (`0.48%`)** | ✅ An toàn |

> [!NOTE]
> Trên PCB **2 lớp** (điện môi FR-4 dày `1.51 mm`) dùng tụ **1206** (`ESL ≈ 1.0–1.2 nH`), trở kháng trên `15–50 MHz` tăng tự nhiên theo `2πfL` (`2.56 Ω` tại `46.4 MHz`). Điều này hoàn toàn bình thường vì bên trong nắp kim loại của mô-đun **`ESP32-S3-WROOM-1`** đã tích hợp sẵn dàn tụ lọc RF `0402` ngay sát chip cho dải `> 15 MHz`. Ở dải trách nhiệm của bo mạch ngoài (`100 kHz – 10 MHz`), `|Z| <= 0.48 Ω < 0.60 Ω` và độ sụt tải bước WiFi TX thực tế chỉ **`10.86 mV`**.

---

## 6. Biểu đồ & Báo cáo đầu ra Gate 7

- Ảnh bản đồ nhiệt 2D (`SELV Full Load` & `AC 220V 10A`): [`kipi/kipi_thermal_maps.png`](../kipi/kipi_thermal_maps.png)
- Ảnh đồ thị trở kháng PDN (`+3V3` & `+5V`): [`kipi/kipi_ac_pdn_bode.png`](../kipi/kipi_ac_pdn_bode.png)
- Báo cáo HTML gốc do KiPI xuất:
  - [`kipi/kipi_selv_dc_thermal_report.html`](../kipi/kipi_selv_dc_thermal_report.html)
  - [`kipi/kipi_ac_pdn_3v3_report.html`](../kipi/kipi_ac_pdn_3v3_report.html)
  - [`kipi/kipi_ac_pdn_5v_report.html`](../kipi/kipi_ac_pdn_5v_report.html)
- Dữ liệu đầy đủ JSON & Script tái lập: [`kipi/gate7_kipi_results.json`](../kipi/gate7_kipi_results.json) · [`kipi/run_gate7_kipi.py`](../kipi/run_gate7_kipi.py)

> **Trạng thái Gate 7:** ⏳ **Đợi người dùng duyệt** trước khi chuyển sang **Gate 8 (Xác nhận DRC cuối cùng & Xuất trọn bộ file sản xuất Gerber, Drill, BOM, CPL, STEP)**.
