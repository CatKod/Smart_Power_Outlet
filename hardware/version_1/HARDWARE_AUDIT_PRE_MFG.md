# Pre-Manufacturing Hardware Audit — Smart Power Outlet

**Ngày kiểm tra:** 2026-11-30
**Board:** `smart-power-outlet` / PCB1 (`76be8d9ae27b1f68`), 158.7 × 85.0 mm
**Phương pháp:** LTspice 26.1.1 (mô phỏng SPICE), đọc trực tiếp từ EasyEDA Pro
qua `easyeda-agent` (netlist export 12:51, `pcb.line.list` 12:53, `pcb.pour.list`,
`pcb.drc.check`, `pcb.report`, `pcb.outline.get`), đối chiếu datasheet Omron G5LE-14
và Espressif ESP32-S3.

> **Lưu ý về nguồn số liệu:** netlist cũ (`netlist_now2.json`, 26/11) đã **stale 4 ngày**
> và chứa sai lệch 35 chân. Báo cáo này dùng **netlist export trực tiếp lúc 12:51**.
> Đặc biệt: `Q2/Q3` thực tế là `G=+3V3, S=UART_TX/UART_RX, D=PZEM_RX/PZEM_TX`
> (topology đúng), **không phải** như bản cũ ghi.

---

## 1. KẾT LUẬN NHANH

| Mức | Số lượng | Nội dung |
|---|---|---|
| 🔴 **CRITICAL** | 2 | LDO dropout khi cấp nguồn USB; không có mặt phẳng đất (0 copper pour) |
| 🟠 **HIGH** | 4 | Cầu chì 16 A không bảo vệ trace 6 A; chênh lệch USB 24.28 mm; tụ giải pháp đặt xa; nhiệt LDO |
| 🟡 **MEDIUM** | 4 | Thiếu ESD USB; `C10` 100 nF thay vì 1 µF; `D9` 1 A marginal; không có via stitch GND |
| 🟢 **SAFE / ĐÃ XÁC MINH** | 7 | Relay, flyback, opto, cách ly, creepage, level shifter, auto-reset |

**DRC: 0 violations (xác nhận trực tiếp lúc 12:19).**

**Không có lỗi nào chặn gửi đi in**, nhưng 2 lỗi CRITICAL dưới đây nên sửa **trước khi đặt hàng**
vì đều là thay đổi phần mềm/giá trị, không cần respin bản mạch.

---

## 2. 🔴 CRITICAL

### C-1. AMS1117-3.3 rơi vào vùng dropout khi cấp nguồn qua USB

**Đường nguồn (xác nhận từ netlist live):**
```
USB_VBUS → D9 (1N5819 Schottky) → +5V → U3 (AMS1117-3.3) → +3V3 → ESP32-S3
PS1 (HLK-PM01) → +5V   (song song, chỉ hoạt động khi có điện lưới)
```

**Đo trực tiếp bằng LTspice** (`t6c_d9.log`, quét DC dòng tải rail +5V):

| Dòng tải | +5V rail | Vf(D9) |
|---|---|---|
| 50 mA | 4.2999 V | 0.4501 V |
| 200 mA | 4.2998 V | 0.4502 V |
| 500 mA | 4.2995 V | 0.4505 V |

**Yêu cầu của AMS1117-3.3** (datasheet): dropout 1.1 V typ / 1.3 V max
→ cần Vin ≥ **4.40 V** (typ) hoặc **4.60 V** (max).

| USB VBUS | +5V rail | Headroom vs 4.40 V | Kết luận |
|---|---|---|---|
| 4.40 V | 3.95 V | **−0.45 V** | ❌ Dropout nặng |
| 4.75 V | 4.30 V | **−0.10 V** | ❌ Dropout |
| 5.00 V | 4.55 V | +0.15 V | ⚠️ Chỉ đạt typ, chưa đạt worst-case |

**Hệ quả** (chỉ khi cắm USB mà không có điện lưới):
- Rail 3V3 rơi xuống khoảng **3.05–3.20 V** ở đỉnh WiFi TX 500 mA
- ESP32-S3 có ngưỡng brownout ~3.0 V → **biên gần bằng 0**
- Rail 3V3 không còn ở 3.3 V như thiết kế giả định

