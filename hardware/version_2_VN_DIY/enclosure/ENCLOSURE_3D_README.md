# Vỏ Hộp 3D Tham Số — `SmartOutlet_v2_VN_DIY` (Build123d / OpenCASCADE)

Thiết kế vỏ hộp 2 mảnh (**Đế Base** + **Nắp Lid** khớp ngàm rabbet + vách ngăn cách điện AC 220V ↔ SELV) tối ưu cho in 3D **FDM không cần support** bằng vật liệu chịu nhiệt (**PETG / ASA / PC-ABS chống cháy UL94 V-0** — *không dùng PLA vì mềm ở ~60 °C*).

---

## 1. Danh sách file đầu ra (`hardware/version_2_VN_DIY/enclosure/`)

| File | Mục đích | Kích thước ngoài (mm) | Khối lượng PETG ước tính |
| :--- | :--- | :---: | :---: |
| **`SmartOutlet_v2_VN_DIY_Base.stl`** | File in 3D **Đế hộp** (đặt phẳng mặt đáy lên bàn in, **0% support**) | `197.0 × 113.6 × 28.4` | `~123.7 g` (`97.42 cm³`) |
| **`SmartOutlet_v2_VN_DIY_Lid_PrintFlat.stl`** | File in 3D **Nắp hộp** (đã xoay úp sẵn mặt nắp phẳng xuống bàn in, **0% support**) | `197.0 × 113.6 × 28.4` | `~96.1 g` (`75.65 cm³`) |
| **`SmartOutlet_v2_VN_DIY_Base.step`** | B-Rep CAD chuẩn ISO-10303 (chỉnh sửa được trong SolidWorks / Fusion / FreeCAD) | — | — |
| **`SmartOutlet_v2_VN_DIY_Lid.step`** | B-Rep CAD chuẩn ISO-10303 (tư thế lắp ráp) | — | — |
| **`SmartOutlet_v2_VN_DIY_Enclosure_Only.step`** | Cụm lắp ráp 2 mảnh (Đế + Nắp) | `197.0 × 113.6 × 40.6` | `~219.8 g` tổng |
| **`SmartOutlet_v2_VN_DIY_Assembly.step`** | Cụm lắp ráp 3 khối (Đế + Nắp + PCB & bao linh kiện cao) để kiểm tra khe hở | `197.0 × 113.6 × 40.6` | — |
| **`build_enclosure.py`** | Mã nguồn tham số đầy đủ (Build123d 0.12 / OCP 7.9.3) | — | — |
| **`SmartOutlet_v2_VN_DIY_Enclosure_Views.png`** | Ảnh render 4 góc + mặt cắt B-Rep thực tại `Y = 42 mm` & `Y = 89 mm` | — | — |

---

## 2. Kết quả Kiểm định B-Rep & DFM In 3D (`gemcad_check_step`, `process="fdm"`)

- **B-Rep Watertight Validity:** `Base = VALID (0 open shells)`, `Lid = VALID (0 open shells)`.
- **Kiểm tra va chạm Boolean OpenCASCADE:**
  - `Base ∩ Lid` = **`0.000 mm³`** (ngàm rabbet chừa khe trượt `0.25 mm`)
  - `Base ∩ PCB/Linh kiện` = **`0.000 mm³`** (gầm dưới chân hàn TH hở **`6.0 mm`**)
  - `Lid ∩ PCB/Linh kiện` = **`0.000 mm³`** (trần nắp cách đỉnh `HLK-5M05` cao nhất **`4.8 mm`**)
- **FDM Wall Thickness (`min >= 1.20 mm`):**
  - `Base`: `p01 = 1.25 mm`, `p50 = 2.60 mm` (**PASS**)
  - `Lid`: `p01 = 1.30 mm`, `p50 = 2.60 mm` (**PASS**)
