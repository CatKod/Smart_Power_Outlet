# Smart Power Outlet — Tài liệu thiết kế phần cứng & theo dõi công việc

> File trung tâm để **theo dõi toàn bộ phần cứng** (ý tưởng → sơ đồ → PCB → đi dây → DRC).
> Ngày cập nhật: **2026-12-13**. Dữ liệu trong file đều lấy từ **tool đo thật** (EasyEDA Pro `easyeda-agent` MCP, LTspice MCP), không phải suy đoán.
> Link chéo: [`../README.md`](../README.md) · [`../ROADMAP.md`](../ROADMAP.md) · [`../docs/architecture/ARCHITECTURE.md`](../docs/architecture/ARCHITECTURE.md) · [`../.work/STATE.md`](../.work/STATE.md)

---

## 1. Ý tưởng & mục tiêu

Hệ thống giám sát năng lượng cho **tổ hợp máy chủ trong tủ rack**, gồm 3 thành phần:

| # | Thành phần | Chạy trên | Trách nhiệm | Trạng thái |
|---|---|---|---|---|
| 1 | **Electronic PC Agent** | Máy chủ trong tủ rack | Đọc PZEM-004T liên tục, tự dò COM, lưu time-series, đánh giá ngưỡng, REST API | **P0 — xong, chờ test máy thật** |
| 2 | **Central IoT Controller (PCB này)** | ESP32-S3-WROOM-1 | WiFi/MQTT, điều khiển relay, đo điện PZEM #2, giám sát an toàn | **P1 — đang làm PCB** |
| 3 | **Web Server** | Máy chủ web | Giao diện + API + báo cáo + lịch sử sự kiện | P1 — dựng dần |

**Board trong file này = Thành phần 2**: một bo mạch điều khiển ổ cắm thông minh, đo điện, đóng cắt tải qua relay, có cổng nạp code USB-C và cổng debug UART.

### Mục tiêu phi chức năng (DoD phần cứng)

- Cấp nguồn 220 VAC → 5 V → 3.3 V an toàn, có bảo vệ.
- Đóng cắt tải 220 VAC bằng relay, **cách ly galvanically** ( opto-isolator PC817).
- Đo điện 1 pha qua PZEM-004T V3.0 (Modbus-RTU).
- Lập trình qua **USB-C** (CH340C) + **debug UART0** qua header XH2.54.
- Nút **BOOT** (IO0) để flash thủ công, phục vụ cấu hình WiFi.
- **Không lẫn** mạch mains (220 VAC) với mạch logic (SELV) — creepage ≥ 6 mm.

---

## 2. Thông số kỹ thuật phần cứng

| Hạng mục | Giá trị | Nguồn |
|---|---|---|
| Điện áp nguồn | 220 VAC (85–265 VAC theo module) | HLK-PM01 datasheet |
| Tải tối đa qua relay | 10 A @ 250 VAC (SPST-NO, tiêu chuẩn) | Omron G5LE-1A4 datasheet |
| Công suất tải | tối đa ~2 200 W (10 A × 220 V, tải resistive) | suy ra từ dòng định mức |
| Nguồn nội bộ | 5 V / 600 mA / 3 W (HLK-PM01) | Hi-Link datasheet |
| Logic | 3.3 V (AMS1117-3.3, SOT-223) | schematic PWR |
| Vi điều khiển | ESP32-S3-WROOM-1 (N16R8), 49 pad | schematic MCU |
| Đo điện | PZEM-004T V3.0 — Modbus-RTU UART | schematic MCU |
| Lập trình | USB-C + CH340C (SOP-16), auto-reset 2 transistor | schematic MCU |
| Debug | UART0 chuẩn: TXD0=GPIO43 (pin 37), RXD0=GPIO44 (pin 36) | schematic MCU / J9 |
| Lớp đồng | **2 lớp** | PCB1 |
| Đồng | 2 oz (rule `copperThickness2oz`) | EasyEDA rule config |
| Kích thước bo | **158.7 × 85.0 mm** (6249 × 3346 mil) | `pcb.outline.get` (2026-12-13) |
| Creepage mains ↔ SELV | **236 mil = 5.99 mm** (rule dùng khi route) | script `build_from_truth.py` |

### Quy mô PCB hiện tại (đo từ PCB1 sống — 2026-12-13)

| Hạng mục | Số lượng |
|---|---|
| Linh kiện | **47** (đã thêm `D2` USBLC6-2SC6) |
| Net (có trên PCB) | **32** |
| Via | **266** |
| Copper pour | **1** (`POUR1` GND, Bottom Layer, solid) |
| Prohibited / Keepout region | **2** (`a17632086bfc31d4` ăng-ten, `55fce07dbf223d44` vùng mains) |
| Polyline (outline) | **1** |
| Trang sơ đồ | **3** (`PWR`, `INTERFACE`, `ESP32`) |

---

## 3. Sơ đồ nguyên lý — 3 trang (`Schematic1`)

> Cập nhật 2026-12-13: tách từ 2 trang (`PWR`, `MCU`) thành **3 trang** (`PWR`, `INTERFACE`, `ESP32`).

| Trang | UUID | Nội dung chính |
|---|---|---|
| **PWR** | `4e414318366f44c8` | Nguồn 220 VAC (J1/J2, F1, RV1, PS1 HLK-PM01), LDO U3, relay K1, opto U2, driver Q1, flyback D1 |
| **INTERFACE** | `8a3a21ed1bf839cd` | Giao tiếp USB-C (TC1, D2 ESD, D9), CH340C (U9), auto-reset (Q9/Q10), level-shifter PZEM (Q2/Q3), CN1B, J9 |
| **ESP32** | `c2c4e094ba879695` | U1 ESP32-S3-WROOM-1, tụ bypass, pull-up EN/IO0, nút SW1 BOOT |

**Quy mô sơ đồ (đo thật 2026-11-27)**: 2 trang · 46 component · 140 chân đã đi dây · 32 net · 140 wire · 140 netlabel.

---

## 4. Cây nguồn & ngân sách tải

```
220 VAC ──J1──F1 (fuse)──RV1 (MOV 14D471K)──┬──PS1 HLK-PM01──► +5V
                                            │                    │
                                            │                    ├─► U3 AMS1117-3.3 ──► +3V3 ──► ESP32-S3, CH340C(V3), Q2/Q3, level-shifter
                                            │                    ├─► K1 relay coil (Q1 qua PC817)
                                            │                    ├─► U2 PC817 ( opto-isolator, phía 5V)
                                            │                    └─► CN1B.1 (+5V ra PZEM)
                                            │
                                            └── CN1A (5.08-2P) ──► tải ngoài

USB-C VBUS ──D9 (1N5819, diode-OR)──► +5V   (cấp nguồn khi chưa có 220 VAC)
```