**Khi có điện lưới (PS1):** +5V = 5.0 V → Vin(LDO) = 4.85 V → **đạt yêu cầu, không dropout**.
→ Vấn đề này **chỉ xảy ra ở chế độ USB-only**, tức đúng chế độ bạn dùng để nạp firmware.

**Cách sửa (không cần respin):**

| Phương án | Sửa gì | Chi phí |
|---|---|---|
| **A (khuyến nghị)** | Đổi `D9` 1N5819 → **1N5819W / SS14** hoặc tốt hơn **Schottky 1 A Vf ≤ 0.30 V** (vd: `SS14` Vf 0.32 V, `SK34` Vf 0.28 V) | ~0.02 $ |
| **B** | Đổi `U3` AMS1117-3.3 → **AP2112K-3.3** (dropout 0.25 V @ 600 mA) | +0.01 $ |
| **C** | Đổi `U3` → **MP1584 / LM2596** (buck, hiệu suất cao) | +0.10 $ |

Riêng phương án A: +5V = 4.75 − 0.32 = **4.43 V** → headroom +0.03 V so với 4.40 V typ,
vẫn chưa thoải mái cho worst-case 4.60 V. **Phương án B (AP2112K) là chắc chắn nhất**:
dropout 0.25 V → cần Vin ≥ 3.55 V, và rail 5 V thoải mái. Cả hai phương án đều là
thay đổi **giá trị linh kiện**, không phải đổi footprint.

### C-2. Không có mặt phẳng đất — 0 copper pour

`pcb.pour.list` → `count: 0` (xác nhận trực tiếp).

Toàn bộ **322.2 mm** đường đồng GND được đi bằng track, với bề rộng tối đa
**20 mil (0.51 mm)** — 66 đoạn 20 mil, 18 đoạn 10 mil.

Hậu quả:
- **RF:** ESP32-S3 không có mặt phẳng đất → ăng-ten hiệu quả, bức xạ nhiễu. Board 158 mm
  là cỡ sóng nửa sóng ở 2.4 GHz.
- **USB:** đường viền điện trở về của cặp vi sai bị đứt → SI/EMI, không phải do skew thuần.
- **Nhiệt:** AMS1117 SOT-223 không có đồng lan tải nhiệt → xem H-4.
- **Relay:** vòng dòng cuộn dây trở về chạy trong track hẹp → nhiễu switching.

**Cách sửa (nên làm, không cần respin):**
- Thêm 1 vùng đồng (pour) **GND ở lớp Bottom** phủ toàn bộ vùng mạch mạng
- **Loại trừ (keepout)** khu vực mains: `AC_L`, `AC_N`, `L_OUT`, `PE` và vùng quanh
  `PS1`, `J1`, `J2`, `CN1A`, `CN1B`, `F1`, `RV1`, `K1`
- Ưu tiên pour ở **Bottom layer** vì đường mains hiện đang đi cả 2 lớp
- Thêm **via stitch GND** dọc theo mặt phẳng (0.3–0.5 mm drill) mỗi 5–8 mm

---

## 3. 🟠 HIGH

### H-1. Cầu chì 16 A không bảo vệ được trace 2.5 mm (6.06 A)

Sử dụng công thức **IPC-2221 lớp ngoài** (đã hiệu chỉnh `k` để khớp với các giá trị
tra cứu: 10 mil → 1.1 A, 100 mil → 6.1 A, 200 mil → 10.5 A), 1 oz Cu, ΔT = 40 °C:

| Net | Bề rộng | Dòng chịu được |
|---|---|---|
| `AC_L_IN` | 3.00 mm | 6.91 A |
| `AC_L` | 2.50 / 3.00 mm | **6.06 A** ← yếu nhất |
| `AC_N` | 2.50 / 3.00 mm | 6.06 A |
| `L_OUT` | 2.50 mm | 6.06 A |
| `PE` | 2.50 mm | 6.06 A |

