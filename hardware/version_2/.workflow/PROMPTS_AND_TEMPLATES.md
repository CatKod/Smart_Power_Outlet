# Bộ Mẫu Prompt, Script & Checklist Cổng Duyệt (`.antigravity`)

Dùng các mẫu dưới đây để điều khiển AI Agent chạy quy trình thiết kế PCB từ A đến Z trên **EasyEDA Pro CLI & MCP** (Windows 11) theo chuẩn cổng duyệt **Cuprio** và các giới hạn kỹ thuật đã kiểm chứng.

---

## 1. Prompt Khởi động (Phase 0 — Pre-flight)

```text
Hãy giúp tôi hoàn thành tác vụ thiết kế PCB thông qua command-line client của EasyEDA Pro (`easyeda-pro`).

Yêu cầu bắt buộc:
1. Tuân thủ hướng dẫn CLI chính thức cho AI (`cli-for-ai.md`) và ưu tiên tra `easyeda-pro --help` / `easyeda-pro doc` của đúng phiên bản đang cài, không đoán tên lệnh hay chữ ký API.
2. Trước khi bắt đầu, chạy `easyeda-pro doctor` để xác nhận kết nối (`connected: true`, `versionsMatch: true`), sau đó xác nhận tên dự án và đường dẫn trên ổ D với tôi.
3. Sau mỗi lệnh ghi quan trọng, kiểm tra `ok: true`, thực hiện Save → chờ đồng bộ → Readback trạng thái thật. Không retry mù nếu lỗi lặp lại.
4. Áp dụng quy trình Gated Workflow trong `D:\GitHub\.antigravity\WORKFLOW_AI_PCB_A_TO_Z.md`: dừng lại báo cáo và chờ tôi duyệt sau các mốc: Spec → Plan & Parts → Schematic (ERC=0) → Placement (BẮT BUỘC DUYỆT TAY) → Routing (loại trừ net cao áp/nhạy cảm khỏi autorouter) → DRC gốc = 0 → Release.
```

---

## 2. Prompt Đặc tả Thiết kế (Phase 1 — Spec & Design Prompt)

```text
Sử dụng `easyeda-pro` CLI để thiết kế dự án `<TÊN_DỰ_ÁN>` từ đầu đến bộ file sản xuất (lưu toàn bộ trên ổ D):

1. Khối chức năng & Linh kiện chính:
   - MCU: <ví dụ ESP32-S3-WROOM-1-N16R8>
   - Nguồn: <ví dụ AC 220V -> HLK-PM01 (5V) -> LDO 3.3V; USB-C 5V có chống ngược & ESD>
   - Ngoại vi / Tải: <ví dụ Relay 220V AC cách ly qua PC817, cảm biến PZEM-004T qua level shifter>
   - Nút nhấn & Debug: <RESET, BOOT, Header UART0/SWD>
2. Thông số cơ khí & Stackup:
   - Kích thước bo: <W × H mm>, lỗ bắt vít: <vị trí/kích thước M3>
   - Số lớp & Stackup: <ví dụ 2 lớp 2oz hoặc 4 lớp: L1 Signal / In1 GND / In2 Power / L4 Signal>
   - Vị trí cổng bắt buộc: <USB-C mép trái, Terminal AC mép phải, Ăng-ten nhô mép trên>
3. Ràng buộc an toàn & sản xuất:
   - 100% linh kiện có mã LCSC còn hàng cho lắp ráp JLCPCB SMT.
   - Net cao áp/nhạy cảm (`HV_L`, `HV_N`, `PE`, `SW_NODE`, RF) phải đưa vào `excludeNets` (không cho autorouter tự đi dây); khoảng cách creepage/clearance AC 220V và độ rộng đường đồng phải tính theo IEC 60664-1 / Saturn PCB Toolkit và mã hóa thành rules/keepout riêng.
4. Luồng thực thi:
   Spec (hỏi làm rõ nếu thiếu) → Plan & BOM → Schematic (ERC=0) → NGspice (kiểm tra nhánh quan trọng) → Placement (DỪNG ĐỂ TÔI DUYỆT) → Routing → DRC gốc = 0 → Mở `.epro2` kiểm tra trên KiPI (DC Drop/PDN/Nhiệt) → Xuất Gerber, Drill, BOM, Pick-and-Place, STEP.
```

---

## 3. Mẫu Script đẩy Netlist sang NGspice-46 WASM (Phase 4)

Lưu dạng UTF-8 (ví dụ `D:\PCB\scripts\send-spice.js`). Lưu ý: netlist **không** chứa khối `.control` và `analysis.type` phải khớp đúng chỉ thị trong netlist.

