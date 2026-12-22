# Gate 9 — Đặc tả Cơ khí Vỏ hộp 3D (`SmartOutlet_v2`)

- **Nguồn dữ liệu 3D chuẩn:** [`fab/SmartOutlet_v2_3D.step`](../fab/SmartOutlet_v2_3D.step) (`34.39 MB`, `ISO-10303-21`, Open CASCADE 7.8) & tọa độ trích xuất chính xác từ PCB [`mechanical/pcb_mechanical_coords.json`](pcb_mechanical_coords.json).
- **Hệ tọa độ:** Đơn vị **`mm`**, gốc `(0, 0)` tại góc **dưới–trái** bo mạch, trục `+X` sang phải (`0 → 170.0 mm`), trục `+Y` lên trên (`0 → 105.0 mm`), trục `+Z` vuông góc hướng lên mặt Top (`Z = 0` tại mặt dưới PCB, mặt trên PCB ở `Z = +1.60 mm`).

---

## 1. Sơ đồ phân vùng cơ khí & ranh giới vỏ hộp (Mermaid)

```mermaid
flowchart LR
    subgraph LEFT["Mặt Trái (X = 0 mm) — AC 220V"]
        J1["J1 AC IN (Y=86.0)"]
        J2["J2 CH1 OUT (Y=64.0)"]
        J3["J3 CH2 OUT (Y=42.0)"]
        J4["J4 CH3 OUT (Y=20.0)"]
    end

    subgraph RIB["Vách ngăn cách điện bên trong vỏ (X = 54.0 mm)"]
        BAR["Gờ nhựa ABS/PC-V0 dày 2.0 mm\nChạy từ nắp xuống gần PCB (hở 1 mm)\nNgăn tuyệt đối khoang HV ↔ SELV"]
    end

    subgraph RIGHT["Khoang Hạ Áp SELV (X = 59.4..170.0 mm)"]
        ANT["Mép trên Y=105 mm (X=109..134)\nANTENNA ESP32-S3 — NHỰA 100%, KHÔNG KIM LOẠI"]
        BOT["Mép dưới Y=0 mm\nCN1B PZEM (X=112.0) | TC1 USB-C (X=136.0)"]
        EXT["Mặt phải bên trong\nJ_I2C (154,91) | J_EXP 3x16 (154..159, 25..65)"]
    end

    LEFT --- RIB --- RIGHT
```

---

## 2. Kích thước tổng thể Bo mạch & Trụ bắt vít `M3`

| Hạng mục | Thông số chính xác (mm) | Yêu cầu thiết kế vỏ hộp 3D |
| --- | --- | --- |
| **Kích thước PCB** | **`170.00 × 105.00 mm`**, dày **`1.60 mm`**, bo góc **`R = 3.00 mm`** | Lòng trong vỏ tối thiểu `172.0 × 107.0 mm` (khe hở lắp ráp `1.0 mm` mỗi phía) |
| **4 lỗ bắt vít `M3` (NPTH `Ø3.2 mm`)** | `H1 (5.5, 5.5)` · `H2 (164.5, 5.5)` · `H3 (5.5, 99.5)` · `H4 (164.5, 99.5)` | 4 trụ standoff cao `5.0–6.0 mm` (chừa khe hở chân hàn TH mặt dưới `>= 3.5 mm`), đường kính ngoài trụ `Ø6.0 mm`, dùng ốc `M3` hoặc insert đồng `M3×4` |
| **Chiều cao khoang trên (`+Z` từ mặt Top PCB)** | **`>= 28.0 mm`** (để chứa `PS1 HLK-5M05` cao `~23.0 mm` + khe thoáng `5 mm`) | Tổng chiều cao ngoài vỏ khuyến nghị: `38–40 mm` (`2.5 mm` đáy + `5.5 mm` standoff + `1.6 mm` PCB + `27 mm` khoang trên + `2.5 mm` nắp) |
| **Vật liệu in 3D / đúc vỏ khuyến nghị** | **PC-ABS chống cháy (`UL94 V-0`)** hoặc **PETG / ASA** *(tránh PLA vì chịu nhiệt kém dưới `60 °C`!)* | Hotspot `J1–F1` đạt `65.9 °C` (`25 °C` amb) / `~75 °C` (vỏ kín, đã tráng thiếc) → bắt buộc vật liệu chịu nhiệt `>= 85–100 °C` |

---

## 3. Bảng tọa độ chính xác cho các Cửa cắt (Cutouts) & Linh kiện cao