**Chuỗi bảo vệ:**
```
F1 fuse SCT520PT16A250V                        16 A   ← mạnh nhất
J1/J2 connector XY301V-A-5.0-3P                15 A
K1 relay G5LE-14 @ 120 VAC                     10 A
K1 relay G5LE-14 @ 250 VAC (tải resistive)      5 A
PCB trace yếu nhất (2.5 mm)                     6.06 A ← yếu hơn cầu chì
```

→ **Cầu chì 16 A không bảo vệ trace 6 A.** Quá tải kéo dài sẽ nung nóng rồi cháy
trace (rủi ro cháy) trước khi cầu chì đứt.

**Sửa:** đổi `F1` **16 A → 5 A hoặc 6 A** fast-blow (dòng SCT52 có sẵn 5 A/6 A).
Cầu chì 5 A vẫn trên rating relay 10 A → relay vẫn chịu tải đầy đủ.
Hoặc mở rộng các trace 2.5 mm lên ≥ 3.0 mm.

> **Lưu ý thêm:** `K1` là **G5LE-14 bản tiêu chuẩn** (10 A @120 VAC / 5 A @250 VAC
> resistive / 2 A @250 VAC inductive). Bản 16 A là `G5LE-1-E`. Nếu bạn thực sự
> cần 16 A thì phải đổi sang biến thể `-E` **và** sửa cầu chì + trace cho khớp.

### H-2. Chênh lệch độ dài cặp USB 24.28 mm

Đo trực tiếp từ `pcb.line.list` (403 track) và xác nhận bằng `pcb.report`:

| Đường | Chiều dài |
|---|---|
| `USB_DP` | 24.58 mm |
| `CH340_DP` | 27.10 mm |
| **→ cặp DP** | **51.68 mm** |
| `USB_DN` | 18.97 mm |
| `CH340_DN` | 8.43 mm |
| **→ cặp DN** | **27.40 mm** |
| **SKEW** | **24.28 mm = 956 mil (47 % chiều dài DP)** |

Về mặt **thời gian**: 24.28 mm × 5 ps/mm = 0.121 ns, rất thoải mái so với chu kỳ
USB-FS 125 ns. → **skew thuần không phải vấn đề.**

Vấn đề thật là: cặp USB nhảy lớp (DP dùng lớp 1 **và** 2, DN dùng lớp 1 và 2)
**mà không có mặt phẳng đất và không có via stitch** → đường trở về bị đứt,
gây EMI và suy giảm tín hiệu **tệ hơn nhiều** so với skew thuần.

**Sửa:** ưu tiên **thêm ground pour + via stitch** (đã nêu ở C-2). Nếu muốn cân bằng
chiều dài, dùng `pcb.equal_length_group.create` cho `USB_DP`/`USB_DN` và
`CH340_DP`/`CH340_DN`, hoặc đi tay cho cặp cân bằng.

### H-3. Tụ giải pháp đặt quá xa IC

Đo bằng `pcb.components.list` (1 đơn vị = 1 mil):

| Khoảng cách | Cặp | Ghi chú |
|---|---|---|
| **26.44 mm** | `C12` 100 nF → `U1` | ⚠️ quá xa (nên < 5 mm) |
| **45.56 mm** | `C4` 10 µF → `U1` | ⚠️ |
| **19.99 mm** | `C3` 100 nF → `U1` | ⚠️ |
| **15.64 mm** | `C11` 10 µF → `U1` | ⚠️ |
| **17.59 mm** | `C9` 100 nF → `U9` | ⚠️ |
| **20.03 mm** | `C2` 100 nF → `U3` | ⚠️ |
| **19.47 mm** | `C1` 10 µF → `U3` | ⚠️ |
| **48.29 mm** | `C8` 10 µF → `U3` | ⚠️ |
| 39.84 mm | `D1` flyback → `K1` cuộn dây | ⚠️ nên < 15 mm |
| 28.09 mm | `C10` → `U1` (ESP_EN RC) | ⚠️ |
| 8.39 mm | `D1` → `U2` | ✅ |
| 27.91 mm | `R15` → `Q1` | ⚠️ |
| 43.72 mm | `Q1` → `K1` | ⚠️ |

Espressif khuyến nghị tụ 100 nF **≤ 5 mm** từ chân nguồn, tụ bulk 10 µF ≤ 10 mm.
ESP32-S3 là IC nhạy với nhiễu nguồn nhất trên board (WiFi TX 500 mA burst).

