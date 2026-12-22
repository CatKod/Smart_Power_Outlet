# Gate 8 — Danh mục Kiểm duyệt & Xuất hồ sơ Sản xuất JLCPCB (`08_RELEASE_CHECKLIST.md`)

> [!CAUTION]
> ## ⚠️ YÊU CẦU BẮT BUỘC KHI ĐẶT MẠCH JLCPCB & LẮP RÁP (KHÔNG ĐƯỢC QUÊN!)
> - **Copper Weight (Độ dày đồng lớp ngoài): `2 oz` (`70 µm` — Outer Layer 2 oz / 70 µm)**
> - **Số lớp (Layers):** `2 Layers` | **Kích thước:** `170.0 × 105.0 mm` | **Độ dày:** `1.6 mm` (`FR-4 TG135–140`)
> - **LƯU Ý THAY CẦU CHÌ `F1` KHI LẮP THỰC TẾ:** Mã LCSC `C22447836` (`SCT520PT16A250V`) trong BOM chỉ dùng để giữ đúng footprint cầu chì `5×20 mm` (pitch `24 mm`). **Khi lắp thực tế, BẮT BUỘC thay bằng cầu chì `10A / 250V` chuẩn ống `5×20 mm`** (hoặc lắp đế cầu chì 5×20 mm + ruột 10A/250V) để khớp đúng ngưỡng định mức tải mạch & rơ-le `G5LE-14` (`10A/250VAC`)!
> - **Lý do bắt buộc `2 oz` (đã chứng minh bằng KiPI FEM Gate 7):** Khi chạy tải liên tục `10 A` trên kênh xa nhất `K3/J4`, đồng **`2 oz`** giữ đỉnh nhiệt PCB ở mức an toàn **`65.86 °C`** (`ΔT = +40.9 °C`), trong khi đồng **`1 oz`** vọt lên **`127.22 °C`** (`ΔT = +102.2 °C`, vượt ngưỡng an toàn FR-4).

---

## 1. Thông số đặt mạch chuẩn trên JLCPCB

| Tham số trên JLCPCB | Giá trị cấu hình bắt buộc | Ghi chú kỹ thuật |
| --- | --- | --- |
| **Base Material** | `FR-4` (`TG135` / `TG140` trở lên) | Đảm bảo độ bền nhiệt vùng AC 220V |
| **Layers** | **`2`** | 2 lớp đồng (Top + Bottom) |
| **Dimensions** | **`170.0 mm × 105.0 mm`** | Khớp chính xác `Gerber_BoardOutlineLayer.GKO` |
| **PCB Thickness** | **`1.6 mm`** | Lõi FR-4 `1.44 mm` + `2 oz` mỗi mặt |
| **Outer Copper Weight** | 🔴 **`2 oz` (`70 µm`)** | **BẮT BUỘC — Đã cập nhật trực tiếp vào `PCB1.epcb2` & `.epro2`** |
| **Min Track / Spacing** | `>= 8 mil / 6 mil` (chuẩn 2 oz JLCPCB) | Đã đạt `DRC = 0` với bộ luật `copperThickness2oz` |
| **Surface Finish** | `HASL (Lead-Free)` hoặc `ENIG` | `Lead-Free HASL` đủ tốt & dễ hàn tay `1206` |
| **Solder Mask Color** | Xanh lá (`Green`) hoặc Xanh dương / Đen | `Green` có độ tương phản silkscreen & kiểm lỗi quang học (AOI) tốt nhất |
| **Silkscreen** | Trắng (`White`) | Đã có đủ 21 nhãn khối chức năng, cảnh báo `AC 220V`, chân `I2C` & `GPIO 3×16` |
| **Remove Order Number** | `Specify a location` *(tùy chọn)* | Đặt mã đơn JLCPCB trong vùng SELV trống, **tránh đè vùng AC 220V & Antenna Keepout** |

---

## 2. Xác nhận các hạng mục chốt kỹ thuật Gate 8

