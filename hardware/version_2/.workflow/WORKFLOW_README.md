# `.antigravity` — Hệ thống Quy trình AI Tự động Thiết kế Mạch (A–Z)

Thư mục này được lưu cố định trên **ổ D (`D:\GitHub\.antigravity`)** để tách biệt khỏi ổ C, tránh mất tài liệu quy trình và mẫu prompt khi cài lại Windows.

## Cấu trúc thư mục

| Tệp | Nội dung |
| --- | --- |
| `WORKFLOW_AI_PCB_A_TO_Z.md` | Quy trình chuẩn 10 bước (Phase 0 → Phase 9) tổng hợp từ **Cuprio** (kiến trúc Gated Pipeline, Spec → Plan → Schematic → Placement → Routing → Simulate → Release → Case → Firmware) và **EasyEDA Pro CLI & MCP** (thực thi tự động cục bộ, Ngspice, KiPI, xuất file đặt mạch JLCPCB). |
| `PROMPTS_AND_TEMPLATES.md` | Bộ mẫu Prompt chuẩn (Pre-flight, Spec, Thiết kế mạch, Kiểm tra DRC), mẫu file cấu hình đi dây `config.json`, và danh sách kiểm tra (Gate Checklist) để dùng lại cho mọi dự án phần cứng. |

## Nguồn tham chiếu
1. **EasyEDA Pro CLI & MCP (Video hướng dẫn 4-Layer PCB):** https://www.youtube.com/watch?v=gIxV_c5oGOo
   - Repo tái lập: https://github.com/easyeda/using-easyeda-cli-to-design-pcb-with-ai
   - CLI Repo: https://github.com/easyeda/easyeda-client-cli
   - Tài liệu CLI cho AI: https://prodocs.easyeda.com/en/api/guide/cli.html
2. **Cuprio AI Hardware Engineer:** https://cuprio.dev/ (và https://cuprio.dev/how-it-works)

## Khôi phục nhanh nếu cài lại ổ C
1. Cài lại **EasyEDA Pro Desktop** (V4.1.70+, khuyến nghị V4.1.115+ để có `getPcbOrderUrl()`).
2. Cài AI Agent hỗ trợ chạy shell/MCP (Claude Code, Cursor, VS Code, Codex CLI, Gemini CLI...).
3. Trỏ AI Agent đọc `D:\GitHub\.antigravity\WORKFLOW_AI_PCB_A_TO_Z.md` và `PROMPTS_AND_TEMPLATES.md`, rồi chạy `easyeda-pro doctor` để bắt đầu lại ngay mà không mất quy trình.
