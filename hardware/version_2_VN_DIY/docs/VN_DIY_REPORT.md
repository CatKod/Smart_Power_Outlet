# Báo Cáo Thiết Kế & Kiểm Định — SmartOutlet_v2_VN_DIY (100% Hàn Tay Việt Nam)

> **Lưu ý:** Phiên bản `SmartOutlet_v2_VN_DIY` được nhân bản độc lập tại `hardware/version_2_VN_DIY/` — **không chỉnh sửa hay ghi đè** bản chốt `SmartOutlet_v2` tại `hardware/version_2/`.

---

## 1. Tóm Tắt Các Linh Kiện Đã Thay Thế / Điều Chỉnh (77 linh kiện hàn tay)

| Designator | Bản gốc (`SmartOutlet_v2`) | Bản `VN_DIY` đã chốt | Lý do & Kiểm tra vật lý |
| :--- | :--- | :--- | :--- |
| **`U2, U4, U5`** | `CYPC817` (SOP-4 SMD) | **`PC817C` (DIP-4 TH, P2.54, LS7.62mm)** | Sẵn hàng mọi shop VN (`3.078–3.500 đ`), cách ly 5 kVrms, dễ hàn tay; đặt tại `X = 85.0 mm`. |
| **`D_ESD`** | `USBLC6-2SC6` (SOT-23-6) | **Bỏ / DNP (đã xóa khỏi mạch & PCB)** | Hiếm ở shop lẻ VN & khó hàn SOT-23-6; `USB_DP`/`USB_DN` đi thẳng `TC1 → R8/R11 (22 Ω) → CH340C`. |
| **`F1`** | `SCT520PT16A250V` (hàn chết 16A) | **Đế cầu chì `BLX-A` 5×20mm (P22.5mm) + Ruột `10A/250V`** | Dễ thay ruột cầu chì; **bắt buộc lắp ruột 10A/250V** cho đúng ngưỡng mạch & relay `G5LE-14`. |
| **`J1–J4`** | `XY301V-A-5.0-3P` (5.0 mm) | **`KF301-3P 5.08mm`** (footprint `DB128H-5.08-3P`) | Khớp đúng pitch **5.08 mm** bán phổ biến tại VN; clearance L↔N đạt **5.08 mm tâm / >3.0 mm mép đồng**. |
| **`Q1–Q3, Q9, Q10`** | `SS8050` (SOT-23-3) | **`S8050` (TO-92 TH, P1.27mm, chân 1=E, 2=B, 3=C)** | Đủ chỗ rộng rãi; `Q1–Q3` đặt tại `X = 67.0 mm` (cách ranh giới HV `X = 54 mm` tới **13.0 mm**). |
| **`Q_LV1, Q_LV2`** | `BSS138` (SOT-23-3) | **`2N7000` (TO-92 TH, P1.27mm, chân 1=S, 2=G, 3=D)** | Đủ chỗ (`10.5 mm` pitch) + **sửa chuẩn mạch chuyển mức** (tách chân `Gate → +3V3` khỏi `Source`). |
| **Giữ nguyên** | `U1` (`ESP32-S3-WROOM-1-N16R8`), toàn bộ `R/C/LED 1206`, `PS1` (`HLK-5M05`), `K1–K3` (`G5LE-14-DC5`), `U3` (`AMS1117-3.3`), `U9` (`CH340C`), `D9` (`1N5819/SS14`), `D1–D3` (`1N4148`), `RV1` (`MOV 14D471K`), `CN1B`, `J_EXP`, `J_I2C`, `SW1/SW2`, `TC1`, `J9` | **Giữ nguyên 100%** | Đồng bộ hoàn toàn Firmware `Smart_power_outlet_PIO_v2`. |

---

## 2. Kết Quả Kiểm Định Toàn Quy Trình (ERC → DRC → Creepage → KiPI FEM 2 oz)