```javascript
const payload = {
  protocolVersion: 3,
  fileName: "check.cir",
  netlist: `* minimal transient check
V1 in 0 PULSE(0 3.3 0 1n 1n 5m 10m)
R1 in out 1k
C1 out 0 1u
.tran 10u 20m`,
  analysis: { type: "transient" },
  defaultVisibleProbes: []
};
await eda.sys_MessageBus.publishPublic("jlc-ngspice-waveform:netlist", payload);
return { sent: true };
```

Chạy từ PowerShell:
```powershell
$S = '<session-id>'
easyeda-pro invoke --session $S --code-file 'D:\PCB\scripts\send-spice.js'
```

*(Nếu cần chạy mô phỏng tự động headless và tự đọc số liệu bằng script, dùng `ngspice` native CLI với lệnh `wrdata` thay vì extension WASM.)*

---

## 4. Mẫu file cấu hình luật đi dây `config.json` (Phase 6 — Custom Pipeline)

Schema nội bộ tự định nghĩa (không phải định dạng chuẩn EasyEDA); luôn có `schemaVersion`, `units` và `excludeNets`:

```json
{
  "schemaVersion": 1,
  "units": "mm",
  "stackup": ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"],
  "widthClasses": {
    "signal": "SIG_RULE_ID",
    "power": "POWER_RULE_ID"
  },
  "preferredLayerDirection": {
    "F.Cu": "H",
    "In1.Cu": "V",
    "In2.Cu": "H",
    "B.Cu": "V"
  },
  "diffPairs": [
    { "positive": "USB_DP", "negative": "USB_DN", "rule": "USB_RULE_ID" }
  ],
  "excludeNets": ["HV_L", "HV_N", "PE", "SW_NODE"]
}
```

Hoặc dùng **FreeRouting** chuẩn công nghiệp qua Specctra DSN/SES:
```powershell
java -jar 'D:\PCB\tools\freerouting.jar' -de 'D:\PCB\route\board.dsn' -do 'D:\PCB\route\board.ses'
```

---

## 5. Checklist Cổng Duyệt (Gate Checklist)

- [ ] **Gate 0 (Pre-flight):** `easyeda-pro doctor` báo `connected: true`, `versionsMatch: true`; ghi rõ version EasyEDA/extension/KiPI vào manifest dự án trên ổ D.
- [ ] **Gate 1 (Spec):** Đã chốt điện áp, dòng tải cực đại, kích thước bo, vị trí cổng, số lớp, hãng gia công và tiêu chuẩn cách ly AC 220V (nếu có).
- [ ] **Gate 2 (Plan & Parts):** Đủ Power Tree, Pin Map không xung đột chân boot/strap, 100% linh kiện có mã LCSC còn hàng.
- [ ] **Gate 3 (Schematic):** ERC = 0, Netlist khớp 100% Pin Map, tụ lọc/ESD/pull-up/bảo vệ đúng datasheet.
- [ ] **Gate 4 (SPICE):** Đã kiểm tra các nhánh quan trọng qua NGspice-46 WASM (xuất CSV) hoặc `ngspice` native CLI (`wrdata`).
- [ ] **Gate 5 (Placement — BẮT BUỘC DUYỆT TAY):** Đúng khung bo, cổng ở mép, ăng-ten có Keepout, ranh giới cách ly AC–DC rõ ràng, Ratsnest gọn.
- [ ] **Gate 6 (Routing):** Các net `HV_L`, `HV_N`, `PE`, `SW_NODE`, RF đã loại khỏi autorouter và đi tay đúng thông số **Saturn PCB Toolkit**; các net còn lại đã route sạch và phủ đồng hợp lý.
- [ ] **Gate 7 (KiPI Physics Check):** Mở `.epro2` (hoặc ODB++) trong **KiPI (`drewsum/KiPI` v1.0.3+)**, kiểm tra cảnh báo `assumed` về stackup/copper weight/dielectric/Er, duyệt báo cáo DC IR Drop, Via Current, PDN và nhiệt.
- [ ] **Gate 8 (Release):** Save → Reload → chạy **DRC gốc trên UI EasyEDA Pro = 0** (không chỉ dựa vào API beta), kiểm tra tay creepage/clearance 220V AC, Silkscreen sạch, 3D không va chạm, xác minh đủ file Gerber/Drill/BOM/CPL/STEP thực tế trên ổ D.
- [ ] **Gate 9 (Order / Case / Firmware):** Tạo link đặt mạch, khớp vỏ 3D, ánh xạ đúng tên Net sang Firmware và ghi nhận test phần cứng thật.
