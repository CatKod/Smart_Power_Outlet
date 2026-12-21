# Quy trình AI Tự động Thiết kế Mạch PCB từ A đến Z

Tài liệu này tổng hợp thành một quy trình thống nhất từ 2 nguồn và đã được đối chiếu kiểm chứng thực tế trên Windows 11:
- **Cuprio (`cuprio.dev`)**: Tư duy kỹ thuật theo cổng kiểm soát (**Gated Design Flow** — AI tạo → Code kiểm tra → Người duyệt trước khi sang bước sau), bao phủ trọn vòng đời sản phẩm (**PCB + Mô phỏng + Vỏ 3D + Firmware**).
- **EasyEDA Pro CLI & MCP (`youtube.com/watch?v=gIxV_c5oGOo`)**: Bộ công cụ thực thi cục bộ qua CLI tích hợp (`easyeda-pro` / `lceda-pro`), MCP Server, NGspice-46 WASM, router ngoài (EasyEDA PCB Router / FreeRouting), **KiPI (`drewsum/KiPI`)** và xuất file đặt mạch.

---

## Nguyên tắc cốt lõi (Áp dụng xuyên suốt)

1. **AI làm → Máy kiểm tra → Người duyệt (Gated Workflow):** CLI/MCP chỉ là công cụ điều khiển editor, **không biến AI thành bộ xác nhận an toàn thiết kế**. Mỗi giai đoạn kết thúc bằng kiểm tra tự động (ERC, Netlist, SPICE, DRC gốc) và một điểm dừng duyệt. **Luôn dừng để người xem lại ở bước Placement.**
2. **An toàn cao áp AC 220V không được giao cho AI/Autorouter:** `DRC = 0` không chứng minh cách điện đạt chuẩn (IEC 60664-1, creepage bề mặt, CTI, pollution degree, khe khoét cách ly). Mọi net cao áp (`HV_L`, `HV_N`, `PE`, tiếp điểm Relay) và node nhạy cảm (`SW_NODE`, RF) phải đưa vào `excludeNets`, đi dây/ràng buộc keepout rõ ràng, tính bằng **Saturn PCB Toolkit** và được kỹ sư duyệt tay.
3. **Linh kiện thật, có sẵn kho ngay từ đầu:** Gắn mã kho thật (LCSC/JLCPCB, DigiKey, Mouser) còn hàng trước khi vẽ Schematic; linh kiện thiếu thư viện phải dựng Symbol/Footprint từ datasheet gốc và duyệt trước khi dùng.
4. **Đọc lại dữ liệu thật (Readback), không retry mù:** Luôn tra `--help` / `easyeda-pro doc` của đúng phiên bản đang cài, kiểm tra `"ok": true`, thực hiện **save → chờ editor đồng bộ → readback** trước khi kết luận thành công.

---

## Tổng quan 10 Giai đoạn (Phase 0 → Phase 9)