| Hạng mục kiểm định | Kết quả `SmartOutlet_v2_VN_DIY` | So sánh với `SmartOutlet_v2` gốc | Trạng thái |
| :--- | :--- | :--- | :---: |
| **Schematic ERC & Netlist** | **0 errors**, **77/77 linh kiện**, **0 single-pin nets**, `D_ESD` đã bỏ sạch | 0 errors (78 linh kiện) | **PASS** |
| **Native EasyEDA Pro DRC** | **0 Violations (`PASSED: True`)** sau Save → Reload | 0 Violations | **PASS** |
| **Native Stackup (`.epcb2`/`.epro2`)** | **2.00 oz (`0.070 mm` = `2.756 mil`)** cả Top & Bottom, FR-4 `1.440 mm` | 2.00 oz (`0.070 mm`) | **PASS** |
| **Đảo đồng chết GND (KiPI FEM)** | **0 đảo đồng chết** (`warnings: []` trên cả SELV & HV) | 0 đảo đồng chết | **PASS** |
| **Top Solder Mask tinning (`J1.1→F1.1`)** | Mở **`2.30 mm`** (`%ADD10C,2.3*%` xác nhận trong `.GTS`), giữ cầu mask tại `X < 14 mm` | Mở `2.30 mm` | **PASS** |
| **Cách ly HV ↔ SELV / L ↔ N** | HV↔SELV ngoài relay = **12.33 mm** (`>= 6.0 mm`); L↔N = **5.08 mm** tâm (`>= 3.0 mm` mép) | 12.33 mm / 5.00 mm | **PASS** |
| **KiPI SELV DC IR Drop (2 oz)** | `ESP32-S3` @ 250 mA: `3.290 V` (`10.28 mV` / `0.31%`); `K1–K3`: `7.1–12.5 mV` (**8/8 PASS**) | `6.03 mV` (PASS) | **PASS** |
| **KiPI AC 220V 10 A Worst-Case K3 (2 oz)** | **`65.21 °C`** (`+40.21 °C` @ 25 °C; sụt áp `630.3 mV` / `0.286%`) | `65.86 °C` (**mát hơn 0.65 °C!**) | **PASS** |

---

## 3. Bộ File Xuất Sẵn Sàng Đặt Mạch & Mua Linh Kiện (`hardware/version_2_VN_DIY/fab/`)

1. **`Gerber_SmartOutlet_v2_VN_DIY_2oz.zip`** (`235.5 KB`, 15 file chuẩn JLCPCB — đã xác nhận đủ lớp đồng, khoan PTH/NPTH/Via và khẩu độ mở Top Solder Mask `2.3 mm` `%ADD10C,2.3*%`).
2. **`SmartOutlet_v2_VN_DIY_final.epro2`** (`399.6 KB`, bản lưu trữ gốc EasyEDA Pro 2 oz).
3. **`BOM_VN_DIY.csv`** & **`BOM_VN_DIY_with_links.csv`** (đủ 29 dòng tương ứng 77 linh kiện hàn thực tế + link deep-link + đơn giá VNĐ; đã cập nhật đồng bộ trực tiếp vào tab `BOM_VN_DIY` trên Google Sheet).

---

## 4. Thông Số Bắt Buộc Khi Đặt PCB Trần Trên JLCPCB

- **File upload:** `Gerber_SmartOutlet_v2_VN_DIY_2oz.zip`
- **PCB Assembly (PCBA):** **TẮT (OFF)** — chỉ đặt **PCB trần**.
- **Layers:** `2` | **Dimensions:** `170 × 105 mm` | **Thickness:** `1.6 mm`
- **Outer Copper Weight:** **BẮT BUỘC CHỌN `2 oz`** (không để mặc định `1 oz`!)
- **Surface Finish:** `HASL (with lead)` hoặc `LeadFree HASL` (HASL có chì giúp tự hàn tay `ESP32-S3`, `CH340C`, `TC1` và đắp thiếc `J1.1→F1.1` dễ bám thiếc hơn rất nhiều).

---

## 5. Dự Toán Chi Phí Linh Kiện Tại Việt Nam & Lưu Ý Hàn Tay