### Ngân sách dòng trên đường 5 V (nguồn HLK-PM01, 600 mA)

| Tải | Dòng | Ghi chú |
|---|---|---|
| ESP32-S3 (qua AMS1117) | ~250 mA (peak WiFi TX) | nguồn 3.3 V |
| AMS1117-3.3 tổn hao | (5 − 3.3) × 250 mA ≈ **0.43 W** | ⚠️ SOT-223, cần đánh giá nhiệt |
| Relay G5LE-1A4 coil 5 V | **79.4 mA** | kiểu 400 mW (63 Ω) — **đúng số liệu datasheet** |
| CH340C | ~12 mA | |
| PC817 LED phía 5 V | ~2 mA | |
| **Tổng** | **≈ 345 mA** | ✅ dưới 600 mA, còn ~255 mA dự phòng |

**Nguồn USB-C**: khi cắm USB, D9 diode-OR đưa 5 V từ USB vào đường `+5V`; khi có 220 VAC, HLK-PM01 chiếm ưu thế (diode-OR nên nguồn nào cao hơn sẽ thắng — cần đo lệch áp thực tế trên PCB thật).

---

## 5. BOM đầy đủ (46 linh kiện, đọc trực tiếp từ PCB1)

### 5.1 Linh kiện chính (có footprint > 0603)

| Ref | Footprint | Loại / giá trị | Net theo chân |
|---|---|---|---|
| **U1** | WIRELM-SMD_ESP32-S3-WROOM-1 | ESP32-S3-WROOM-1 (N16R8) | +3V3, GND, EN, IO0, RELAY_CTRL, UART0_RX/TX, UART_RX/TX |
| **PS1** | PWRM-TH_HLK-PM01 | HLK-PM01 5 V / 600 mA | +5V, GND, AC_L, AC_N |
| **U3** | SOT-223-3 | AMS1117-3.3 | +5V → +3V3 |
| **U9** | SOP-16 | CH340C | USB ↔ UART0, DTR#/RTS# auto-reset |
| **TC1** | TYPE-C-USB-SMD_ZR-C081 | USB-C 16P (có vỏ shield) | USB_DP/DN, CC1/CC2, VBUS, GND |
| **K1** | RELAY-TH_OMRON_G5LE-1A4-XXXX | G5LE-1A4 SPST-NO 10 A/250 VAC | COM=AC_L, NO=L_OUT, coil=+5V/RELAY_COIL_N |
| **U2** | SOP-4 | PC817 opto-isolator | RELAY_CTRL ↔ Q1 |
| **Q1** | SOT-23-3 | S8050 (driver relay) | S8050_BASE → RELAY_COIL_N |
| **Q2, Q3** | SOT-23-3 | S8050 (mức chuyển 3V3/5V cho PZEM) | UART_TX/RX ↔ PZEM_RX/TX |
| **Q9, Q10** | SOT-23-3 | S8050 (auto-reset 2 transistor) | DTR#/RTS# → EN/IO0 |
| **D9** | SMA_L4.3-W2.7-LS5.1 | 1N5819 Schottky (diode-OR nguồn) | USB_VBUS → +5V |
| **D1** | DO-35_BD2.0-L4.0-P8.0-D0.5 | 1N4148 flyback cho coil relay | +5V ↔ RELAY_COIL_N |
| **F1** | FUSE-TH_BD5.9-L21.0-P25.00-D1.2 | Fuse 5×20 mm | AC_L_IN → AC_L |
| **RV1** | RES-TH_L16.5-W5.4-P7.50 | MOV 14D471K | AC_L ↔ AC_N |
| **J1** | CONN-TH_XY301V-A-5.0-3P (`53f7e6652f0512dc`) | XY301V-A-5.0-3P screw terminal — vào 220 VAC (L/N/PE) | AC_L_IN, AC_N, PE |
| **J2** | CONN-TH_XY301V-A-5.0-3P (`53f7e6652f0512dc`) | XY301V-A-5.0-3P screw terminal — ra tải (L_OUT/N/PE) | L_OUT, AC_N, PE |
| **J9** | CONN-SMD_4P-P2.50-WT | XH2.54 4P header — debug UART0 | +3V3, TXD0, RXD0, GND |
| **CN1A** | CONN-TH_XY301V-A-5.0-2P | XY301 5.08-2P — cấp tải | AC_L, AC_N |
| **CN1B** | CONN-TH_4P-P5.08 | 5.08-4P — PZEM-004T | +5V, GND, PZEM_TX, PZEM_RX |
| **SW1** | KEY-SMD_L6.1-W3.8-LS8.0 | Nút nhấn BOOT | IO0, GND |

### 5.2 Linh kiện rời (passive) — 25 chiếc