**Sửa:** dời `C12` (100 nF) và `C3` (100 nF) sát chân nguồn `U1`; dời `C9` sát `U9`;
dời `C1`/`C2` sát `U3`; dời `D1` sát cuộn dây `K1`.

### H-4. AMS1117 nóng vì không có đồng lan tải nhiệt

P = (V5 − V3V3) × I = (5.0 − 3.3) × I

| Dòng | Công suất | ΔT (RθJA 60 °C/W, có pour) | Tj |
|---|---|---|---|
| 150 mA | 0.255 W | 15 °C | 42 °C |
| 340 mA | 0.578 W | 35 °C | 62 °C |
| 500 mA | **0.850 W** | **51 °C** | **78 °C** |

Với **0 copper pour**, RθJA thực tế còn tệ hơn nhiều (thiếu đến 60–80 %).
AMS1117 cho phép tối đa 125 °C — chưa vượt, nhưng đây là linh kiện nóng nhất board.

**Sửa:** thêm pour đất dưới `U3` (mục C-2) — đây là cách rẻ nhất và hiệu quả nhất.

---

## 4. 🟡 MEDIUM

### M-1. Thiếu ESD protection cho USB
Net `USB_DP`, `USB_DN`, `USB_VBUS` chỉ có: `TC1`, `R8`/`R11` (22 Ω series),
`C8`, `D9`, `R9`/`R10`. **Không có diode ESD nào.**
→ Nên thêm `USBLC6-2SC6` (2 kênh, ESD + clamp) ngay cạnh `TC1`.
Đây là thay đổi **bổ sung linh kiện**, cần đổi footprint → cân nhắc respin hoặc
chấp nhận rủi ro.

### M-2. `C10` trên ESP_EN = 100 nF, nên là 1 µF
Netlist live: `C10` 100 nF (`ESP_EN` ↔ `GND`), `R7` 10 kΩ (+3V3 → ESP_EN).
Espressif ESP32-S3 Hardware Design Guidelines khuyến nghị **1 µF** trên chân EN.
`SW1` (boot) cũng ở xa `U1` (31.98 mm).
**Sửa:** đổi `C10` 100 nF → 1 µF (cùng footprint 0603). Rẻ, nên làm.

### M-3. `D9` 1N5819 (1 A) marginal với USB-C
Dòng đỉnh: ESP32 TX 500 mA + CH340C 30 mA + cuộn relay 80 mA ≈ **610 mA**.
Rating 1 A của 1N5819 → biên 64 %, và nhiệt SMA không lan được.
Nếu dùng nguồn USB-C 3 A thì cần diode ≥ 2–3 A. (Gắn với C-1 phương án A:
`SS14` là 1 A, `SK34`/`B5819` 3 A tốt hơn.)

### M-4. Không có via stitch GND cho cặp USB nhảy lớp
`USB_DP` và `CH340_DP` đều dùng cả lớp 1 và lớp 2. Không có via GND nào
đóng vai trò return-path stitching. → Xử lý cùng C-2.

---

## 5. 🟢 ĐÃ XÁC MINH — AN TOÀN

### ✅ K-1. Chân relay `K1` (G5LE-14) — đúng hoàn toàn
Đối chiếu **vector datasheet Omron** (`g5le.pdf`) + symbol EasyEDA (`k1_symbol.svg`):
- Pin 1 = **COM** (cánh cửa động)
- Pin 2 & Pin 5 = **cuộn dây 5 V** ($R = 63\ \Omega$, $P = 400$ mW)
- Pin 3 = **NO** (Normally Open)
- Pin 4 = **NC** (đánh dấu floating / no-connect)

Netlist live xác nhận: `K1|1 = AC_L`, `K1|3 = L_OUT`, `K1|2 = +5V`,
`K1|5 = RELAY_COIL_N`, `K1|4 = (trống)`.
→ **Sơ đồ và PCB đi dây đúng 100 %, an toàn.**

### ✅ K-2. Diode flyback `D1` chặn điện áp ngược cảm ứng
Netlist: `D1|1 = +5V`, `D1|2 = RELAY_COIL_N` → diode nối ngược cảm ứng, đúng cực.