- **Tổng chi phí theo đơn giá lẻ 1 bộ (77 linh kiện):** **`445.219 VNĐ`** (chưa gồm phí ship & PCB trần JLCPCB).
  - Các linh kiện chính chiếm ~87% chi phí: `ESP32-S3-WROOM-1-N16R8` (`172.000 đ`), `3 × Relay G5LE-14-5VDC` (`105.000 đ`), `HLK-5M05` (`80.940 đ`), `CH340C` (`14.820 đ`).
  - *Chi phí thực tế khi thanh toán* (tính thêm quy cách bán theo gói 5c/10c/50c ở Banlinhkien và số lượng mua tối thiểu vài chục con R/C ở Thegioiic + 2–3 đơn ship): dự kiến khoảng **`490.000 – 540.000 VNĐ`** cho cả bộ (và dư linh kiện dự phòng cho 2–3 mạch sau).

### Lưu ý quan trọng khi tự hàn tay 100%
1. **Thứ tự hàn tối ưu (từ thấp đến cao):**
   - Bước 1: Hàn linh kiện dán SMD trước (`TC1 USB-C` → `U1 ESP32-S3` → `U9 CH340C` → `U3 AMS1117-3.3` → `D9 SS14` → `R/C/LED 1206` → `SW1/SW2` → `J9`).
   - Bước 2: Hàn linh kiện cắm lỗ thấp (`D1–D3`, `PC817 DIP-4`, `S8050`, `2N7000`, `J_EXP`, `J_I2C`).
   - Bước 3: Hàn khối công suất cao (`F1 BLX-A`, `RV1`, `J1–J4`, `CN1B`, `K1–K3`, `PS1 HLK-5M05`).
2. **Đắp thiếc (tinning) đường `J1.1 → F1.1`:** Phần đồng hở rộng `2.3 mm` (Top Layer) cần phủ đều một lớp thiếc dày `~0.5–1.0 mm` (hoặc ốp thêm 1 sợi dây đồng trần Ø1.0 mm chạy dọc theo cửa sổ mở mask) để tăng biên nhiệt tải 10 A liên tục trong vỏ kín. **Tuyệt đối không để thiếc lem sang vùng `X < 14 mm` giữa `J1.1 ↔ J1.2`!**
3. **Đúng thứ tự chân TO-92:**
   - **`S8050` (TO-92):** Nhìn mặt phẳng in chữ, từ trái sang phải là **1=E, 2=B, 3=C** — khớp đúng chiều vát mặt phẳng in trên silkscreen PCB (`Q1–Q3, Q9, Q10`).
   - **`2N7000` (TO-92):** Nhìn mặt phẳng in chữ, từ trái sang phải là **1=S, 2=G, 3=D** — khớp đúng chiều vát silkscreen (`Q_LV1, Q_LV2`).
4. **Cầu chì `F1`:** Lắp đúng ruột **10A / 250V (5×20mm)** (không dùng 16A). Lưu ý một số đế `BLX-A` vỏ nhựa loại rẻ chỉ ghi `6.3A/250V` — nếu dự định chạy tải liên tục `8–10A` nhiều giờ, ưu tiên chọn **đế kẹp cầu chì 5×20mm định mức 10A/250V** cùng khoảng chân `22.5 mm` hoặc hàn chân cầu chì có ống co nhiệt cách điện.
5. **Hàn `TC1` (USB-C 16P) & `U1` (`ESP32-S3`):** Dùng nhiều nhựa thông/flux dạng gel + mũi hàn dao/mũi vát kéo chì (`drag soldering`) rồi soi kính lúp kiểm tra không chạm chập `VBUS ↔ D+/D- ↔ GND` trước khi cấp nguồn. Nếu gặp khó khăn với `TC1`, có thể bỏ trống `TC1` và nạp code bình thường qua header **`J9` (UART0)** bằng mạch USB-UART rời (`CP2102`/`CH340`).
6. **Kiểm tra nguội trước khi cắm 220 VAC:** Đo thông mạch `VBUS/5V/+3V3 ↔ GND` và đo cách điện `HV_L/HV_N ↔ GND/+5V/+3V3` (phải `OL` / vô cực) bằng đồng hồ vạn năng trước khi đóng điện 220V lần đầu!
