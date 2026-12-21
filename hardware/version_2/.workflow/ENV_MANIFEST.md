# PCB Automation Environment Manifest (Windows 11)

- **Ngày thiết lập / kiểm chứng:** 2026-12-19
- **Nguyên tắc lưu trữ:** Toàn bộ công cụ bổ sung, mã nguồn, Python venv, pip cache, script và dữ liệu dự án PCB đều đặt trên ổ **`D:\PCB\`** để an toàn khi cài lại ổ `C:\`.
- **Ràng buộc an toàn đã tuân thủ:** Không chỉnh sửa bất kỳ file nào trong `D:\GitHub\Smart_Power_Outlet\hardware`.

---

## 1. Bảng phiên bản & trạng thái kiểm chứng

| Công cụ | Phiên bản / Commit | Đường dẫn | Trạng thái kiểm chứng |
|---|---|---|---|
| **EasyEDA Pro Desktop** | `4.1.128` (`4.1.128.eafc08c8`) | `D:\Program Files\easyeda-pro\easyeda-pro.exe` | ✅ **OK** — Đã đạt ≥ V4.1.115 |
| **`easyeda-pro` Built-in CLI** | `4.1.128.eafc08c8` | `D:\Program Files\easyeda-pro\easyeda-pro.exe` | ✅ **OK** — `doctor`: `connected: true`, `versionMatch: true`, `resultChannel: true`; `mode query`: `HALF_OFFLINE` |
| **MCP Server config** | `easyeda-pro` (`--mcp stdio`) + `easyeda-agent` (`@0.18.3`) | `D:\GitHub\.antigravity\mcp_easyeda.json`<br>Server: `D:\GitHub\easyeda-agent\mcp\src\server.mjs` | ✅ **OK** — Đã test 10/10 pass (`npm.cmd test`), đã bổ sung cả 2 server vào `mcp_easyeda.json` |
| **`easyeda-agent` (`easyeda`)** | `v1.27.0` (source: `D:\GitHub\easyeda-agent`) | `C:\Users\kimvi\.local\bin\easyeda.exe` | ⚠️ **Sẵn sàng / Chưa bật daemon** — Đã đặt User env `EASYEDA_CONNECTOR_ORIGINS='https://client,client'`; chạy `start_pcb_env.ps1` hoặc `easyeda daemon start` khi dùng |
| **Saturn PCB Toolkit** | **`V8.48`** | `C:\Program Files (x86)\Saturn PCB Design\Saturn PCB Toolkit V8.48\PCB Toolkit V8.48.exe` | ✅ **OK** — Cài qua `winget` (`SaturnPCBDesign.SaturnPCBToolkit`) |
| **ngspice CLI** | **`ngspice-47`** (64-bit KLU) | `D:\PCB\tools\ngspice\Spice64\bin\ngspice_con.exe` (`ngspice.exe`) | ✅ **OK** — Đã thêm vào User `PATH` |
| **PlatformIO Core** | **`6.2.0`** | `D:\PCB\tools\.venv-pio\Scripts\pio.exe`<br>Core dir: `D:\PCB\tools\.platformio` | ✅ **OK** — Đã thêm vào User `PATH` và đặt `PLATFORMIO_CORE_DIR` |
| **Node.js** | `v24.22.3` | `C:\Program Files\nodejs\node.exe` | ✅ **OK** (đạt ≥ 20.17) |
| **Git** | `2.56.1.windows.2` | `C:\Program Files\Git\cmd\git.exe` | ✅ **OK** |
| **Python (mặc định / Launcher)** | `3.13.17` (`py -3.12`: `3.12.10`, `py -3.10`: `3.10.11`) | `C:\Users\kimvi\AppData\Local\Programs\Python\Python313\python.exe` | ✅ **OK** (đủ dải 3.10–3.13) |
| **KiPI (`drewsum/KiPI`)** | **`v1.0.3`** (commit `6737430`) | Mã nguồn: `D:\PCB\tools\KiPI`<br>Venv: `D:\PCB\tools\.venv-kipi` (Python `3.12.10`)<br>Pip cache: `D:\PCB\tools\.pip-cache` | ✅ **OK** — Editable install thành công, `import kipi` = `1.0.3`, `python -m kipi --help` chạy sạch không mở GUI |
| **NGspice-46 WASM script** | `protocolVersion: 3`, topic `jlc-ngspice-waveform:netlist` | `D:\PCB\scripts\send-spice.js` | ✅ **OK** — UTF-8, không chứa khối `.control` (để chạy với `easyeda-pro invoke`) |
| **Java (Temurin JDK 21)** | `21.0.13.1 LTS` (class version max `65.0`) | `C:\Program Files\Eclipse Adoptium\jdk-21.0.13.10002-hotspot\bin\java.exe` | ✅ **OK** |
| **FreeRouting** | **`v2.1.0`** (`63.88 MB`, build `2025-04-12`) | `D:\PCB\tools\freerouting\freerouting.jar` | ✅ **OK trên JDK 21** — *Lưu ý: bản `v2.6.0` yêu cầu Java 25 (class `69.0`), nên đã chọn `v2.1.0` là bản chính thức mới nhất tương thích JDK 21 mà không cài thêm Java vào ổ C* |

---

## 2. Cấu trúc thư mục chuẩn trên ổ `D:\`

```text
D:\PCB\
├── tools\
│   ├── .pip-cache\              # Cache pip (PIP_CACHE_DIR) tách khỏi ổ C
│   ├── .venv-kipi\              # Python 3.12 venv riêng cho KiPI
│   ├── KiPI\                    # Git clone drewsum/KiPI @ v1.0.3 (6737430)
│   └── freerouting\
│       └── freerouting.jar      # FreeRouting v2.1.0 (tương thích JDK 21)
├── scripts\
│   └── send-spice.js            # Script mẫu đẩy netlist NGspice-46 WASM
└── projects\
    └── smart-power-outlet\
        ├── source\              # File dự án nguồn (.eprj2 / .epro2)
        ├── sim\                 # Netlist NGspice, CSV/ZIP kết quả mô phỏng
        ├── route\               # File Specctra DSN/SES & config.json
        ├── kipi\                # Cấu hình YAML, báo cáo & snapshot KiPI
        └── release\             # Bộ Gerber, Drill, BOM, CPL, STEP đã duyệt