Mô phỏng LTspice (`t2_relay.log`):
| Trường hợp | Kết quả |
|---|---|
| Case B — **có D1** | đỉnh điện áp cuộn dây = **5.82 V** ✅ (bị kẹp an toàn) |
| Case C — **không D1** | đỉnh = **349.33 V** ⚠️ (không có D1 sẽ hỏng mosfet) |
| Case A — CTR 200 %, Vf 1.25 V | $I_{coil}$ = 70.1 mA, $V_{CE(sat)}$ = 0.103 V ✅ |
| Case D — CTR 100 % | $I_{coil}$ = 76.3 mA, $V_{CE(sat)}$ = 0.103 V ✅ |
| Case E — R_coil 79.4 Ω, Vf 1.4 V | $I_{coil}$ = 54.5 mA, $V_{CE(sat)}$ = 0.087 V ✅ |

S8050 dẫn dòng cuộn dây thoải mái ở mọi trường hợp CTR/Vf → **thiết kế driver đúng**.

### ✅ K-3. Optocoupler `U2` (CYPC817) — cách ly đúng
`U2|1 AN → PC817_AN`, `U2|2 CAT → GND`, `U2|3 EMI → PC817_EM`, `U2|4 COL → +5V`.
LED phía đầu vào (điện áp thấp), phototransistor phía đầu ra → **rời đúng chiều**.
`PS1` là SMPS cách ly 3000 VAC → không có đường dẫn điện trở về mains.

### ✅ K-4. Khoảng cách creepage 220 V — đạt IEC 60664-1
Hai kẹp mảnh nhất trên board là **3.00 mm** (`CN1A`, `J1`, `J2`, `PS1`).
IEC 60664-1 basic insulation @ 250 Vrms yêu cầu **2.5 mm** → **đạt**.
Khoảng cách từ mạch mains tới mạch điện áp thấp: tệ nhất **25.4 mm**
(`CN1B` → `U3`) — rất thoải mái.

### ✅ K-5. Level shifter BSS138 `Q2`/`Q3` — topology đúng (đã kiểm lại)
Netlist **live** (bản cũ 26/11 ghi sai):
```
Q2: G=+3V3,  S=UART_TX,  D=PZEM_RX
Q3: G=+3V3,  S=UART_RX,  D=PZEM_TX
```
Đây là topology bidirectional shifter kinh điển. Mô phỏng LTspice (`t3_levelshifter.log`):
- `USB`/ESP32 side 3.3 V, `PZEM` side 5 V, `R4`/`R6` 10 kΩ pull-up lên +5 V
- Drain ở 5.000 V khi cao, 0.026 V khi thấp → **mức logic đúng cả 2 chiều**
- Không có dòng rò qua mạch khi FET dẫn (3.4 nA) → **không tải quá mức**

### ✅ K-6. Auto-reset ESP32-S3 (Q9/Q10) — hoạt động đúng
Netlist live: `Q9` (C=ESP_EN, B←CH340_DTR qua R12, E=CH340_RTS),
`Q10` (C=IO0, B←CH340_RTS qua R13, E=CH340_DTR), `R7` 10 kΩ pull-up EN,
`R14` 10 kΩ pull-up IO0, `SW1` kéo IO0 xuống GND.

Mô phỏng LTspice (`t1_en_io0.log`) — bảng trạng thái thực đo:

| DTR | RTS | ESP_EN | IO0 | Chế độ |
|---|---|---|---|---|
| H | H | 3.30 | 3.30 | chạy bình thường ✅ |
| H | L | 0.015 | 3.30 | giữ reset ✅ |
| L | H | 3.30 | 0.015 | **download mode** ✅ |
| L | L | 0.015 | 0.015 | reset + download ✅ |

→ `esptool` sẽ vào bootloader và thoát ra đúng. **Mạch auto-reset hoạt động chuẩn.**

### ✅ K-7. USB-C đúng chuẩn
`TC1` là receptacle 16 pin, `R9`/`R10` = **5.1 kΩ** từ `USB_CC1`/`USB_CC2` xuống GND
→ **Rd đúng chuẩn USB-C sink**. `R8`/`R11` = 22 Ω series trên D+/D− → đúng chuẩn.