| Giai đoạn | Mục tiêu chính | Công cụ / Lệnh thực thi (Windows 11) | Kiểm soát & Giới hạn cần lưu ý |
| --- | --- | --- | --- |
| **Phase 0** | Chuẩn bị môi trường & Pre-flight | `easyeda-pro doctor`, `easyeda-pro doc`, `easyeda-pro mcp-stdio` (hoặc `easyeda-agent`) | Ưu tiên tra `--help` phiên bản đang cài; không đoán tên API |
| **Phase 1** | Đặc tả yêu cầu (Spec) | Prompt chuẩn hóa ràng buộc kỹ thuật & an toàn | Tách **Must-have** vs **Target**, chốt chuẩn cách ly AC 220V |
| **Phase 2** | Kiến trúc & Chọn linh kiện (Plan & Parts) | `eda.lib_Device.searchByProperties({ supplierId })` | Sơ đồ khối, Power Tree, Pin Map, BOM tồn kho thực |
| **Phase 3** | Vẽ Sơ đồ nguyên lý (Schematic) | `easyeda-pro invoke --code-file`, `createNetFlag()` | Vẽ theo datasheet, chạy ERC & đối chiếu Netlist với Plan |
| **Phase 4** | Mô phỏng mạch điện (SPICE) | NGspice-46 WASM (`jlc-ngspice-waveform:netlist`, `protocolVersion: 3`) hoặc `ngspice` native CLI | Extension WASM xuất CSV/ZIP qua UI; muốn batch headless dùng `ngspice` CLI (`wrdata`) |
| **Phase 5** | Bố trí linh kiện (Placement) | Import Changes → `eda.pcb_PrimitiveComponent.modify()` | Khung bo, cổng ở mép, ranh giới cách ly AC–DC — **Bắt buộc duyệt tay** |
| **Phase 6** | Đi dây có luật (Routing) | EasyEDA PCB Router (DSN/WebSocket), FreeRouting (`DSN → SES`), hoặc pipeline tùy biến | **Loại net AC 220V / SW / RF khỏi autorouter (`excludeNets`)**; bắt buộc DRC lại sau nhập |
| **Phase 7** | Mô phỏng vật lý PCB (IR Drop, PDN, Nhiệt) | **KiPI** (`drewsum/KiPI` v1.0.3+, Python 3.10–3.13 trên ổ D) đọc thẳng **`.epro2`** hoặc ODB++ | App tương tác (không phải batch headless); bắt buộc kiểm tra cảnh báo stackup/Er `assumed` |
| **Phase 8** | Kiểm tra DRC & Xuất file sản xuất (Release) | Save/Reload → DRC gốc trong EasyEDA Pro (`pcb_Drc.check` đang beta) → Gerber/BOM/CPL/3D | Xác nhận DRC cuối trên UI gốc; kiểm tra thực tế file xuất ra khớp phiên bản |
| **Phase 9** | Đặt mạch, Vỏ hộp & Firmware | `getPcbOrderUrl()` (V4.1.115+), vỏ 3D STEP/STL, PlatformIO/Zephyr theo tên Net | Kiểm thử phần cứng thật (đo thông mạch, cách ly, thử tải từng bước) |

---

## Chi tiết từng Giai đoạn

### Phase 0: Chuẩn bị môi trường & Pre-flight
- **Phần mềm cần có:**
  - **EasyEDA Pro Desktop** bản **V4.1.70+** (khuyến nghị **V4.1.115+** để có `getPcbOrderUrl()`). Bản Web không hỗ trợ CLI/session bridge.
  - **AI Agent** hỗ trợ shell/MCP (GitHub Copilot, Claude Code, Cursor, VS Code, Codex CLI, Gemini CLI...).
  - *(Tùy chọn)* **`easyeda-agent`** (`zhoushoujianwork/easyeda-agent`, yêu cầu Node ≥ 20.17 cho bộ tool liên quan + daemon Go + connector `.eext`) để bổ sung lớp guardrail kiểm tra trước/sau ghi. Lưu ý bản Half Offline cần đặt `EASYEDA_CONNECTOR_ORIGINS='https://client,client'`.
- **Kiểm tra trước khi chạy (Pre-flight Gate):**
  ```powershell
  Get-Command easyeda-pro
  easyeda-pro doctor
  easyeda-pro --help
  easyeda-pro doc --help
  ```
  Chỉ bắt đầu thao tác ghi khi `connected: true` và `versionsMatch: true`. Luôn dùng `easyeda-pro doc` tra chữ ký API của đúng bản cài thực tế.

---

### Phase 1: Đặc tả yêu cầu (Spec)
- Phân tách rõ **Must-have** vs **Target**: điện áp, dòng liên tục/đỉnh, công suất tải, kích thước bo, vị trí cổng/nút nhấn/lỗ bắt vít, số lớp & stackup (2/4/6 lớp), hãng gia công (JLCPCB/PCBWay).
- Với mạch có **AC 220V**: chốt rõ dòng tải tối đa (A), độ dày đồng (1oz/2oz), chuẩn cách ly (IEC 60664-1: clearance/creepage sơ cấp–thứ cấp và L–N, có khoét rãnh cách ly hay không).
- **Cổng duyệt Phase 1:** Người dùng duyệt Spec rồi mới lập kiến trúc.

---

### Phase 2: Kiến trúc & Chọn linh kiện (Plan & Parts)
- Lập sơ đồ khối, **Power Tree** (dòng từng nhánh, bảo vệ cầu chì/varistor/ESD/chống ngược) và **Pin Map** (tránh xung đột chân strap/boot/ADC/UART).
- Tra cứu linh kiện tồn kho thật qua `eda.lib_Device.searchByProperties({ supplierId })` (mã LCSC) hoặc kho sống DigiKey/Mouser. Linh kiện tự tạo từ datasheet phải duyệt Pin-1 và kích thước pad trước khi dùng.
- **Cổng duyệt Phase 2:** Chốt BOM sơ bộ + Power Tree + Pin Map.