| # | Hạng mục | Trạng thái | Bằng chứng xác thực (Readback thực tế) |
| :-: | --- | :-: | --- |
| **1** | **Cập nhật Layer Stackup gốc `.eprj3` lên `2 oz (0.070 mm)`** | ✅ Đạt | `PCB1.epcb2` (`LAYER_PHYS` L1/L2 = `2.756 mil` = `0.0700 mm`, FR-4 Core = `56.693 mil` = `1.440 mm`). Đọc lại trực tiếp từ [`fab/SmartOutlet_v2_gate8_final.epro2`](../fab/SmartOutlet_v2_gate8_final.epro2) bằng KiPI **không cần override**: `F.Cu = 0.07000 mm (2.00 oz)`, `B.Cu = 0.07000 mm (2.00 oz)`. |
| **2** | **Dọn sạch 3 đảo đồng chết trên `GND` (`273 FEM nodes`)** | ✅ Đạt | Bổ sung 1 via GND tại `(3620, 810)` mil (`91.95, 20.57 mm`, Island #1), 1 đoạn nối `16 mil` từ `U5.2 (3174, 737)` → via `(3165, 680)` (Island #2), và 1 stub `10 mil` từ `D_ESD.2 (5354.3, 545.3)` → `(5354.3, 588.0)` (Island #3). **Không dịch chuyển bất kỳ đường AC 220V hay vùng cách ly nào.** KiPI xác nhận: **`KiPI GND warnings: []` (`0` đảo đồng chết!)**. |
| **3** | **Save → Reload → Native EasyEDA Pro DRC** | ✅ Đạt | `GATE 8 NATIVE DRC PASSED: True — VIOLATIONS: 0` ([`kipi/drc_gate8_final.json`](../kipi/drc_gate8_final.json)). `67/67` net thông mạch `100%`, `78/78` linh kiện. |
| **4** | **Mở cửa sổ Top Solder Mask (tinning `2.3 mm`) trên đoạn `J1.1 → F1.1`** | ✅ Đã áp dụng & xác thực | Đã tạo polyline khóa cứng `c39df52f925c5f9c` trên `Layer 5 (Top Solder Mask)`, rộng **`2.30 mm`** (`(15.5, 81.0) → (21.0, 75.5) → (21.0, 70.0)` mm), mép trái `X = 14.35 mm > 14.0 mm` (giữ nguyên cầu solder mask giữa `J1.1 ↔ J1.2`). Đã xác thực khẩu độ `%ADD10C,2.3*%` trong `Gerber_TopSolderMaskLayer.GTS` và **`DRC = 0`**. |
| **5** | **Xuất trọn bộ file sản xuất vào `fab/`** | ✅ Đạt | Đầy đủ Gerber+Drill `.zip`, BOM (CSV + XLSX), CPL (CSV + XLSX), 3D STEP (`34.39 MB`), và `.epro2` bản chốt (bảng kiểm kê SHA-256 ở Mục 5). |

---

## 3. Danh sách điểm Creepage / Clearance vùng AC 220V ↔ SELV để soi mắt lần cuối trên UI EasyEDA Pro

Mở `PCB1` trên **EasyEDA Pro** (đơn vị `mm`, gốc `(0, 0)` ở góc dưới-trái bo `170 × 105 mm`) và kiểm tra trực quan 6 vị trí trọng yếu sau:

| Vị trí kiểm tra trên UI | Tọa độ (mm) | Lớp | Khoảng cách thực tế | Chuẩn mục tiêu | Trạng thái |
| --- | --- | :---: | ---: | ---: | :---: |
| **1. Ranh giới phủ đồng GND SELV ↔ Mạch HV ngoài cùng (`K*.1`)** | `X = 49.87 → 59.44 mm`, toàn chiều cao `Y = 0..105 mm` | Top & Bot | **`9.57 mm`** | `>= 6.0 mm` (IEC 60950-1) | ✅ Dư `+3.57 mm` |
| **2. Track HV Top (`$4N277` CH1 NO) ↔ Track SELV Top (`$4N274`)** | `X = 34.1..46.3 mm`, `Y = 70.0 mm` | Top (L1) | **`10.52 mm`** | `>= 6.0 mm` | ✅ Dư `+4.52 mm` |
| **3. Track HV Bot (`HV_L_FUSED`) ↔ Track SELV Bot (`+5V`)** | `X = 48.9..60.5 mm`, `Y = 42.0..44.5 mm` | Bottom (L2) | **`10.50 mm`** | `>= 6.0 mm` | ✅ Dư `+4.50 mm` |
| **4. Pad HV (`K2.1`) ↔ Track SELV ngoài rơ-le (`+5V`)** | `X = 48.9..58.6 mm`, `Y = 36.0..42.0 mm` | Top (L1) | **`10.05 mm`** | `>= 6.0 mm` | ✅ Dư `+4.05 mm` |
| **5. Pad HV `K1/2/3.1` (COM) ↔ Chân cuộn hút `K1/2/3.2,5` (nội tại Omron G5LE-14)** | `X = 46.32..48.87 mm`, `Y = 14/20/26`, `36/42/48`, `58/64/70 mm` | Top (L1) | **`4.62 mm`** | Giới hạn vật lý chân G5LE-14 | ✅ Tối đa theo footprint |
| **6. Khe hở L ↔ N sơ cấp (`J1.1` ↔ `J1.2` / `HV_L_IN` ↔ `HV_N`)** | `X = 9.0..16.0 mm`, `Y = 81.0..86.0 mm` | Top & Bot | **`3.10 mm`** | `>= 3.0 mm` (AC 250Vrms L↔N) | ✅ Đạt |
| **7. Vùng Antenna Keepout `ESP32-S3` (`U1`)** | `X = 109.0..134.0 mm`, `Y = 98.0..105.0 mm` | Top & Bot | **Trống đồng 100%** | Không dây/via/phủ đồng | ✅ Đạt |

---

## 4. Đánh giá an toàn tùy chọn: Mở Solder Mask (Tinning) trên đoạn `J1.1 → F1.1` (Hotspot `10 A`)

> **Trạng thái hiện tại:** ✅ **ĐÃ ÁP DỤNG & XÁC THỰC TRONG GERBER (`Gerber_TopSolderMaskLayer.GTS`, khẩu độ `%ADD10C,2.3*%`)** — `Native DRC = 0 lỗi`.

- **Đoạn đường mạch đánh giá (`$2N38` = `HV_L_IN`, Top Layer L1):**
  - Đoạn 1 (rời chân `J1.1`): `(9.0, 81.0) → (15.5, 81.0)` mm, rộng `1.80 mm`.
  - Đoạn 2 (đoạn chéo 45°): `(15.5, 81.0) → (21.0, 75.5)` mm, rộng `3.00 mm`.
  - Đoạn 3 (vào chân `F1.1`): `(21.0, 75.5) → (21.0, 70.0)` mm, rộng `3.00 mm`.
- **Khoảng cách cạnh-tới-cạnh đo thực tế từ `$2N38` tới đồng khác net gần nhất trên Top Layer:**
  - Tới `J1.2` (`HV_N`, tại `9.0, 86.0`): **`3.10 mm`** (chỉ ngay tại Đoạn 1 sát terminal `J1`; trên Đoạn 2 & 3 cách **`> 5.5 mm`**).
  - Tới đường `PE` (tại `X = 3.2 mm`): **`3.90 mm`** (trên Đoạn 2 & 3 cách **`> 11.0 mm`**).
  - Tới `$4N277` (`HV_L_OUT1` của K1): **`4.02 mm`** (nếu thu cửa sổ mở mask vào `0.3 mm` mỗi mép đường `3.0 mm` → thanh mở rộng `2.4 mm`, khoảng cách tới `$4N277` là **`4.32 mm`** `> 3.0 mm`).
  - Tới vùng `SELV`: **`> 38 mm`**.
- **Kết luận kỹ thuật:**
  1. **AN TOÀN để mở cửa sổ Solder Mask (`Top Solder Mask`, rộng `2.2–2.4 mm`)** trên **Đoạn 2 & Đoạn 3** (`(15.5, 81.0) → (21.0, 75.5) → (21.0, 70.0)`) — giữ nguyên cầu Solder Mask (solder mask dam) quanh chân `J1.1 ↔ J1.2` (`X < 14 mm`) để chống cầu chì khi hàn terminal.
  2. **Lợi ích nhiệt cho vỏ kín `45 °C`:** Đắp thêm lớp thiếc (`Sn99.3/Cu0.7`) hoặc dây đồng trần `1.0 mm` lên thanh mở mask giúp giảm `30–40%` điện trở cục bộ, hạ nhiệt độ hotspot `J1.1 → F1.1` khi chạy tải **liên tục 10 A trong vỏ kín 45 °C** từ **`~85.9 °C`** xuống còn **`~70–75 °C`**.
  3. **Hành động:** Nếu bạn muốn thêm cửa sổ mở Solder Mask này (và cập nhật lại `Gerber_SmartOutlet_v2_2oz.zip`), chỉ cần nhắn xác nhận; nếu tải thực tế `< 8 A` hoặc vỏ có khe thoáng thì bản `2 oz` hiện tại đã đạt chuẩn an toàn và sẵn sàng đặt mạch ngay.

---

## 5. Kiểm kê trọn bộ hồ sơ sản xuất trong `fab/` (`SHA-256` đã xác thực)

| File trong `hardware/version_2/fab/` | Dung lượng | Mục đích sử dụng | SHA-256 (16 ký tự đầu) |
| --- | ---: | --- | --- |
| [`Gerber_SmartOutlet_v2_2oz.zip`](../fab/Gerber_SmartOutlet_v2_2oz.zip) | `223,574 B` | **Upload lên JLCPCB PCB** — Đủ 15 file (`GTL`, `GBL`, `GTO`, `GBO`, `GTS` *đã có cửa sổ tinning 2.3 mm*, `GBS`, `GTP`, `GKO`, `GDL`, `GDD`, `Drill_PTH/NPTH/Via.DRL`, `FlyingProbeTesting.json`) | `79868d6dda5df494` |
| [`BOM_SmartOutlet_v2_JLCPCB.csv`](../fab/BOM_SmartOutlet_v2_JLCPCB.csv) | `2,130 B` | **Upload lên JLCPCB SMT / Mua linh kiện LCSC** — `29/29` dòng (`78/78` linh kiện), **`0` thiếu mã LCSC** | Đã chuẩn hóa Comment |
| [`BOM_SmartOutlet_v2_EasyEDA.xlsx`](../fab/BOM_SmartOutlet_v2_EasyEDA.xlsx) | `9,324 B` | File BOM gốc Excel xuất trực tiếp từ EasyEDA Pro | `f0956d5cb2c11bcc` |
| [`CPL_SmartOutlet_v2_JLCPCB.csv`](../fab/CPL_SmartOutlet_v2_JLCPCB.csv) | `1,706 B` | **Upload lên JLCPCB SMT** — Chuẩn UTF-8 CSV (`Designator, Mid X, Mid Y, Layer, Rotation`), đủ `78` linh kiện | `f8cdb11cd6d91503` |
| [`CPL_SmartOutlet_v2_EasyEDA.xlsx`](../fab/CPL_SmartOutlet_v2_EasyEDA.xlsx) | `13,778 B` | File Pick & Place gốc Excel xuất trực tiếp từ EasyEDA Pro | `862fb719836ae6de` |
| [`SmartOutlet_v2_3D.step`](../fab/SmartOutlet_v2_3D.step) | `34,390,305 B` | Mô hình lắp ráp **3D STEP (`ISO-10303-21`, Open CASCADE 7.8)** đầy đủ linh kiện cho thiết kế vỏ hộp Gate 9 | `712281a8dc9ca3ba` |
| [`SmartOutlet_v2_gate8_final.epro2`](../fab/SmartOutlet_v2_gate8_final.epro2) | `394,202 B` | File nguồn EasyEDA Pro bản chốt Gate 8 (đồng `2.00 oz`, `0` đảo GND chết, cửa sổ tinning `2.3 mm`, `DRC = 0`, `zipIntegrityVerified: true`) | `b96375dac09823ad` |

---

## 6. Kiểm tra BOM & Mã LCSC (`29/29` dòng — `78` linh kiện, `0` thiếu mã)

Tất cả `29/29` mã LCSC đều đã được truy xuất trực tiếp từ thư viện chính thức LCSC/EasyEDA (`docs/lcsc_resolved.json`). Lưu ý khi đặt lắp ráp (PCBA vs hàn tay):

- **Nhóm SMD dán (`1206` & IC dán — 19 dòng, 57 linh kiện):**
  - Toàn bộ điện trở/tụ/LED đều chuẩn **`1206`** (`C13585` 10µF, `C24497` 100nF, `C132649` 10kΩ, `C137262` 4.7kΩ, `C131398` 1kΩ, `C114944` 330Ω, `C163372` 5.1kΩ, `C114943` 22Ω, `C125086` LED đỏ) — đều là linh kiện phổ thông tồn kho lớn, rất dễ hàn tay tại phòng lab hoặc lắp SMT JLCPCB.
  - IC & bán dẫn dán: `U1` (`C2913202` `ESP32-S3-WROOM-1-N16R8`), `U3` (`C2992570` `AMS1117-3.3`), `U9` (`C84681` `CH340C`), `U2/U4/U5` (`C385058` `CYPC817`), `D_ESD` (`C323793` `USBLC6-2SC6`), `D9` (`C437199` `1N5819`), `Q1..Q3,Q9,Q10` (`C2150` `SS8050`), `Q_LV1/2` (`C3015220` `BSS138`), `TC1` (`C2927038` USB-C 16P), `SW1/SW2` (`C720477`), `J9` (`C18077874` XH2.54-4P SMD).
- **Nhóm cắm lỗ Through-Hole (10 dòng, 21 linh kiện — khuyến nghị tự hàn tay để tiết kiệm phí TH assembly của JLCPCB):**
  - `PS1` (`C917669` `HLK-5M05` 5W), `K1/K2/K3` (`C116963` `G5LE-14-DC5`), `F1` (`C22447836` cầu chì 16A/250V — *lưu ý: chọn đúng cầu chì 10A/250V ống 5×20mm khi lắp thực tế nếu dùng tải 10A*), `RV1` (`C1527439` MOV `14D471K`), `J1..J4` (`C557652` Terminal 3P 5.0mm), `CN1B` (`C430444` Terminal 4P 5.08mm), `D1..D3` (`C85057` `1N4148` DO-35), `J_EXP_SIG/GND/3V3` (`C22465876` Header 1×16P 2.54mm), `J_I2C` (`C2691448` Header 1×4P 2.54mm).
- **Kiểm tra trước khi đặt PCBA:** Nếu dùng dịch vụ **JLCPCB Economic PCBA**, tải lên `Gerber_SmartOutlet_v2_2oz.zip` + `BOM_SmartOutlet_v2_JLCPCB.csv` + `CPL_SmartOutlet_v2_JLCPCB.csv`, kiểm tra lại góc xoay 3D Preview trên web JLCPCB cho các linh kiện có cực (`TC1`, `U1`, `U9`, `U3`, `D_ESD`, `D9`, `U2/U4/U5`, `LED_*`) và xác nhận tồn kho thời điểm đặt.

> **Trạng thái Gate 8:** ✅ **ĐÃ DUYỆT (2026-12-21)** — Chuyển sang **Gate 9 (Đặt mạch JLCPCB, Vỏ hộp 3D & Khung Firmware PlatformIO đồng bộ Pin Map)**.
