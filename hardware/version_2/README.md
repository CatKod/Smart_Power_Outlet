# Smart Power Outlet — Hardware `version_2`

Dự án phần cứng thế hệ 2, thực hiện theo quy trình **Gated Workflow (Phase 0 → Phase 9)** trong [`.workflow/WORKFLOW_AI_PCB_A_TO_Z.md`](.workflow/WORKFLOW_AI_PCB_A_TO_Z.md).

## Cấu trúc thư mục

```text
version_2/
├── README.md        # Tài liệu tổng quan & theo dõi tiến độ Gate 0–9
├── .workflow/       # Quy trình AI PCB A–Z, mẫu prompt, manifest môi trường, MCP config & script khởi động
├── docs/            # Spec (Phase 1), Kiến trúc/Power Tree/Pin Map (Phase 2), nhật ký duyệt Gate & an toàn AC 220V
├── source/          # Project nguồn EasyEDA Pro (.eprj2 / .epro2) & thư viện cục bộ
├── sim/             # Netlist NGspice (.cir), kết quả CSV/ZIP mô phỏng (Phase 4)
├── route/           # File Specctra DSN/SES & config.json luật đi dây / excludeNets (Phase 6)
├── kipi/            # Setup YAML, báo cáo DC IR Drop / PDN / Thermal & snapshot KiPI (Phase 7)
├── release/         # Bộ Gerber, Drill, BOM, Pick-and-Place (CPL), STEP đã xác nhận DRC = 0 (Phase 8)
└── mechanical/      # Thiết kế vỏ hộp 3D (STEP/STL/DXF) khớp lỗ vít & khoảng cách cách ly (Phase 9)
```

> Phiên bản cũ được lưu trữ nguyên vẹn tại `../version_1/`.

## Khởi động nhanh môi trường (Phase 0)

Mở **EasyEDA Pro Desktop**, sau đó chạy:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\.workflow\start_pcb_env.ps1
```

## Theo dõi Cổng duyệt (Gate Tracker)

| Gate | Giai đoạn | Trạng thái | Đầu ra chính |
| --- | --- | --- | --- |
| **Gate 0** | Pre-flight & Môi trường | ✅ Đạt (2026-12-20) | `easyeda-pro` `4.1.128` (`connected: true`, `versionMatch: true`), `easyeda-agent` `v1.27.0` (`SmartOutlet_v2`) |
| **Gate 1** | Spec & Ràng buộc an toàn AC 220V | ✅ Đạt (2026-12-20) | `docs/01_SPEC.md` + `OVERVIEW` (3 Relay, 1206, I2C 1×4, GPIO 3×N) |
| **Gate 2** | Kiến trúc, Power Tree, Pin Map & BOM | ✅ Đạt (2026-12-21) | `docs/02_ARCHITECTURE_AND_BOM.md` (`HLK-5M05`, 3 Relay, `1206`, `I2C 1×4`, `GPIO 3×16`) |
| **Gate 3** | Schematic (ERC = 0) | ✅ Đạt (2026-12-21) | `source/` (5 trang chuẩn PDF mẫu: `OVERVIEW`, `POWER_SUPPLY`, `COMM_AND_I2C`, `RELAY_3CH`, `MCU_ESP32S3` — `0 error`, `0 GLOBALNETSHORTED`, đã duyệt tay) |
| **Gate 4** | Mô phỏng SPICE (`ngspice-47` / WASM) | ✅ Đạt (2026-12-21) | `sim/` + `docs/04_SPICE_REPORT.md` (4/4 mạch PASS) |
| **Gate 5** | Placement *(Bắt buộc duyệt tay)* | ✅ Đạt (2026-12-21) | `source/` + `docs/pcb1_gate5_placement.png` (`170×105 mm`, `78/78` linh kiện, hành lang cách ly `7.96 mm`, 4× M3, 21 nhãn Silkscreen) |
| **Gate 6** | Routing (`excludeNets` cho AC/SW/RF) | ✅ Đạt (2026-12-21) | `route/` + `docs/06_ROUTING_REPORT.md` + `docs/pcb1_gate6_routed.png` (**Native DRC = 0 lỗi**, 67/67 net, 48 đoạn AC 220V 2oz khóa cứng, hành lang cách ly `9.57–10.52 mm`, phủ đồng GND Top/Bot + tản nhiệt `U3`) |
| **Gate 7** | Mô phỏng vật lý KiPI (IR/PDN/Nhiệt) | ✅ Đạt có điều kiện (2026-12-21) | `kipi/` + `docs/07_KIPI_PHYSICS_REPORT.md` (`8/8` tải SELV PASS, `U3`/`U1` `45.7/45.4 °C`, AC 10 A `2 oz` = `65.9 °C` vs `1 oz` = `127.2 °C`, PDN droop `10.9 mV`; bắt buộc `2 oz`) |
| **Gate 8** | DRC gốc = 0 & Xuất file sản xuất | ✅ Đạt (2026-12-21) | `fab/` + `docs/08_RELEASE_CHECKLIST.md` (`2.00 oz`, `0` đảo GND chết, tinning `J1.1→F1.1` `2.3 mm`, **Native DRC = 0**, đủ Gerber, BOM `29/29`, CPL `78`, STEP `34.4 MB`, `.epro2`) |
| **Gate 9** | Đặt mạch, Vỏ 3D & Firmware đồng bộ | ✅ Hoàn tất chuẩn bị (2026-12-21) | `docs/09_ORDER_AND_HANDOFF.md` + `mechanical/09_ENCLOSURE_SPEC.md` + `Smart_power_outlet_PIO_v2/` (`ESP32-S3-N16R8`, đồng bộ 100% Pin Map v2) |