---

### Phase 3: Vẽ Sơ đồ nguyên lý (Schematic)
- Chia khung/trang A4 rõ ràng (ví dụ: `1. PWR`, `2. INTERFACE`, `3. MCU`).
- Gọi API qua `easyeda-pro invoke --session <id> --code-file <script.js>`, đặt cờ nguồn/GND (`createNetFlag`), kiểm tra `"ok": true` sau từng bước.
- **Cổng duyệt Phase 3:** ERC = 0, xuất netlist và đối chiếu connectivity khớp 100% với Pin Map ở Phase 2.

---

### Phase 4: Mô phỏng mạch điện (SPICE)
- **Cách 1 — NGspice-46 WASM tích hợp trong EasyEDA Pro (4.1+):**
  - Không cần cài Ngspice ngoài; hỗ trợ transient, AC, DC, Monte Carlo, worst-case.
  - Đẩy netlist qua MessageBus (`jlc-ngspice-waveform:netlist`, `protocolVersion: 3`; netlist **không** chứa khối `.control`, `analysis.type` khớp đúng chỉ thị trong netlist).
  - Xuất kết quả dạng **CSV** (1 dataset) hoặc **ZIP chứa CSV** (nhiều dataset) từ giao diện waveform để đọc bằng PowerShell/Python.
- **Cách 2 — Tự động hóa headless hoàn toàn:**
  - Vì extension WASM chưa có API ngoài ổn định để kéo trực tiếp mảng waveform về script, nếu cần chạy batch tự động & tự kiểm ngưỡng, dùng **`ngspice` native CLI** kết hợp lệnh `wrdata`.
- **Giới hạn:** SPICE không mô phỏng creepage/clearance, nhiệt PCB hay EMI thực tế.

---

### Phase 5: Bố trí linh kiện (Placement) — *Cổng duyệt bắt buộc*
- Import Changes sang PCB, tạo Board Outline và thiết lập Stackup.
- Cố định trước lỗ bắt vít, cổng kết nối ở mép bo, vùng Keepout ăng-ten RF và ranh giới phân vùng **AC 220V ↔ DC 3.3V/5V**.
- Sắp xếp theo nhóm chức năng gần "Partner Chip" (tụ lọc sát chân nguồn IC, driver sát tải, opto/relay/nguồn cách ly nằm đúng đường phân cách).
- **Cổng duyệt Phase 5 (Bắt buộc duyệt tay):** Kiểm tra va chạm 3D, hướng cắm giắc, khoảng cách cách ly an toàn và độ gọn dây bay (Ratsnest) trước khi đi dây.

---

### Phase 6: Đi dây & Phủ đồng (Routing & Copper Pour)
- **Tách riêng các net nhạy cảm (`excludeNets`):** Đưa `HV_L`, `HV_N`, `PE`, `SW_NODE`, mạch RF/ăng-ten và đường nguồn tải lớn ra khỏi autorouter — đi dây bằng tay theo thông số tính từ **Saturn PCB Toolkit** và luật keepout riêng.
- **Đi dây các net tín hiệu còn lại:**
  - Dùng **EasyEDA PCB Router** (nhận Specctra DSN qua WebSocket, dựa trên FreeRouting) hoặc **FreeRouting** độc lập (`java -jar freerouting.jar -de board.dsn -do board.ses`).
  - Nếu dùng pipeline tùy biến (`extract.py → config.json → autoroute.js → push.py`), file `board.json`/`config.json` phải có `schemaVersion`, `units`, `boardHash` và `excludeNets` rõ ràng.
- **Kiểm tra sau đi dây:** Save → đọc lại trạng thái editor → chạy DRC (không tin JSON trả về từ router là bằng chứng hợp lệ).

---

