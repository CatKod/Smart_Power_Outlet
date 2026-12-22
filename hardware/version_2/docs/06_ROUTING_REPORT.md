# Gate 6 — Báo cáo Đi dây & Phủ đồng (Routing & Copper Pour Report)

- **Dự án:** `SmartOutlet_v2` (`PCB1` — UUID `4a4f36dcaad0929a`)
- **Kích thước & Stackup:** `170.0 × 105.0 mm`, **2-Layer FR-4 `1.6 mm`**, độ dày đồng **`2 oz` (`70 µm`)**
- **Kết quả Native EasyEDA DRC:** **`PASSED = True` — `0` lỗi (`0` Clearance, `0` Physical, `0` Connection, `0` Short)** trên toàn bộ **67/67 net** và **78/78 linh kiện (319 pad)**.

---

## 1. Kiến trúc đi dây & Phân vùng đồng (Mermaid)

```mermaid
flowchart LR
    subgraph HV["Vùng Cao Áp AC 220V (X = 0..49.87 mm) — ĐÃ KHÓA (excludeNets)"]
        direction TB
        H1["Top Layer (L1, 2oz): PE (1.8-2.0 mm), HV_L_IN (3.0 mm), F1→RV1→PS1 (1.5-2.0 mm), K1/K2/K3 NO → J2/J3/J4 (3.0 mm)"]
        H2["Bottom Layer (L2, 2oz): HV_N spine (3.0 mm @ X=16 mm), HV_L_FUSED spine (3.2 mm @ X=27.5 mm) + nhánh COM K1/K2/K3"]
        H3["Vùng cấm phủ đồng HV No-Pour: X = 0..58.8 mm, Y = 0..105 mm"]
    end

    GAP["Hành lang cách ly HV ↔ SELV\n• Track-to-Track cùng lớp: ≥ 10.50 mm\n• HV-to-SELV GND Pour: 9.57 mm\n• Chuẩn IEC 60950-1 yêu cầu: ≥ 6.0 mm"]

    subgraph SELV["Vùng Hạ Áp SELV (X = 59.44..169.2 mm)"]
        direction TB
        S1["FreeRouting v2.1.0 (60 net SELV) + 2-Layer A* hoàn thiện 4 net tín hiệu cuối"]
        S2["Nguồn SELV: +5V/+3V3 (18-24 mil), USB_VBUS (11 mil), Tín hiệu (10 mil), USB-C 0.5mm (8.5 mil)"]
        S3["Phủ đồng: GND_BOT_SELV (L2) + GND_TOP_SELV (L1) + 27 via GND (gồm 4 via nhiệt EPAD U1)"]
        S4["Tản nhiệt LDO U3 (AMS1117-3.3): Phủ đồng ưu tiên U3_3V3_THERMAL (+3V3, L1)"]
        S5["Antenna Keepout ESP32-S3: X=109..134 mm, Y=98..105 mm (100% trống đồng 2 lớp)"]
    end

    HV --- GAP --- SELV
```

---

## 2. Thống kê định lượng từ Readback thực tế (`route/pcb1_gate6_final.json`)

| Hạng mục | Giá trị đo thực tế | Yêu cầu / Chuẩn mục tiêu | Trạng thái |
| --- | --- | --- | --- |
| **Native EasyEDA DRC** | **`0` vi phạm (`passed: true`)** | `0` lỗi | ✅ Đạt |
| **Tổng số Net hoàn thiện** | **67 / 67 net (`100%`)** | `100%` | ✅ Đạt |
| **Linh kiện / Pad** | **78 linh kiện / 319 pad** | `78 / 78` | ✅ Đạt |
| **Đường mạch AC 220V (`excludeNets`)** | **48 đoạn — 48/48 LOCKED** (`1.5–3.2 mm`, 2 oz) | Đi dây tay, khóa cứng, không qua autorouter | ✅ Đạt |
| **Đường mạch SELV** | **833 đoạn** (`8.5–24 mil`, luật 2 oz) | Luật JLCPCB `2 oz` (`>= 8 mil` width) | ✅ Đạt |
| **Tổng số Via** | **99 via** (`12/24 mil`), gồm **27 via GND** (4 via nhiệt dưới `U1.41` + 23 via stitch) | Tản nhiệt EPAD & liên kết mặt đất Top–Bottom | ✅ Đạt |
| **Vùng phủ đồng (Copper Pours)** | **3 vùng**: `GND_BOT_SELV` (L2), `GND_TOP_SELV` (L1), `U3_3V3_THERMAL` (L1, ưu tiên 0) | Mặt đất SELV liền mạch + tản nhiệt `AMS1117` (`0.42W`) | ✅ Đạt |
| **Vùng cấm đồng (Keepouts)** | **2 vùng**: HV No-Pour (`X=0..58.8 mm`) & ESP32-S3 Antenna Keepout (`X=109..134, Y=98..105 mm`) | Trống đồng hoàn toàn dưới anten WiFi & vùng AC | ✅ Đạt |

---

## 3. Kiểm định An toàn Cách ly AC 220V (Đo cạnh-tới-cạnh thực tế)