- **FDM Overhangs (`<= 5.0%`):**
  - `Base` (`print_up = +Z`): **`0.415%`** (**PASS — không cần support**)
  - `Lid` (`print_up = -Z`, úp phẳng `Lid_PrintFlat.stl`): **`0.326%`** (**PASS — không cần support**)
- **Sharp Slivers / Knife Edges:** `0` lỗi trên cả Đế và Nắp (**PASS**).

---

## 3. Tính năng Kỹ thuật & An toàn Điện tích hợp

1. **Vách ngăn cách điện kép AC 220V ↔ SELV tại `X = 54.0 mm`:**
   - Gờ dưới liền đáy Base (`Z = 2.6..8.1 mm`, hở `0.5 mm` dưới mặt đáy PCB) + vách trên liền nắp Lid (`Z = 12.2..38.0 mm`, hở `2.0 mm` trên mặt trên PCB), dừng tại `Y = 75.5 mm` (cách thân `PS1` `1.85 mm`), ngăn tuyệt đối vùng rơ-le `K1–K3` với khoang điều khiển.
2. **Tháo nắp không cần rút dây:** Mặt phân tách `Z = 26.0 mm` nằm trên toàn bộ 4 terminal AC `J1–J4` (`KF301-3P 5.08mm`), giắc `CN1B` PZEM-004T và cổng `TC1` USB-C (có rãnh lõm ngoài `14.6 × 8.4 mm` để đầu cáp USB-C bọc nhựa cắm kịch chân).
3. **Khe tản nhiệt chuẩn IP2X (rộng `2.2 mm`, chống lọt ngón tay):**
   - 5 khe đối lưu trên nắp ngay vùng `J1–F1` (`AC 10A` hotspot), 4 khe ngay trên `U3 AMS1117-3.3`, kết hợp 4 khe hút gió ở hông phải khoang SELV tạo luồng đối lưu tự nhiên.
4. **Tối ưu sóng Wi-Fi/BLE `ESP32-S3`:** Vùng anten `X = 109..134, Y = 98..105 mm` là nhựa nguyên khối không có ốc kim loại hay gờ cản trong bán kính `> 35 mm`.
5. **Tiện ích vận hành & mở rộng:**
   - 4 lỗ quan sát LED `Ø3.0 mm` đúng tâm `LED_PWR`, `LED_R1`, `LED_R2`, `LED_R3`.
   - 2 lỗ bấm nút `Ø3.0 mm` đúng tâm `SW1 (RST)` & `SW2 (BOOT)`.
   - Khe thoát dây ribbon/Dupont bên hông phải nắp (`42 × 6 mm`) phục vụ cắm mở rộng `J_EXP (3×16P)` và `J_I2C (1×4P)`.

---

## 4. Vít, Insert & Thông số Slicer khuyến nghị

- **Phần cứng lắp ráp:**
  - `4 ×` Ốc **`M3 × 6 mm`** (bắt cố định PCB vào 4 trụ standoff `Ø2.8 mm` tự taro trên Đế).
  - `4 ×` **Insert đồng ren nhiệt `M3 × 5 mm` (OD 4.2–4.5 mm)** ép vào 4 tai góc trên Đế (`Ø4.0 mm × sâu 9 mm`).
  - `4 ×` Ốc đầu trụ **`M3 × 18 mm` hoặc `M3 × 20 mm`** (bắt từ 4 lỗ counterbore trên Nắp xuống 4 insert ở Đế).
- **Thông số in 3D FDM (PrusaSlicer / Bambu Studio / OrcaSlicer / Cura):**
  - **Vật liệu:** `PETG` / `ASA` / `PC-ABS (FR V-0)` *(khuyến nghị `ASA` hoặc `PC-ABS` nếu chạy tải 10A liên tục)*.
  - **Đầu phun:** `0.4 mm` | **Layer height:** `0.20 mm` | **Walls/Perimeters:** `4` | **Infill:** `25% Gyroid`.
  - **Supports:** **OFF (Tắt hoàn toàn)** cho cả `Base.stl` và `Lid_PrintFlat.stl`.