### Phase 7: Mô phỏng vật lý PCB với KiPI (`drewsum/KiPI`)
- **Định danh chính xác:** Dùng repository **`drewsum/KiPI`** (bản mới nhất đã xác nhận **v1.0.3**, yêu cầu Python 3.10–3.13).
- **Cài đặt gọn trên ổ D (tách khỏi ổ C):**
  ```powershell
  py -3.12 -m venv 'D:\PCB\tools\.venv-kipi'
  & 'D:\PCB\tools\.venv-kipi\Scripts\python.exe' -m pip install -e 'D:\PCB\tools\KiPI'
  & 'D:\PCB\tools\.venv-kipi\Scripts\python.exe' -m kipi 'D:\PCB\projects\<project>\source\board.epro2'
  ```
- **Đầu vào:** Mở trực tiếp file **`.epro2`** của EasyEDA Pro (ưu tiên, tránh phụ thuộc API xuất ODB++ đang beta) hoặc file **ODB++** (`.zip`/`.tgz`/folder).
- **3 phân tích chính:**
  1. **DC IR Drop & Via Current:** Sụt áp đường/mặt phẳng nguồn, dòng qua từng via, tổn hao công suất.
  2. **PDN Impedance (AC):** Quét trở kháng từ model RLC của tụ decoupling và probe tại chân nguồn.
  3. **Electro-Thermal:** Phân bố nhiệt trạng thái ổn định từ tổn hao đồng/via.
- **Lưu ý độ chính xác:** KiPI là ứng dụng tương tác (không phải batch headless). Trước khi tin kết quả, **bắt buộc rà soát mọi cảnh báo `assumed`** về stackup, độ dày đồng (copper weight), độ dày dielectric, hằng số `Er`, và thông số ESR/ESL/DC-bias của tụ.

---

### Phase 8: Vòng lặp DRC & Xuất bộ file sản xuất (Release)
- **Vòng lặp DRC an toàn:** Đọc lỗi → sửa theo nhóm lỗi → **Save** → chờ đồng bộ → **Reload/Readback** → chạy DRC lại. Dừng ngay nếu lỗi lặp lại hoặc trạng thái lưu không xác nhận.
- **Lưu ý API Beta:** `eda.pcb_Drc.check(...)` và `getOpenDatabaseDoublePlusFile(...)` hiện đang là **beta preview** — chỉ dùng hỗ trợ vòng phát triển; **DRC cuối bắt buộc xác nhận trên công cụ DRC gốc của EasyEDA Pro + kỹ sư rà soát**.
- **Xuất bộ file sản xuất (`eda.pcb_ManufactureData`):**
  - Gerber + Drill (`getGerberFile()`), BOM (`getBomFile()`), Pick & Place (`getPickAndPlaceFile()`), Netlist, 3D STEP/OBJ (`get3DFile()`).
  - Xác minh file thực tế đã được ghi ra đĩa và khớp cùng phiên bản project; kiểm tra trực quan trên **3D Ray-Tracing Preview**.

---

### Phase 9: Đặt mạch, Vỏ 3D & Firmware đồng bộ
1. **Đặt mạch:** Dùng `eda.pcb_ManufactureData.getPcbOrderUrl()` (V4.1.115+) hoặc tải thủ công bộ Gerber/BOM/CPL lên JLCPCB/PCBWay, đối chiếu kỹ số lớp, độ dày đồng (1oz/2oz), lớp phủ và vị trí linh kiện SMT.
2. **Vỏ hộp 3D (Case):** Dùng file STEP/DXF xuất từ PCB để thiết kế vỏ khớp lỗ vít, cổng kết nối và khoảng hở tản nhiệt/cách điện.
3. **Firmware đồng bộ:** Sinh khung dự án **PlatformIO** (Arduino / ESP-IDF / Zephyr) ánh xạ trực tiếp tên Net từ Schematic sang định nghĩa chân GPIO, chạy kiểm thử trên emulator/devboard trước khi mạch về.
4. **Cấu trúc lưu trữ khuyến nghị trên ổ D (chống mất dữ liệu khi lỗi ổ C):**
   ```text
   D:\PCB\projects\<ten_du_an>\
   ├── source\    # Project nguồn (.eprj2 / .epro2), manifest ghi rõ version EasyEDA/extension/KiPI
   ├── sim\       # Netlist NGspice, file CSV/ZIP kết quả mô phỏng
   ├── route\     # File DSN/SES hoặc config.json đã pin phiên bản
   ├── kipi\      # File setup YAML, báo cáo HTML/PDF và snapshot KiPI
   └── release\   # Bộ Gerber, Drill, BOM, Pick-and-Place, STEP đã kiểm duyệt
   ```