| Linh kiện | Chức năng | Tâm `(X, Y)` (mm) | Vùng chiếm chỗ `X × Y` (mm) | Chiều cao dự kiến (mm) | Ghi chú cửa cắt vỏ hộp |
| --- | --- | :---: | :---: | :---: | --- |
| **`J1`** | Terminal AC 220V IN (`L/N/PE`) | `(9.22, 85.98)` | `X: 5.25..13.19`, `Y: 78.31..93.65` | `~13.5` | Cửa luồn dây / bắt vít mặt trái `Y = 77.5..94.5 mm` |
| **`J2`** | Terminal AC CH1 OUT | `(9.22, 63.98)` | `X: 5.25..13.19`, `Y: 56.31..71.65` | `~13.5` | Cửa luồn dây mặt trái `Y = 55.5..72.5 mm` |
| **`J3`** | Terminal AC CH2 OUT | `(9.22, 41.98)` | `X: 5.25..13.19`, `Y: 34.31..49.65` | `~13.5` | Cửa luồn dây mặt trái `Y = 33.5..50.5 mm` |
| **`J4`** | Terminal AC CH3 OUT | `(9.22, 19.98)` | `X: 5.25..13.19`, `Y: 12.31..27.65` | `~13.5` | Cửa luồn dây mặt trái `Y = 11.5..28.5 mm` |
| **`TC1`** | Cổng **USB-C** nạp/debug | `(136.00, 4.45)` | `X: 131.07..140.93`, `Y: 0.28..8.63` | `~3.2` | **Cửa cắt mặt dưới (`Y = 0`):** `X = 130.0..142.0 mm`, `Z_top = +0.0..+6.5 mm` (đủ rộng cho đầu nhựa cáp USB-C) |
| **`CN1B`** | Terminal 4P **PZEM-004T** | `(111.97, 6.54)` | `X: 101.65..122.29`, `Y: 2.06..11.03` | `~14.0` | Cửa mặt dưới (`Y = 0`) hoặc khe luồn dây 4 lõi PZEM: `X = 100.5..123.5 mm` |
| **`PS1`** | Nguồn AC-DC `HLK-5M05` (5W) | `(53.48, 89.02)` | `X: 34.31..72.65`, `Y: 77.35..100.69` | **`~23.0`** | **Linh kiện cao nhất bo!** Chừa khoảng hở trên nắp `>= 4 mm` |
| **`K1 / K2 / K3`** | 3× Rơ-le Omron `G5LE-14` | `(39.85, 64/42/20)` | `X: 28.39..51.32`, `Y: 11.6..72.4` | `~19.0` | Toàn bộ nằm bên trái vách ngăn cách điện `X = 54.0 mm` |
| **`F1`** | Cầu chì **`10A/250V` (`5×20 mm`)** | `(20.97, 82.00)` | `X: 18.21..23.73`, `Y: 68.90..95.10` | `~12.0` | Khuyến nghị có nắp mở/khe thoáng phía trên `X=14..28, Y=68..96 mm` |
| **`U1`** | `ESP32-S3-WROOM-1-N16R8` | `(121.00, 91.44)` | `X: 111.50..130.50`, `Y: 78.36..104.52` | `~3.3` | **Vùng anten `X=109..134, Y=98..105 mm`: TUYỆT ĐỐI KHÔNG ĐẶT ỐC KIM LOẠI / TẤM CHẮN KIM LOẠI!** |
| **`SW1 / SW2`** | Nút `RST` / `BOOT` | `(128.0, 70.5)` / `(111.0, 70.5)` | `5.6 × 3.2 mm` | `~2.5` | Có thể làm 2 lỗ chọc que tăm `Ø2.5 mm` trên nắp hoặc nút nhấn nhựa gắn nắp |
| **`LED_PWR / R1–R3`** | LED báo nguồn & 3 kênh rơ-le | `(99.3, 90.0)` & `(74.3, 70/48/26)` | SMD `1206` | `~1.1` | 4 lỗ `Ø2.5 mm` trên nắp (có thể lắp ống dẫn sáng acrylic) |
| **`J_I2C`** | Header I2C mở rộng `1×4P` | `(154.00, 91.00)` | `X: 148.79..159.21`, `Y: 89.60..92.40` | `~8.5` | Nắp mở/khe luồn dây mở rộng phía phải (cách xa hoàn toàn vùng HV) |
| **`J_EXP` (3×16P)** | Hàng chân GPIO mở rộng `3×16P` | `(156.54, 45.00)` | `X: 152.62..160.46`, `Y: 24.55..65.45` | `~8.5` | Để nắp tháo nhanh (service hatch) phía trên vùng SELV khi cần cắm module mở rộng |

---

## 4. Yêu cầu An toàn Điện & Tản nhiệt cho Vỏ hộp

1. **Vách ngăn cách điện nội bộ (`X = 54.0 mm`):** Dựng gờ nhựa liền nắp hộp chạy dọc tại `X = 54.0 mm` (từ `Y = 0` đến `Y = 76 mm`, tránh đè vào thân `PS1` bắt đầu từ `Y = 77.35 mm`) để tăng đường rò không khí giữa khoang rơ-le AC 220V và khoang mạch điều khiển SELV.
2. **Khe tản nhiệt (Ventilation Louvers):** Đặt khe gió dạng nan chéo (chống lọt ngón tay theo chuẩn IP2X, khe `<= 2.5 mm`) tại 2 vùng:
   - Trên nắp vùng `J1–F1` (`X = 10..32 mm, Y = 68..96 mm`) để thoát nhiệt tuyến AC `10 A`.
   - Trên nắp vùng `U3` (`AMS1117-3.3`, `X = 82..98 mm, Y = 84..98 mm`) để đối lưu tự nhiên cho LDO (`0.56 W`).
3. **Kẹp giữ dây AC (Strain Relief):** Bổ sung thanh kẹp giữ dây AC đầu vào/ra ngay mép trái vỏ hộp để lực kéo dây điện không tác động trực tiếp lên mối hàn terminal `J1–J4`.