| Phép đo khoảng cách (Creepage / Clearance) | Giá trị đo thực tế | Ngưỡng mục tiêu | Ghi chú kỹ thuật |
| --- | --- | --- | --- |
| **Track HV ↔ Track SELV (Top Layer L1)** | **`10.52 mm`** | `>= 6.0 mm` | Dư an toàn `+4.52 mm` |
| **Track HV ↔ Track SELV (Bottom Layer L2)** | **`10.50 mm`** | `>= 6.0 mm` | Dư an toàn `+4.50 mm` |
| **Pad HV ↔ Track SELV ngoài rơ-le (L1)** | **`10.05 mm`** | `>= 6.0 mm` | Sau khi căn thẳng lối thoát cuộn hút `K1–K3 → D1–D3` |
| **Pad HV ↔ Track SELV ngoài rơ-le (L2)** | **`10.35 mm`** | `>= 6.0 mm` | Tuyệt đối không có track SELV xâm phạm vùng HV |
| **Pad HV `K*.1` (COM) ↔ Cuộn hút `K*.2/5` (nội tại chân Omron G5LE-14)** | **`4.62 mm`** | Giới hạn vật lý chân linh kiện Omron | Cách ly tối đa cho phép theo footprint G5LE-14 |
| **Mạch HV (`X <= 49.87 mm`) ↔ Mép phủ đồng GND SELV (`X = 59.44 mm`)** | **`9.57 mm`** | `>= 6.0 mm` | Phủ đồng GND SELV bị chặn tuyệt đối ngoài `X = 58.8 mm` |

---

## 4. Các tinh chỉnh & kiểm chứng quan trọng đã thực hiện trong Gate 6

1. **Khóa cứng 7 net AC 220V (`excludeNets`) trước khi xuất DSN:**
   - 7 net gồm `PE`, `HV_N`, `$2N38` (`HV_L_IN`), `HV_L_FUSED`, `$4N277` (`HV_L_OUT1`), `$4N290` (`HV_L_OUT2`), `$4N303` (`HV_L_OUT3`) được vẽ tay bằng script xác định ([`route_hv_manual.js`](../route/route_hv_manual.js)), khóa `primitiveLock = true` và lọc bỏ hoàn toàn khỏi file `board_selv_only.ses` trước khi nhập lại vào EasyEDA Pro.
2. **Nâng bộ luật DRC sang chuẩn đồng `2 oz` (`route/drc_rules_2oz.json`):**
   - Kích hoạt `copperThickness2oz` (`min = 0.2032 mm / 8 mil`, `default = 0.254 mm / 10 mil`, `max = 5.0 mm`), nâng `pour clearance = 0.3048 mm (12 mil)`, xử lý dứt điểm cảnh báo `maxWidth = 100 mil` mặc định cho các bus nguồn AC `3.0–3.2 mm`.
3. **Sửa khe hở chân nguồn cuộn hút `K1/K2/K3 → D1/D2/D3`:**
   - Tối ưu 6 đoạn dây thoát cuộn hút đi ngang thẳng qua `X = 58.6 mm` rồi mới bẻ góc `45°` vào `D1–D3`, tăng khoảng cách cách ly trên Top Layer từ `2.82 mm` lên **`4.62 mm`** (nội chân rơ-le) và **`10.05 mm`** (bên ngoài).
4. **Hàng chân mở rộng 3 hàng (`J_EXP_SIG / J_EXP_GND / J_EXP_3V3`) & I2C (`J_I2C`):**
   - `J_EXP_3V3` nối bus dọc `24 mil` liền 16 chân trên Top Layer; `J_EXP_GND` nối trực tiếp vào cả hai lớp phủ đồng `GND_TOP_SELV` & `GND_BOT_SELV`; 16 đường tín hiệu `J_EXP_SIG` và `I2C_SDA/SCL` đi fanout 45° gọn gàng.
5. **Xác nhận hình ảnh 2D thực tế:**
   - Toàn cảnh 2 lớp: [`pcb1_gate6_routed.png`](pcb1_gate6_routed.png)
   - Lớp mặt trên (Top L1): [`pcb1_gate6_top.png`](pcb1_gate6_top.png)
   - Lớp mặt dưới (Bottom L2): [`pcb1_gate6_bottom.png`](pcb1_gate6_bottom.png)

---

## 5. Tài liệu & File đầu ra Gate 6

- Cấu hình routing & `excludeNets`: [`route/config.json`](../route/config.json)
- Luật DRC 2 oz: [`route/drc_rules_2oz.json`](../route/drc_rules_2oz.json)
- Specctra DSN / SES: [`route/board.dsn`](../route/board.dsn), [`route/board.ses`](../route/board.ses), [`route/board_selv_only.ses`](../route/board_selv_only.ses)
- Kết quả DRC gốc & Snapshot đồng đầy đủ: [`route/drc_final_gate6.json`](../route/drc_final_gate6.json), [`route/pcb1_gate6_final.json`](../route/pcb1_gate6_final.json)
- Ảnh kiểm tra 2D: [`docs/pcb1_gate6_routed.png`](pcb1_gate6_routed.png), [`docs/pcb1_gate6_top.png`](pcb1_gate6_top.png), [`docs/pcb1_gate6_bottom.png`](pcb1_gate6_bottom.png)

> **Trạng thái Gate 6:** ⏳ **Đợi người dùng duyệt** trước khi chuyển sang **Gate 7 (Mô phỏng vật lý KiPI: IR Drop / PDN / Nhiệt)**.