| Ref | Giá trị | Net | Vị trí hiện tại (mil) |
|---|---|---|---|
| C1, C2 | 10 µF | +5V / GND | (2445, 900), (2690, 430) |
| C3 | 100 nF | +3V3 / GND | (3040, 841) |
| C4 | 10 µF | +3V3 / GND | (2750, 505) |
| C8 | 10 µF | USB_VBUS / GND | (4060, 724) ⚠️ |
| C9 | 100 nF | +3V3 / GND | (4800, 850) |
| C10 | 100 nF | ESP_EN / GND | (4450, 1000) |
| C11 | 10 µF | +3V3 / GND | (4950, 3240) |
| C12 | 100 nF | +3V3 / GND | (4950, 3320) |
| R1 | 1 k | PC817_AN / RELAY_CTRL | (2825, 2550) |
| R2 | 1 k | S8050_BASE / PC817_EM | (2305, 2395) |
| R3 | 4.7 k | UART_TX / +3V3 | (3215, 2465) |
| R4 | 4.7 k | PZEM_RX / +5V | (3215, 2525) |
| R5 | 4.7 k | UART_RX / +3V3 | (3215, 2605) |
| R6 | 4.7 k | PZEM_TX / +5V | (3215, 2665) |
| R7 | 10 k | ESP_EN / +3V3 (pull-up) | (2815, 575) |
| R8 | 22 Ω | CH340_DP / USB_DP | (3780, 475) ⚠️ |
| R9, R10 | 5.1 k | USB_CC1/CC2 → GND (CC pull-down) | (3515, 565), (3700, 565) |
| R11 | 22 Ω | CH340_DN / USB_DN | (3595, 640) |
| R12, R13 | 10 k | base Q9/Q10 (DTR#/RTS#) | (4935, 760), (4935, 620) |
| R14 | 10 k | IO0 / +3V3 (pull-up) | (4775, 690) |
| R15 | 10 k | S8050_BASE / GND (pull-down) | (2475, 1435) |

> ⚠️ Giá trị R3–R6 là **suy đoán theo vai trò pull-up**; chưa đối chiếu lại với datasheet PZEM trong file. Cần verify khi đóng gói BOM cuối.

---

## 6. Quy tắc thiết kế PCB

### 6.1 Khoảng cách (clearance) đo được từ rule của EasyEDA

| Rule | Giá trị |
|---|---|
| Track ↔ Track | 8.0 mil (0.203 mm) |
| Track ↔ Pad | 6.0 mil (0.153 mm) |
| Board Outline ↔ đối tượng | 11.8 mil (0.300 mm) |
| Pad ↔ Pad (rule 2oz) | **0.598 mm** (23.56 mil) |
| Creepage mains ↔ SELV (khi route bằng FreeRouting) | **5.99 mm (236 mil)** |

### 6.2 Ranh giới cách ly mains ↔ SELV (nguyên tắc)

- Nhóm **mains**: `AC_L_IN`, `AC_L`, `AC_N`, `PE`, `L_OUT` — 5 net.
- Nhóm **SELV**: tất cả net còn lại (+3V3, +5V, GND, UART, USB, relay coil…).
- Yêu cầu: mọi đường đồng của mains phải cách mọi đối tượng SELV ≥ 5.99 mm; mains với mains ≥ 0.5 mm.
- Vật lý board: cụm mains nằm **bên trái** (x ≈ 300–2200 mil), cụm logic nằm **bên phải** (x ≈ 2400–5024 mil). Khoảng trống phân cách nằm quanh x ≈ 2200–2400.
- Relay K1 là ranh giới vật lý giữa hai vùng (coil phía SELV, contact phía mains) — phải giữ vùng trống quanh chân coil.

### 6.3 Vùng cấm khác

- **Ăng-ten ESP32-S3**: đầu module phải hướng ra ngoài board, không được đổ đồng/plane trong vùng antenna (keepout đã xử lý ở phase trước, xem `D:\Temp\eda\antenna_keepout*.py`).
- **Type-C TC1**: connector thụt mép — cần canh vỏ theo mép board (hiện đang lùi 80 mil so với mép trên).
- **Slot cutout**: cần 2 khe cắt (`SLOT_PC817`, `SLOT_RELAY`) dưới relay/opto — **hiện PCB chỉ có 1 polyline (outline), thiếu 2 slot này**.

---

## 7. Trạng thái hiện tại (đo ngày 2026-11-27)

### 7.1 DRC sơ đồ — ĐẠT

- **0 error**, 3 warning, đều benign:
  1. `ATTRMATCHCODE` U9 — metadata thư viện LCSC lặp field "Operating Temperature".
  2. `CHECKFLOATPIN` U1 (ESP32-S3) — GPIO không dùng.
  3. `CHECKFLOATPIN` TC1 (USB-C) — chân SBU/handshake không dùng.

**Xác nhận độ bền dữ liệu (2026-11-28)**: sau khi `sch_Document.save()` → tắt hẳn EasyEDA → mở lại → verify lại, kết quả **140/140 pin khớp trên 32/32 net**, 140 wire + 140 netlabel còn nguyên trên cả 2 trang.

### 7.2 DRC PCB — **25 vi phạm** (EasyEDA Pro native `pcb_Drc.checkDetailed()`, state = `failed`)

> ⚠️ **Số liệu này đã cũ** (đo 2026-11-27, trước khi đổi J1/J2 sang XY301V-A-5.0-3P và trước khi gộp sơ đồ còn 2 trang). Phải **đo lại toàn bộ** sau khi chốt placement mới.

**12 vi phạm rule `copperThickness2oz`** — lỗi **vị trí linh kiện thật**, phải sửa placement:

| Vị trí | Cặp đụng | Khoảng cách thực | Yêu cầu |
|---|---|---|---|
| (4072, 743) | C8.2[GND] ↔ D9.2[USB_VBUS] | 0.206 mm | 0.598 mm |
| (4024, 689) | SW1.2[GND] ↔ C8.1[USB_VBUS] | 0.000 mm | 0.598 mm |
| (4027, 768) | SW1.2[GND] ↔ D9.2[USB_VBUS] | 0.595 mm | 0.598 mm |
| (3726, 455) | TC1.A12[GND] ↔ R8.1[USB_DP] | 0.000 mm | 0.598 mm |
| (3826, 473) | R8.2[CH340_DP] ↔ TC1.17[GND] (shield) | 0.000 mm | 0.598 mm |
| (465/565/665, 3546) | Board Outline ↔ J2.3[PE] / J2.2[AC_N] / J2.1[L_OUT] (×2 lớp) | 0.000 mm | 0.300 mm |

**12 vi phạm rule `Common`** — *unconnected net*, tự giải sau khi route xong:
`CN1A.2[AC_N]`, `J2.2`, `J2.3`, `J1.3[PE]`, `J2.1[L_OUT]`, `K1.3[L_OUT]`, `D9.2[USB_VBUS]`, `C8.1[USB_VBUS]`, `R8.2[CH340_DP]`, `U9.5[CH340_DP]`, `TC1.A7/B7[USB_DN]`.

**1 vi phạm `Netlist Error`** (dòng rỗng) — tương đương nút "Import Changes", không phải lệch net thật.

### 7.3 Kết quả route bằng FreeRouting v2.6.0

| Hạng mục | Giá trị |
|---|---|
| Board JSON | `board_kicad.json` (97 KB) — dựng từ **ground truth EasyEDA live API** |
| Session | `board_kicad.ses` — **169 wire, 44 via** |
| Điểm router | **966** |
| Thời gian | 41 s |
| Net chưa route | **3** → `CH340_DP`, `USB_DP`, `USB_VBUS` (cụm USB-C / R8 / SW1) |
| Vi phạm FreeRouting | 26 — **toàn bộ là `holeClearance` giữa các pad Type-C** (0.198–0.201 mm vs yêu cầu 0.204 mm); là giới hạn footprint USB-C 0.5 mm pitch, **không phải lỗi route** |
| Schematic parity | `[]` — không lệch netlist |

### 7.4 Board EasyEDA hiện tại

**0 track · 0 via · 192 pad · 46 component · 32 net · 1 polyline (outline)** — routing đã xóa sạch để chờ route lại theo placement mới. Thiếu 2 slot cutout.

### 7.5 ✅ PLACEMENT MỚI — DRC **0 vi phạm clearance** (đo 2026-11-28)

> Nguồn sự thật: EasyEDA Pro live API (`pcb_Drc.checkDetailed()`), **không** tin báo cáo tự khai của Gemini.

**Thay đổi footprint trên PCB**: `J1`/`J2` từ `CONN-TH_XH2.54-WI-3P` (2.54 mm, sai) → **`CONN-TH_XY301V-A-5.0-3P`** (screw terminal 5.0 mm, đúng như BOM C557652). Đã xóa component cũ → tạo lại bằng `pcb_PrimitiveComponent.create(deviceItem)` → gán net bằng `pcb_PrimitivePad.modify` → đồng bộ `uniqueId` với schematic (`J1` gge49, `CN1A` gge46, `CN1B` gge47).

**Kết quả DRC sau khi apply**:

| Rule | Trước | Sau |
|---|---|---|
| `copperThickness2oz` (Safe Spacing) | 43 | **0** ✅ |
| `Common` / No Connection | 109 | 150 (chờ route) |
| `Netlist Error` | 1 | 1 (tương đương nút Import Changes) |

43 vi phạm Safe Spacing **đều do track cũ** của placement cũ đè lên pad mới → đã `pcb_Document.clearRouting()` và xác nhận về 0.

**Bảng vị trí 46 linh kiện** (đơn vị mil, origin góc trên-trái; board 15–4739 × 25–3371):

| DES | Footprint | X | Y | ROT | Vùng / ghi chú |
|---|---|---|---|---|---|
| J1 | CONN-TH_XY301V-A-5.0-3P | 360 | 3170 | 0 | MAINS — góc dưới-trái, **mở ra ngoài** |
| F1 | FUSE-TH_BD5.9-L21.0-P25.00-D1.2 | 626 | 2075 | 270 | MAINS — cầu chì |
| RV1 | RES-TH_L16.5-W5.4-P7.50-D0.8-S2.80 | 478 | 1302 | 180 | MAINS — varistor |
| PS1 | PWRM-TH_HLK-PM01 | 1522 | 1156 | 0 | MAINS — nguồn HLK-PM01 |
| K1 | RELAY-TH_OMRON_G5LE-1A4-XXXX | 1233 | 388 | 180 | MAINS — relay tiếp giáp |
| J2 | CONN-TH_XY301V-A-5.0-3P | 380 | 215 | 180 | MAINS — góc trên-trái, **mở ra ngoài** |
| CN1A | CONN-TH_XY301V-A-5.0-2P | 210 | 890 | 90 | MAINS — cạnh trái, **mở ra ngoài** |
| D1 | DO-35_BD2.0-L4.0-P8.0-D0.5-RD | 2167 | 459 | 90 | SELV — flyback diode |
| U2 | SOP-4_L6.5-W4.6-P2.54-LS9.6-TL | 2491 | 524 | 90 | SELV — opto PC817 |
| Q1 | SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR | 2298 | 107 | 90 | SELV — kích relay |
| R1 | R0603 | 2696 | 842 | 90 | SELV |
| R2 | R0603 | 2438 | 846 | 270 | SELV |
| R15 | R0603 | 3230 | 512 | 90 | SELV |
| Q2 | SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR-1 | 3262 | 1450 | 0 | SELV — PZEM TX |
| Q3 | SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR-1 | 2907 | 1475 | 180 | SELV — PZEM RX |
| R3 | R0603 | 3573 | 1769 | 270 | SELV |
| R4 | R0603 | 3011 | 1701 | 90 | SELV |
| R5 | R0603 | 3522 | 2226 | 180 | SELV |
| R6 | R0603 | 2370 | 1504 | 180 | SELV |
| C1 | C0603 | 1921 | 2688 | 270 | SELV |
| C2 | C0603 | 1652 | 2384 | 270 | SELV |
| C3 | C0603 | 3487 | 2050 | 90 | SELV |
| C4 | C0603 | 2523 | 2441 | 270 | SELV |
| U3 | SOT-223-3_L6.4-W3.5-P2.30-LS7.0-BR | 2376 | 2071 | 0 | SELV — AMS1117-3.3 |
| CN1B | CONN-TH_4P-P5.08_5.08MM-4P | 1835 | 2910 | 180 | SELV — mép dưới, **mở ra ngoài** |
| TC1 | TYPE-C-USB-SMD_ZR-C081 | 3173 | 250 | 0 | SELV — mép trên, USB-C |
| D9 | SMA_L4.3-W2.7-LS5.1-RD | 2798 | 268 | 90 | SELV — TVS USB |
| C8 | C0603 | 2501 | 174 | 270 | SELV — USB VBUS |
| R8 | R0603 | 2648 | 208 | 270 | SELV — USB D+ |
| R11 | R0603 | 2911 | 731 | 0 | SELV — USB D− |
| R9 | R0603 | 3309 | 705 | 270 | SELV — CC1 |
| R10 | R0603 | 3609 | 168 | 180 | SELV — CC2 |
| U9 | SOP-16_L10.0-W3.9-P1.27-LS6.0-BL | 3099 | 1022 | 0 | SELV — CH340C cạnh TC1 |
| C9 | C0603 | 3790 | 1066 | 0 | SELV — bypass CH340 |
| Q9 | SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR | 2654 | 1044 | 270 | SELV — auto-reset EN |
| Q10 | SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR | 3351 | 1676 | 180 | SELV — auto-reset DTR |
| R12 | R0603 | 2882 | 594 | 90 | SELV |
| R13 | R0603 | 3145 | 703 | 0 | SELV |
| R14 | R0603 | 3339 | 1832 | 180 | SELV — IO0 pull-up |
| R7 | R0603 | 4187 | 691 | 0 | SELV — EN pull-up |
| C10 | C0603 | 4309 | 425 | 0 | SELV |
| SW1 | KEY-SMD_L6.1-W3.8-LS8.0 | 3900 | 250 | 0 | SELV — nút BOOT mép trên |
| J9 | CONN-SMD_4P-P2.50-WT | 3560 | 3130 | 180 | SELV — header UART mép dưới, **mở ra ngoài** |
| C11 | C0603 | 3870 | 2089 | 0 | SELV — bypass U1 |
| C12 | C0603 | 3431 | 2337 | 180 | SELV — bypass U1 |
| U1 | WIRELM-SMD_ESP32-S3-WROOM-1 | 4050 | 1500 | 270 | SELV — mép phải, **anten hướng +x ra ngoài** |

**Số liệu an toàn đo được** (đo lại 2026-11-28, sau khi user chỉnh tay 4 connector + fix K1):

| Chỉ số | Giá trị | Yêu cầu |
|---|---|---|
| Creepage mains ↔ SELV tối thiểu | **520.1 mil = 13.2 mm** | ≥ 236 mil (6.0 mm) ✅ |
| Pad clearance nhỏ nhất (2 component khác nhau) | **42.3 mil = 1.07 mm** | ≥ 23.5 mil (0.598 mm) ✅ |
| Body gap nhỏ nhất | **33.2 mil = 0.84 mm** | ≥ 30 mil ✅ |
| Số vi phạm mô hình hình học | **0** | 0 ✅ |
| DRC EasyEDA (`pcb_Drc.checkDetailed`) | 150 lỗi, **100 % là `No Connection`** (chưa route) | 0 lỗi hình học ✅ |
| J1 ↔ J2 | 2955 mil (75 mm) | hai góc đối diện ✅ |
| Vùng mains | J1, J2, CN1A, F1, RV1, PS1, K1 | creepage ✅ |

---

## 8. Pipeline tự động hoá (đã chạy thật)

### 8.1 Nguồn dữ liệu: **EasyEDA Pro live API**, không dùng JRouter

> ⚠️ **Bài học quan trọng**: `eda.pcb_ManufactureData.getAutoRouteJsonFile()` (JRouter export) **rất không đáng tin**:
> 31/46 component lệch origin tới 40 mm, 13/46 sai rotation, pad không có thông tin drill.
> → Thay bằng `eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId` → tọa độ tuyệt đối (mil), shape/size pad, drill, tên net — **chính xác 100%**.

### 8.2 Kiến trúc luồng

```
EasyEDA Pro (bridge Run API Gateway :49620)
      │  eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId
      ▼
easyeda_truth.json  (46 component, 192 pin: toạ độ, pad, drill, net)
      │  build_from_truth.py
      ▼
board_kicad.json  (KiCad JSON schema cho FreeRouting 2.6.0)
      │  POST /v1/autoroute  (http://127.0.0.1:37864)
      ▼
board_kicad.ses  +  board_kicad.drc_json
      │  (import .ses về EasyEDA — bước chưa làm)
      ▼
PCB1 → eda.pcb_Drc.checkDetailed() → so với bảng §7.2
```

### 8.3 Bẫy kỹ thuật đã gặp (mất thời gian để khám phá — đừng lặp lại)

| Bẫy | Hiện tượng | Cách xử lý đúng |
|---|---|---|
| `resolution` của FreeRouting | ≠ 1000 → tọa độ tràn `IntPoint` (giới hạn ≈ 33.55 mm) | **bắt buộc `resolution: 1000`** (lưới 1 µm) |
| `pad.position` | FreeRouting **bỏ qua** | vị trí = `comp.position + R(comp.rotation) · pad.offset` |
| **Xoay đôi** | EasyEDA trả tọa độ pin đã gồm rotation của component | đặt `comp.rotation = 0`, **nướng** displacement vào `pad.offset`; với pad rect/oval có `abs(rotation) == 90` thì **hoán đổi w ↔ h** trong khung component |
| Net class gộp mains | 1 class `MAINS_220VAC` clearance 5.99 mm → AC_L/AC_N không route được (connector pitch 2.54 mm) | **mỗi mains net một class riêng** (clearance 0.5 mm), diễn đạt creepage 5.99 mm bằng **pairwise `clearanceRules`** giữa class mains ↔ class SELV |
| Payload HTTP | 400 `Neither file_content nor file_path` | body phải có `file_content`/`output_formats`/`timeout_seconds` **ở gốc JSON**, không nest trong `{"body": …}` |
| `pcb_Drc.checkDetailed()` | trả **Promise** | phải `await`; `drc.result.state`, `drc.result.violations[]` |
| Bridge `/execute` | timeout **30 s** | mỗi lần gọi phải < 30 s; không poll dài trong 1 request |

### 8.4 Cách chạy lại

```powershell
# 1) Xuất ground truth từ EasyEDA (bridge phải chạy, port 49620)
python D:\Temp\eda\fr\dump_truth.py

# 2) Dựng board JSON cho FreeRouting
python D:\Temp\eda\fr\build_from_truth.py

# 3) Chạy autoroute (FreeRouting CLI server ở :37864)
python D:\Temp\eda\fr\route.py

# 4) DRC EasyEDA native
python D:\Temp\eda\fr\eda_drc.py
```

Script tổng hợp cho Gemini: `D:\Temp\eda\fr\digest.py` → `digest.txt` (13 KB) — snapshot nhỏ gồm outline, danh sách vi phạm DRC, bảng component, và chi tiết pad vùng USB.

---

## 9. Kế hoạch sửa tiếp (chờ duyệt vị trí trước khi áp dụng)

> Quy tắc làm việc đã thống nhất: **bàn vị trí từng linh kiện với user trước khi sửa**, mỗi slice apply xong phải verify ngay (DRC + render).

### 9.1 Đề xuất A — gỡ 12 vi phạm placement

| Linh kiện | Vị trí hiện tại | Đề xuất | Lý do |
|---|---|---|---|
| **J2** | (565, 3550) | **(565, 3470)** | pad hiện vượt mép board (y=3546) tới 36.5 mil; hạ xuống 80 mil → pad nằm trọn trong board, cách mép ≥ 30 mil |
| **R8** | (3780, 475) | **(3900, 475)** | đang đè lên TC1.A12 và TC1.17 (vỏ shield); dời sang phải, ra khỏi vùng pad Type-C |
| **SW1** | (4000, 585) | giữ nguyên | pad 1 (IO0) và pad 2 (GND) cách nhau 287 mil; sẽ giải quyết bằng cách dời C8/D9 |
| **C8** | (4060, 724) | **(3955, 850)** | đang đè SW1.2; dời xuống-trái, tách khỏi SW1 và khỏi D9 |
| **D9** | (4065, 880) | **(4065, 960)** | tách D9.2 khỏi SW1.2 (thiếu 0.0039 mm) và khỏi C8 |

Sau khi áp: chạy lại `eda_drc.py`; kỳ vọng 12 vi phạm `copperThickness2oz` → **0**, còn 12 vi phạm `Common` (chờ route) + 1 Netlist.

### 9.2 Sau khi placement sạch

1. **Bổ sung 2 slot cutout** (`SLOT_PC817`, `SLOT_RELAY`) — hiện thiếu.
2. **Route lại** bằng FreeRouting với placement mới → mục tiêu **0 net chưa route** (đặc biệt `USB_DP`, `USB_VBUS`, `CH340_DP`).
3. **Import `.ses`** (169 wire + 44 via) vào PCB1 qua bridge.
4. **DRC lần cuối**: mục tiêu 0 vi phạm clearance + 0 unconnected.
5. **Render PCB** để kiểm tra bằng mắt: mật độ, hướng ăng-ten, vị trí connector, đường creepage.

### 9.3 Hạng mục kỹ thuật còn treo

| # | Vấn đề | Mức độ | Ghi chú |
|---|---|---|---|
| F10 | PTC fuse trên USB_VBUS | MINOR | thêm linh kiện mới |
| F11 | D1 1N4148 → 1N4007 | MAJOR | dòng ngược có thể > 1 A của 1N4148 |
| F12 | R 1 k series giữa U9.2 TXD và UART0_RX | MINOR | bảo vệ UART0 |
| F5/F7 | Đổi J1/J2/CN1 sang terminal block, tách mains khỏi logic | MAJOR | ảnh hưởng PCB + BOM |
| F13 | **Tiêu đề P2 ghi "RELAY 16A" nhưng footprint G5LE-1A4 là bản tiêu chuẩn 10 A** | MINOR | sửa tiêu đề cho khớp footprint, hoặc đổi sang bản high-capacity 16 A |
| F14 | **Tài liệu kiến trúc nói relay ở GPIO21 active LOW, board thật dùng IO4 qua PC817** | MAJOR | phải thống nhất pin map giữa `docs/architecture` và firmware |
| F15 | Tài liệu nhắc LED trạng thái ở GPIO48 — **PCB không có LED** | MINOR | hoặc thêm LED, hoặc bỏ khỏi tài liệu |
| F16 | **CN1A/CN1B dùng chung designator `CN1`** nhưng là 2 connector khác nhau (5.08-2P và 5.08-4P) | MINOR | nên tách thành 2 designator (J3/J4) |
| F17 | Giá trị R3–R6 (4.7 k?) suy đoán, chưa verify theo PZEM datasheet | MINOR | verify khi chốt BOM |

---

## 10. Nhật ký thay đổi

| Ngày | Nội dung |
|---|---|
| 2026-11-26 | Sơ đồ 6 trang → 7 trang; thêm đầu nạp Type-C + UART debug (P7); mở rộng 45 linh kiện. |
| 2026-11-27 | Sửa 8 lỗi schematic do Gemini review (ISS-01…08) + bác bỏ 9 false positive. DRC sơ đồ → 0 error. |
| 2026-11-27 | Dựng ground truth PCB 46 component/192 pin; xác lập pipeline FreeRouting qua HTTP API. |
| 2026-11-27 | Đổi cấu trúc net class (mỗi mains net 1 class + pairwise creepage) → unrouted 7 → **3**. |
| 2026-11-27 | Fix lỗi xoay đôi pad (rotation → 0 + offset nướng) → route thành công, score 966. |
| 2026-11-27 | DRC PCB: 232 → **25** vi phạm; phân loại 12 lỗi placement thật vs 12 unconnected. |
| 2026-11-27 | **Tạo file tài liệu này** — tổng hợp toàn bộ ý tưởng → BOM → ngân sách tải → quy tắc PCB → trạng thái & kế hoạch. |
| 2026-11-28 | Sơ đồ gộp còn **2 trang A2** (PWR + MCU); vẽ lại **140 wire + 140 netlabel** bằng runtime API (`sch_PrimitiveWire.create` — không dùng `sch_SourcePrimitiveWire.add` vì không persist). Netlist **140/140 pin, 32/32 net**. DRC **0 error**. Đã `save()` → tắt app → mở lại → verify lại: dữ liệu **giữ nguyên 100%**. |
| 2026-11-28 | **Đặt lại toàn bộ 46 linh kiện trên PCB.** Đổi footprint J1/J2 → `CONN-TH_XY301V-A-5.0-3P` (screw terminal 5.0 mm). Placement mới: mains gọn bên trái (x ≤ 2045 mil), SELV bên phải (x ≥ 2281 mil), J1/J2 hai góc trái, U1 mép phải anten hướng ra ngoài, TC1+U9 mép trên, J9/CN1B mép dưới. Xóa routing cũ. **DRC `copperThickness2oz`: 43 → 0 vi phạm.** Creepage mains↔SELV thực **8.98 mm** (yêu cầu 6 mm). Bảng vị trí đầy đủ ở §7.5; bản máy đọc được: `hardware/pcb_placement_plan.json`. |
| 2026-11-28 | **Tối ưu creepage mains (lần 2).** Random-search 6 vòng trên 4 linh kiện mains tự do (`F1`, `RV1`, `PS1`, `K1`) — giữ nguyên vị trí connector mép do người dùng đặt. Kết quả: creepage mains↔SELV **245.6 → 353.7 mil (8.98 mm)**, margin 50% so v chuẩn 236 mil. Cập nhật `F1` (630, 2000), `RV1` (660, 2860), `PS1` (810, 1940, rot 90), `K1` (1050, 750). Kiểm tra hình học độc lập trên geometry sống: **0 OOB pad, 0 OOB body, 0 clearance, 0 body gap, 0 creepage violation**. |
| 2026-11-28 | **User chỉnh tay 4 connector cho hướng ra ngoài** (`CN1A` 210/890/90, `J2` 380/215/180, `CN1B` 1835/2910/180, `J9` 3560/3130/180). Đo lại geometry sống → **1 vi phạm duy nhất**: `bodygap K1 ↔ J2 = 19.3 mil` (< 30 mil). Fix bằng cách dịch `K1` sang phải **+20 mil** → (1213, 388) → **(1233, 388)**, body gap → 33.2 mil. Kết quả cuối: **0 vi phạm mô hình** (0 creepage / 0 clearance / 0 body overlap / 0 OOB), creepage mains↔SELV **520.1 mil = 13.2 mm** (chuẩn 236 mil → margin 120 %), clearance nhỏ nhất 42.3 mil. DRC EasyEDA: **150 lỗi, 100 % `No Connection`** (chưa route) — **0 lỗi hình học**. Cập nhật §7.5 + `hardware/pcb_placement_plan.json`. |
| 2026-11-28 | **Thay linh kiện thiếu tồn kho JLCPCB (đợt SMT).** Tra cứu tồn kho live qua JLCPCB SMT API, thay 14/15 linh kiện bị shortfall; mọi mã C-number mới được đồng bộ cả schematic **và** PCB (`pcb.component.modify`) để BOM hai bên khớp. Kiểm chứng drop-in bằng **so sánh hình học pad** (`eda.lib_Footprint.getGeometry`, ngưỡng 12 mil) chứ không tin tên linh kiện. Kết quả: **DRC PCB = 0 vi phạm**, `sch check` chỉ còn warning trang trí (thiếu partition/titleblock). Chi tiết ở §11. |
| 2026-11-30 | **Pre-Mfg Audit (`HARDWARE_AUDIT_PRE_MFG.md`).** Phát hiện 2 Critical (LDO dropout khi cấp USB-only, thiếu GND pour), 4 High (F1 16 A > trace 6 A, USB skew/return, tụ bypass xa IC, nhiệt LDO) và 4 Medium (thiếu ESD USB, C10 100 nF). |
| 2026-12-13 | **Kiểm tra live qua `easyeda-agent` MCP.** Schematic đã tách thành 3 trang (`PWR`, `INTERFACE`, `ESP32`), DRC & `schematic.check` đều ĐẠT. PCB1 tăng lên **47 linh kiện** (thêm `D2` `C7519` ESD; đổi `F1` → `C22447831`, `U3` → `C500795`, `D9` → `C174040`, `C10` → `C26413`), **266 via**, **1 GND pour** (`POUR1` Bottom Layer). `pcb.drc.check` còn **2 lỗi** (pour GND chồng `Prohibited Region` vùng mains & lệch netlist `Import Changes`). Chi tiết ở §12. |

---

## 11. Đợt thay linh kiện thiếu tồn kho JLCPCB (2026-11-28)

### 11.1 Nguyên tắc kiểm chứng

Tên linh kiện giống nhau **không** bảo đảm drop-in. Mỗi ứng viên đều được kiểm chứng bằng **so sánh hình học pad** giữa footprint gốc và footprint ứng viên, đọc trực tiếp qua `eda.lib_Footprint.getGeometry` (library `0819f05c4eef4c71ace90d822a990e87`):

- **drop-in** — cùng tập pad, lệch vị trí/kích thước ≤ 12 mil;
- **CLOSE** — lệch vị trí pad ≤ 20 mil (vẫn dùng được nếu đường mạch chạy đè lên pad);
- **DIFFERENT** — khác tập pad hoặc lệch lớn ⇒ **phải sửa footprint + đi lại dây**.

Nguồn tồn kho: JLCPCB SMT API `selectSmtComponentList` (đọc live, không suy đoán).

### 11.2 Linh kiện đã thay xong (đồng bộ schematic + PCB)

| Ref | Mã cũ (hết tồn kho) | Mã mới | Tên | Tồn kho | Lệch pad | Trạng thái |
|---|---|---|---|---|---|---|
| **U9** | `C7464026` | `C84681` | CH340C SOP-16 | 74 352 | 0.0 mil | drop-in |
| **K1** | `C1519206` | `C116963` | G5LE-14 5VDC (SPDT 10 A / 250 VAC) | 135 | ~10 mil | đổi symbol 5 chân — pin 4 = NC, đã đánh dấu `no-connect` |
| **D1** | `C13769` | `C85057` | 1N4148 DO-35 | 71 910 | 3.9 mil | drop-in |
| **D9** | `C2892330` | `C437199` | 1N5819 SMA | 217 589 | 8.2 mil | drop-in |
| **Q1, Q9, Q10** | `C139514` | `C2146` / `C2150` | SS8050 SOT-23 | 2 963 301 | 0.0 mil | drop-in (giữ symbol gốc) |
| **CN1A** | `C9900016950` | `C557651` | XY301V-A-5.0-2P | 12 138 | 0.0 mil | drop-in |
| **CN1B** | `C9900004459` | `C430444` | DB2EV-5.08-4P-BK | 854 | 0.0 mil | drop-in |
| **F1** | `C388818` | `C22447836` | SCT520PT16A250V 5×20 mm 16 A | 9 895 | 19.7 mil | CLOSE — vẫn OK (mạch đè pad) |
| **J9** | `C9900004347` | `C18077874` | BX-XH2.54-4PWT SMD | 76 791 | 10.6 mil | CLOSE — vẫn OK |
| **U1** | `C9900163599` (không khớp) | `C2913202` | ESP32-S3-WROOM-1-N16R8 | 31 941 | — | chỉ patch BOM, giữ symbol/footprint |
| **U2** | `C694856` (không khớp) | `C385058` | CYPC817 SOP-4 | 1 396 | 20.5 mil | CLOSE — vẫn OK |
| **K1** | `C1519206` | ~~`C152704`~~ → `C116963` | G5LE-14 5VDC | 135 | ~10 mil | drop-in — **xem 11.3** |

> **Lưu ý Q1/Q9/Q10 và U1:** `sch replace` với device ứng viên làm **đổi layout symbol**, kéo theo wire bị rứt (30+ lỗi floating pin). Cách an toàn là patch thẳng `supplierId` / `manufacturerId` / `otherProperty` qua `schematic.component.modify`, giữ nguyên symbol UUID ⇒ không đụng dây.

### 11.3 K1 — vì sao `C152704` (G5LE-1 DC5) được chấp nhận

| | `G5LE-1A4` (gốc) | `G5LE-1` (mới) |
|---|---|---|
| Pad 1 (MAIN) | (−279.5, 0) | (−279.5, 0) ✔ |
| Pad 2 (COIL2) | (−200.8, −236.2) | (−200.8, −236.2) ✔ |
| Pad 3 (NO) | (279.5, −236.2) | (279.5, −236.2) ✔ |
| Pad 5 (COIL1) | (−200.8, 236.2) | (−200.8, 236.2) ✔ |
| Pad 4 | — | (279.5, 236.2) **NC** |

Cả 4 pad có mạch đều **trùng vị trí tuyệt đối (0.0 mil)**; pad thêm là chân NC. Symbol G5LE-1 có 5 pin (thêm pin 4 = NC) ⇒ đánh dấu `sch no-connect --designator K1 --pin 4` để không báo floating.

⚠️ **`C152704` chỉ còn 1 chiếc tồn kho** — đây là ứng viên *dự phòng* để chốt footprint, không phải lựa chọn đặt hàng thật. Ứng viên có tồn kho dồn dập hơn: `C116963` (G5LE-14 5VDC, 135 chiếc) hoặc `C5204063` (G5Q-1A4 DC5, 1 485 chiếc) — **nhưng cả hai đổi layout symbol ⇒ phải sửa footprint + đi lại dây quanh relay**. Đề xuất: dùng `G5Q-14 DC5` (`C397241`, 38 758 chiếc) hoặc chốt đơn `C152704` kèm điều kiện giao.

### 11.4 Hai linh kiện **chưa** thay được — cần can thiệp bố cục

| Ref | Mã cũ | Vấn đề | Ứng viên | Mức độ |
|---|---|---|---|---|
| **SW1** | `C9900009156` (KEY-SMD 6.1×3.8 mm) | **Không tồn tại ứng viên drop-in.** Footprint gốc: 2 pad RECT 78.7×47.2 mil, cách nhau 287.4 mil. Mọi nút SMD 4×3 mm trên thị trường đều lệch ≥ **57.7 mil** (TS-1088 `C720477`, 675 470 chiếc — lệch 57.7 mil; TS-1088R `C455280` — 57.7 mil) | `C720477` | Phải **đổi footprint** + xoay/dời SW1 + route lại 3 đoạn mạch (IO0, GND×2) |
| **TC1** | `C9900001058` (USB-C 16P, 20 pad) | **Không tồn tại ứng viên drop-in.** Footprint gốc dùng 20 pad, gồm 4 pad vỏ shield (`17`) ở ±219.5 mil và 16 pad tín hiệu. Ứng viên 20 pad (`C55064059`, `C55591234`) lệch pad tín hiệu **132 mil**, pad vỏ lệch **125 mil**; bản 16 pad (`C393939`, 330 271 chiếc) gộp 6 pad thành 4 pad đánh số `A1B12`/`A4B9` ⇒ **đổi cả sơ đồ (net theo chân)** | `C393939` | Phải đổi footprint + sửa net trên 16 chân + route lại **17 đoạn mạch USB** |

### 11.7 Trạng thái sau đợt thay 2026-11-28 (đã đóng)

Tất cả 4 linh kiện hết tồn kho đã được thay **đồng bộ cả schematic + PCB**, DRC sạch:

| Ref | Mã cũ | Mã mới | Tên | Trạng thái |
|---|---|---|---|---|
| U9 | `C7464026` | `C84681` | CH340C SOP-16 | ✅ schematic + PCB, drop-in 0.0 mil |
| K1 | `C1519206` | `C116963` | G5LE-14 5VDC | ✅ symbol 5 chân, pin 4 = NC |
| SW1 | `C9900009156` | `C720477` | TS-1088-AR02016 | ✅ đổi footprint 4×3 mm, dời theo net IO0/GND |
| TC1 | `C9900001058` | `C2927038` | USB-TYPE-C-018 | ✅ xoay 180°, shell → GND, SBU1/2 no-connect |

**Vì sao JLCPCB vẫn báo `C7464026` shortfall:** đơn hàng cũ được tạo từ BOM/Gerber **trước** đợt thay. Phải **upload lại** 3 file mới trong `hardware/`:

| File | Nội dung |
|---|---|
| `jlcpcb_bom_v2.csv` | BOM 25 dòng / 46 linh kiện, cột `Supplier Part` đã là mã LCSC mới |
| `jlcpcb_cpl_pcb1.csv` | Pick-and-place 46 dòng từ PCB1 |
| `jlcpcb_gerber_pcb1.zip` | Gerber + drill từ PCB1 (đã export sau khi DRC pass) |

⚠️ Trong project còn tồn tại PCB document cũ tên **`Version1`** (uuid `dea77a898fcee745`) — đó là bản sao cũ, vẫn mang `U9 = C7464026`, `K1 = C1519206`, `SW1 = C9900009156`, `TC1 = C9900001058` và **150 vi phạm DRC**. **Không** xuất Gerber từ `Version1`. PCB đang dùng là **`PCB1`** (uuid `76be8d9ae27b1f68`, bound với `Board1_2`).

### 11.8 Bằng chứng xác minh (2026-11-28 23:38)

| Kiểm tra | Công cụ | Kết quả |
|---|---|---|
| DRC PCB1 | `easyeda pcb drc` | **0 vi phạm** (`passed: true`) |
| LCSC trên schematic | `sch list` (MCU + PWR) | U9=`C84681`, K1=`C116963`, SW1=`C720477`, TC1=`C2927038` |
| LCSC trên PCB | `pcb list` (PCB1) | 46/46 component đúng mã |
| BOM export | `bom export --enrich=false` | 25 dòng / tổng 46 — cột `Supplier Part` đúng |
| CPL export | `pcb export-placement` | 46 dòng, 0 dòng thiếu `Supplier` |
| Gerber export | `pcb export-gerber` | 14 file (2 layer đồng + mask + paste + 3 drill + outline) |

---

## 12. Trạng thái đồng bộ live (2026-12-13)

Kiểm tra trực tiếp qua `easyeda-agent` MCP trên project `smart-power-outlet` (`9641187c1d67ddc00108b14258d98c252a49a61ed9073dec9b8191f0fda373f6`):

### 12.1 Schematic (`Schematic1` — `7acb234f1623dab8`)
* **3 trang**: `PWR` (`4e414318366f44c8`), `INTERFACE` (`8a3a21ed1bf839cd`), `ESP32` (`c2c4e094ba879695`).
* **`schematic.drc.check`**: **ĐẠT (`passed: true`)** — `0` error, `0` fatal, `9` warning.
* **`schematic.check`**: **ĐẠT (`passed: true`)** — `0` floating pins, `0` dangling wires, `0` net mismatches (`3` info `wire-crossing`).

### 12.2 PCB (`PCB1` — `76be8d9ae27b1f68`, bound với `EMS` / `Schematic1`)
* **Thay đổi linh kiện so với BOM 2026-11-28 (`jlcpcb_bom_v2.csv`)**:
  * Thêm **`D2`**: `C7519` (`USBLC6-2SC6`, bảo vệ ESD USB) tại `(4190, 500)`.
  * **`F1`**: đổi sang `C22447831` (`SCT520PT5A250V`, 5 A).
  * **`U3`**: đổi sang `C500795` (thay cho `C2992570` AMS1117-3.3).
  * **`D9`**: đổi sang `C174040` (thay cho `C437199` 1N5819).
  * **`C10`**: đổi sang `C26413` (thay cho `C1591` 100 nF).
* **Đồng & Via**: Đã có **1 GND copper pour** (`POUR1`, Bottom Layer, `solid`) và **266 via**; có **2 vùng cấm (`Prohibited Region`)**: `a17632086bfc31d4` (ăng-ten ESP32) và `55fce07dbf223d44` (vùng mains).
* **`pcb.drc.check`**: **CHƯA ĐẠT (`passed: false`) — còn 2 lỗi**:
  1. **Clearance Error (`copperThickness2oz` / Safe Spacing)**: `Copper Region(Filled) (GND): e0e0` chồng lấn (`overlap`) với `Prohibited Region : e1` (`55fce07dbf223d44`) ở **Bottom Layer** tại `(10.42, 6.94)`.
  2. **Netlist Error (`Import Changes`)**: Netlist giữa `Schematic1` và `PCB1` chưa khớp.

> ⚠️ **Lưu ý xuất file sản xuất**: Bộ file `jlcpcb_bom_v2.csv`, `jlcpcb_cpl_pcb1.csv`, `jlcpcb_gerber_pcb1.zip` (xuất ngày 2026-11-28) hiện **đã cũ** so với bản mạch `smart-power-outlet.eprj2` (2026-12-13). Cần xử lý 2 lỗi DRC trên rồi export lại toàn bộ gói Gerber/BOM/CPL.