---

## 6. BẢNG HÀNH ĐỘNG

### Sửa được ngay (chỉ đổi giá trị/linh kiện, không respin) — **NÊN LÀM TRƯỚC KHI IN**

| # | Hành động | Mức | Lý do |
|---|---|---|---|
| 1 | Đổi `F1` 16 A → **5 A** hoặc 6 A fast-blow | 🟠 | bảo vệ trace 6 A |
| 2 | Đổi `U3` AMS1117-3.3 → **AP2112K-3.3** (dropout 0.25 V) | 🔴 | hết dropout USB-only |
| 3 | Đổi `D9` 1N5819 → **Schottky Vf ≤ 0.32 V** (`SS14`) | 🔴 | giảm tổng sụt áp |
| 4 | Đổi `C10` 100 nF → **1 µF** (ESP_EN) | 🟡 | theo guideline Espressif |
| 5 | Thêm **copper pour GND lớp Bottom** + **via stitch**, loại trừ vùng mains | 🔴 | RF/EMI/nhiệt/USB return |
| 6 | Dời `C12`,`C3` sát `U1`; `C9` sát `U9`; `C1`,`C2` sát `U3`; `D1` sát `K1` | 🟠 | giảm nhiễu nguồn |
| 7 | Thêm **USBLC6-2SC6** cho ESD USB | 🟡 | bảo vệ cổng USB |

> Mục 1–4, 6: sửa được **ngay trên EasyEDA** bằng `schematic.component.modify` +
> `pcb.import_changes` → **không cần respin**.
> Mục 5: dùng `pcb.pour.create` + `pcb.pour.rebuild` → không cần respin.
> Mục 7: cần thêm footprint mới → **nên respin** nếu muốn.

### Nếu quyết định respin
Thêm luôn vào danh sách thay đổi:
- `USBLC6-2SC6` (ESD)
- Khe hở GND–mains rõ ràng hơn (hiện đã 25.4 mm — ổn, nhưng tạo vùng keepout rõ ràng)
- Via stitch dọc mép vùng mains
- Test point cho rail +5V / +3V3

---

## 7. NHẬT KÝ MÔ PHỎNG

| File | Nội dung | Kết quả chính |
|---|---|---|
| `t1_en_io0.cir/.log` | Auto-reset EN/IO0 | bảng trạng thái 4 trường hợp ✅ |
| `t2_relay.cir/.log` | Driver relay 5 case | D1 kẹp 5.82 V; không D1 → 349 V |
| `t3_levelshifter.cir/.log` | BSS138 5 case | 5.000 V / 0.026 V ✅ |
| `t6c_d9.cir/.log` | Quét DC drop D9 | Vf ≈ 0.45 V, rail 4.2995 V @ 500 mA |
| `t14c_transient.cir/.log` | Transient burst WiFi | xác nhận rail sụt |
| `ipc_fitted.py` | Hiệu chỉnh IPC-2221 | trace 2.5 mm → 6.06 A |
| `live_netlist.py` | Netlist live 12:51 | 46 linh kiện, 32 net |
| `live_pcb_audit.py` | 403 track live | skew 24.28 mm, GND 322 mm |

**Ghi chú về các lần chạy thất bại:** 3 job LTspice nền (`3764`, `3765`, `3766`) báo
`exit_code=4294967295` vì chạy song song trên cùng file `.cir`/`.raw` — tranh chấp
file output, không phải lỗi mạch. Kết quả chính thức lấy từ các lần chạy tuần tự
(`t2_relay.log` lúc 11:03, `t6c_d9.log` lúc 12:29) với `Direct Newton iteration succeeded`.

**Lưu ý về mô hình AMS1117:** macromodel hành vi (dropout theo dòng tải) gây vòng lặp
đại số trong LTspice, nên kết luận dropout được **suy ra bằng số học** từ giá trị
D9 đo trực tiếp (t6c) và datasheet AMS1117 (1.1/1.3 V) — không phải từ transient.
Đó là lý do mọi phép tính dropout trong báo cáo đều dùng số học tường minh.
