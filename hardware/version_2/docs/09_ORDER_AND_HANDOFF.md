# Gate 9 — Hướng dẫn Đặt mạch JLCPCB, Bring-Up Firmware & Bàn giao Vỏ 3D

Dự án **`SmartOutlet_v2`** đã hoàn tất toàn bộ chuỗi kiểm định thiết kế (Gate 0 → Gate 8, `ERC = 0`, `SPICE 4/4 PASS`, `DRC = 0`, `KiPI FEM PASS`, `0` đảo đồng chết). Tài liệu này tổng hợp 3 hạng mục triển khai của **Gate 9**.

---

## 1. Checklist Đặt mạch nhanh trên JLCPCB (`5 bước`)

1. **Tải lên Gerber:** Upload file [`fab/Gerber_SmartOutlet_v2_2oz.zip`](../fab/Gerber_SmartOutlet_v2_2oz.zip) lên [jlcpcb.com](https://jlcpcb.com/).
2. **CHỌN TAY THÔNG SỐ BẮT BUỘC trên form web JLCPCB:**
   - `Layers`: **`2`** | `Dimensions`: **`170 × 105 mm`** | `PCB Thickness`: **`1.6 mm`**
   - 🔴 **`Outer Copper Weight`: BẮT BUỘC CHỌN `2 oz`** *(không để mặc định `1 oz`!)*
   - `Surface Finish`: `LeadFree HASL` (hoặc `ENIG`) | `Solder Mask`: `Green` | `Silkscreen`: `White`
   - Kiểm tra **Gerber Viewer** trên web JLCPCB: xác nhận thấy rõ dải mở mặt nạ hàn (tinning `2.3 mm`) trên 2 đoạn chéo & dọc của đường `J1.1 → F1.1`, và **vẫn còn nguyên cầu xanh solder mask giữa chân `J1.1 ↔ J1.2`**.
3. **Nếu đặt lắp ráp SMT (PCBA):**
   - Upload [`fab/BOM_SmartOutlet_v2_JLCPCB.csv`](../fab/BOM_SmartOutlet_v2_JLCPCB.csv) + [`fab/CPL_SmartOutlet_v2_JLCPCB.csv`](../fab/CPL_SmartOutlet_v2_JLCPCB.csv).
   - Bỏ chọn lắp máy các linh kiện cắm lỗ Through-Hole lớn (`PS1`, `K1–K3`, `F1`, `RV1`, `J1–J4`, `CN1B`, `J_EXP`, `J_I2C`) để tự hàn tay tiết kiệm phí.
   - **SOI KỸ 3D PREVIEW trên web JLCPCB** góc xoay và chiều chân 1 của toàn bộ linh kiện có cực: `TC1` (USB-C), `U1` (`ESP32-S3`), `U9` (`CH340C`), `U3` (`AMS1117-3.3`), `D_ESD` (`USBLC6-2SC6`), `D9` (`1N5819`), `U2/U4/U5` (`PC817`), `LED_PWR / LED_R1..3`.
4. **Lắp ráp tay bắt buộc khi nhận mạch:**
   - 🔴 **Cầu chì `F1`:** Bắt buộc lắp cầu chì **`10A / 250V` ống `5×20 mm`** (thay cho mã `16A` `C22447836` trong BOM vốn chỉ giữ footprint).
   - **Tráng thiếc (Tinning):** Tráng thêm lớp thiếc dày (`Sn99.3/Cu0.7`) lên dải mở solder mask `2.3 mm` trên đoạn `J1.1 → F1.1` để tăng biên độ chịu nhiệt cho vỏ kín.
5. **Quy trình cấp nguồn kiểm tra lần đầu (Bring-Up an toàn):**
   - **Bước A (CHƯA CẤP AC 220V!):** Cắm cáp **USB-C (`TC1`)** vào máy tính → đo kiểm `+5V ≈ 4.7V` (qua diode `D9`), `+3V3 = 3.30V ± 1%`, `LED_PWR` sáng, máy tính nhận cổng COM `CH340C`.
   - **Bước B:** Nạp firmware từ `Smart_power_outlet_PIO_v2`, mở Serial Monitor `115200 bps`, gõ `1`, `2`, `3` để kiểm tra `LED_R1..3` và tiếng đóng rơ-le `K1–K3` (lúc này rơ-le hút bằng nguồn USB 5V, hoàn toàn cách ly không có điện lưới).
   - **Bước C:** Rút USB-C, kiểm tra lại cầu chì `10A` và đấu AC 220V qua bóng đèn nối tiếp / aptomat chống giật RCBO khi thử tải thực tế.

---

## 2. Khung Firmware PlatformIO đồng bộ 1:1 (`Smart_power_outlet_PIO_v2`)

Đã tạo mới dự án độc lập tại [`Smart_power_outlet_PIO_v2/`](../../../Smart_power_outlet_PIO_v2/) (giữ nguyên bản v1 cũ trong `Smart_power_outlet_PIO/`):
- [`platformio.ini`](../../../Smart_power_outlet_PIO_v2/platformio.ini): Cấu hình chuẩn `ESP32-S3-WROOM-1-N16R8` (`16MB QIO Flash`, `8MB OPI PSRAM`, UART0 qua `CH340C`).
- [`include/board_pins_v2.h`](../../../Smart_power_outlet_PIO_v2/include/board_pins_v2.h): Ánh xạ chân đối chiếu trực tiếp từ netlist đồng PCB1 (`RELAY1/2/3 = GPIO4/5/6`, `PZEM TX/RX = GPIO17/18`, `I2C SDA/SCL = GPIO8/9`, `BOOT = GPIO0`, `EXP 16 chân = GPIO1,2,7,10..16,21,38..42`).
- [`include/pzem004t_v3.h`](../../../Smart_power_outlet_PIO_v2/include/pzem004t_v3.h): Driver Modbus-RTU có kiểm tra `CRC-16` đọc đủ `V / I / P / Wh / Hz / PF`.
- [`src/main.cpp`](../../../Smart_power_outlet_PIO_v2/src/main.cpp): Khởi động an toàn tắt toàn bộ 3 rơ-le, bảo vệ quá dòng phần mềm (`>= 10.5 A` tự ngắt khẩn cấp), quét bus `I2C`, và giao diện dòng lệnh Serial test nhanh mạch.

---

## 3. Bàn giao dữ liệu thiết kế Vỏ hộp 3D

- File lắp ráp 3D STEP đầy đủ linh kiện: [`fab/SmartOutlet_v2_3D.step`](../fab/SmartOutlet_v2_3D.step) (`34.39 MB`)
- Bảng kích thước, tọa độ lỗ `M3`, cửa cắt cổng `J1–J4` / `TC1` / `CN1B` / `J_I2C` / `J_EXP`, vách ngăn cách điện `X = 54.0 mm` và yêu cầu vật liệu chịu nhiệt (`PC-ABS V-0` / `PETG` / `ASA`): [`mechanical/09_ENCLOSURE_SPEC.md`](../mechanical/09_ENCLOSURE_SPEC.md)
- File JSON tọa độ cơ khí máy đọc được (sẵn sàng sinh vỏ 3D tham số bằng Build123d/CAD): [`mechanical/pcb_mechanical_coords.json`](../mechanical/pcb_mechanical_coords.json)