```

## 3. File cấu hình & khởi động nhanh trong `D:\GitHub\.antigravity\`
- `mcp_easyeda.json` — Cấu hình MCP Server dùng `easyeda-pro --mcp stdio` (sẵn sàng nạp vào Cursor/Claude Code/IDE).
- `start_pcb_env.ps1` — Script khởi động nhanh 1 lệnh: nạp lại `PATH`, đặt `EASYEDA_CONNECTOR_ORIGINS='https://client,client'`, chạy `easyeda-pro doctor` & `mode query`, bật `easyeda daemon start` nếu chưa chạy, và in sẵn lệnh mở KiPI / NGspice / FreeRouting.
- `ENV_MANIFEST.md` — Tài liệu này.

---

## 4. Biến môi trường User đã thiết lập
- `EASYEDA_CONNECTOR_ORIGINS` = `https://client,client` (bắt buộc cho EasyEDA Pro Half Offline kết nối `easyeda-agent` daemon cổng `60832`).
- `PLATFORMIO_CORE_DIR` = `D:\PCB\tools\.platformio` (giữ cache/toolchain PlatformIO trên ổ D).
- `JAVA_HOME` = `C:\Program Files\Eclipse Adoptium\jdk-21.0.13.10002-hotspot`
- `ANDROID_HOME` = `D:\Android\Sdk`
- `OLLAMA_MODELS` = `D:\Model`

---

## 5. Lưu ý kỹ thuật quan trọng (tránh vấp lỗi khi sử dụng)
1. **PowerShell & stdout của `easyeda-pro.exe`:** PowerShell không hứng trực tiếp stdout của Electron app (`$x = & easyeda-pro doctor` sẽ rỗng). Luôn dùng pipe (`| Out-String`) hoặc `Start-Process -RedirectStandardOutput` (đã xử lý sẵn trong `start_pcb_env.ps1`).
2. **Cú pháp MCP chính xác trên `4.1.128`:** Dùng `easyeda-pro --mcp stdio` (hoặc `--mcp http --port 3030`).
3. **FreeRouting bản mới hơn (`v2.2.0` → `v2.6.0`):** Yêu cầu **Java 25**. Nếu sau này muốn nâng cấp lên `v2.6.0`, cần cài JDK 25 (nên giải nén bản portable vào `D:\PCB\tools\jdk25` thay vì ghi đè JDK 21 trên ổ C).
4. **Cần người dùng thao tác khi bắt đầu thiết kế:**
   - Mở EasyEDA Pro Desktop khi chạy `start_pcb_env.ps1` để duy trì kết nối bridge & `easyeda-agent` connector (`.eext` nếu dùng `easyeda-agent`).
   - Sao chép hoặc xuất `.epro2` vào `D:\PCB\projects\smart-power-outlet\source\` trước khi mở bằng KiPI.
   - Bật `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` nếu muốn chạy trực tiếp `start_pcb_env.ps1` không cần `-ExecutionPolicy Bypass`.
   - Khi thiết kế mạch AC 220V (`Smart_Power_Outlet`), tuân thủ nguyên tắc **Gated Flow** & **loại trừ net cao áp/nhạy cảm (`excludeNets`) khỏi FreeRouting**.
