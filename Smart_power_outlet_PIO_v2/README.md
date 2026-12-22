# Smart Power Outlet v2 — PlatformIO Firmware (`ESP32-S3-WROOM-1-N16R8`)

Dự án firmware đầy đủ tính năng cho phần cứng **`SmartOutlet_v2` (Gate 8 — 2-Layer `2 oz`, DRC = 0)**, đã port toàn bộ lõi tính năng từ bản v1 (`Smart_power_outlet_PIO/`) và nâng cấp cho phần cứng v2.

## Tính năng chính
1. **Khởi động an toàn (Safety-First Boot):** Cả 3 rơ-le (`GPIO4 / GPIO5 / GPIO6`) **luôn tắt (`LOW`) ngay khi cấp nguồn/khởi động lại** để tránh tự đóng tải AC 220V sau mất điện.
2. **Bảo vệ quá dòng phần mềm (`>= 10.5 A`):** Đọc `PZEM-004T v3.0` liên tục `1 Hz` qua `UART1` (`GPIO17/18`, có kiểm tra `CRC-16`). Nếu dòng tổng `>= 10.5 A` duy trì `>= 1 s` → tự động ngắt khẩn cấp cả 3 rơ-le, khóa trạng thái trip và gửi cảnh báo lên MQTT + Web UI.
3. **WiFi Provisioning + Captive Portal (từ v1):** Lưu SSID/Password trong ESP32 NVS (`Preferences`). Nếu không có cấu hình hoặc mất mạng `15 s` → tự phát AP **`O_Dien_Thong_Minh`** với Captive Portal tại `http://192.168.4.1/`.
4. **MQTT tương thích ngược v1 + Điều khiển 3 kênh v2 (`PubSubClient`):**
   - Tương thích ngược v1: `home/socket/cmd` (`ON`/`OFF` cho CH1, `ALL_ON`/`ALL_OFF`), `home/socket/status`, `home/socket/provisioning`.
   - Điều khiển 3 kênh v2: `home/socket/ch1/cmd`, `home/socket/ch2/cmd`, `home/socket/ch3/cmd` (`ON`/`OFF`/`TOGGLE`), `home/socket/ch{1..3}/status` (retained), `home/socket/all/cmd` (`ON`/`OFF`/`CLEAR_TRIP`).
   - Dữ liệu đo & cảnh báo: `home/socket/telemetry` (JSON mỗi `5 s`), `home/socket/safety` (JSON khi ngắt quá dòng).
5. **Local Web Dashboard (`http://<esp-ip>/` khi đã vào WiFi STA):** Xem trực tiếp `V / A / W / Wh / Hz / PF`, bật/tắt 3 kênh, xóa khóa quá dòng và gọi REST API (`/api/status`, `/api/relay`, `/api/clear_trip`).
6. **Bus I2C mở rộng (`J_I2C`: `GPIO8/9`) & 16 chân GPIO mở rộng (`J_EXP_SIG`):** Tự động quét thiết bị I2C khi khởi động.
7. **Nút `SW2` (`BOOT` / `GPIO0`):** Nhấn ngắn (`< 2 s`) đảo trạng thái `CH1`; nhấn giữ `>= 3 s` tắt toàn bộ rơ-le, xóa cấu hình WiFi NVS và khởi động lại vào chế độ cấu hình AP.

## Cấu hình bí mật MQTT (KHÔNG commit lên Git)

```powershell
cd D:\GitHub\Smart_Power_Outlet\Smart_power_outlet_PIO_v2
copy include\secrets.h.example include\secrets.h
# Sau đó điền MQTT_HOST / MQTT_USERNAME / MQTT_PASSWORD thật vào include\secrets.h
```

## Biên dịch & Nạp mạch

```powershell
cd D:\GitHub\Smart_Power_Outlet\Smart_power_outlet_PIO_v2
pio run
pio run -t upload
pio device monitor -b 115200
```
