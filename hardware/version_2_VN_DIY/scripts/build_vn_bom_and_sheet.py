import csv, json, os

FAB = r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\fab"
os.makedirs(FAB, exist_ok=True)

# 29 rows matching exact Google Sheet BOM_VN_DIY rows 8..36 (STT 1..29)
# Columns in Sheet:
# B: STT | C: Designator | D: Linh kiện gốc (v2) | E: Footprint gốc (v2) | F: Mã LCSC gốc | G: Số lượng
# H: Hướng xử lý (VN DIY) | I: Linh kiện thay thế đề xuất (VN) | J: Footprint mới (VN DIY)
# K: Shop đề xuất | L: Link mua hàng | M: Đơn giá (VNĐ) | N: Thành tiền (formula preserved!) | O: Ghi chú kỹ thuật / Hàn tay

rows = [
    # (row_num, stt, des, orig_part, orig_fp, orig_lcsc, qty, action, vn_part, new_fp, shop, link, unit_vnd, note)
    (8,  1,  "C1,C3,C8,C11", "10uF", "C1206", "C13585", 4,
         "Giữ nguyên", "Tụ gốm dán 1206 10uF 50V", "C1206", "Thegioiic",
         "https://www.thegioiic.com/tu-gom-1206-10uf-50v", 3822,
         "Tụ dán 1206 to, dễ hàn tay (giá Thegioiic bán lẻ 3.822đ/c)"),
    (9,  2,  "C2,C4,C9,C10,C12,C13", "100nF", "C1206", "C24497", 6,
         "Giữ nguyên", "Tụ gốm dán 1206 100nF (104) 50V", "C1206", "Thegioiic",
         "https://www.thegioiic.com/tu-gom-1206-100nf-0-1uf-50v", 570,
         "Tụ dán 1206 to, dễ hàn tay (hoặc Banlinhkien gói 10c = 2.000đ)"),
    (10, 3,  "CN1B", "DB2EV-5.08-4P-BK", "CONN-TH_4P-P5.08", "C430444", 1,
         "Giữ nguyên", "Terminal Block Plug-in 4P 5.08mm (KF2EDG/DB2EV)", "CONN-TH_4P-P5.08", "Thegioiic",
         "https://www.thegioiic.com/kf-5-08-4-v-terminal-block-plug-in-han-pcb-4-chan-thang-5-08mm-300v-15a", 4979,
         "Giắc cắm rút 4P 5.08mm cho PZEM-004T (hoặc dùng KF301-4P 3.420đ)"),
    (11, 4,  "D1,D2,D3", "1N4148", "DO-35", "C85057", 3,
         "Giữ nguyên", "Diode 1N4148 DO-35 (450mA 100V)", "DO-35 TH", "Banlinhkien",
         "https://banlinhkien.com/diode-1n4148-do35-450ma-100v-1n4148-dip-10c-p16520802.html", 250,
         "Diode dập xung ngược cuộn relay (bán gói 10c = 2.500đ -> 250đ/c)"),
    (12, 5,  "D9", "1N5819", "SMA", "C437199", 1,
         "Giữ nguyên", "Diode Schottky SS14 / 1N5819 SMA (1A 40V)", "SMA (DO-214AC)", "Thegioiic",
         "https://www.thegioiic.com/ss14-sma-diode-schottky-1a-1n5819", 342,
         "Diode Schottky chống ngược USB 5V (mã SS14 chuẩn SMA; Banlinhkien gói 10c = 7.000đ)"),
    (13, 6,  "D_ESD", "USBLC6-2SC6", "SOT-23-6", "C323793", 0,
         "Bỏ / DNP (đã chốt)", "Bỏ (đã nối thẳng USB D+/D- qua R8/R11)", "DNP (Đã xóa khỏi PCB)", "Không cần mua",
         "https://vn.element14.com/stmicroelectronics/usblc6-2sc6/esd-protection-17v-sot-23/dp/1269406", 0,
         "Đã loại bỏ khỏi mạch VN_DIY; D+/D- đi thẳng TC1 -> R8/R11 (22Ω) -> CH340C"),
    (14, 7,  "F1", "SCT520PT16A250V", "FUSE-TH_5x20", "C22447836", 1,
         "Thay thế VN (đã chốt)", "Đế cầu chì BLX-A 5x20mm + Cầu chì 10A/250V 5x20mm", "TH_2P-BLX-A (P22.5mm)", "Thegioiic / Banlinhkien",
         "https://www.thegioiic.com/cau-chi-ong-thuy-tinh-10a-5x20mm-toc-do-f", 2570,
         "Đế BLX-A Banlinhkien (10.000đ/5c = 2.000đ/c: https://banlinhkien.com/de-cau-chi-blxa-5x20mm-5-chiec-p22613696.html) + Ruột 10A/250V (570đ/c). BẮT BUỘC lắp ruột 10A/250V; nếu tải liên tục >6A nên chọn đế kẹp 10A cùng pitch 22.5mm"),
    (15, 8,  "J1,J2,J3,J4", "XY301V-A-5.0-3P", "CONN-TH_5.0-3P", "C557652", 4,
         "Thay thế VN (đã chốt)", "Domino cầu đấu KF301-3P 5.08mm (10A/300V)", "CONN-TH_3P-P5.08 (KF301-3P)", "Banlinhkien",
         "https://banlinhkien.com/con-3-kf3013p-5.08mm-xanh-la-p8232155.html", 2500,
         "Đã cập nhật footprint đúng pitch 5.08mm (Thegioiic 2.850đ/c); clearance L-N = 5.08mm center (>=3.0mm air)"),
    (16, 9,  "J9", "BX-XH2.54-4PWT", "CONN-SMD_4P-P2.50", "C18077874", 1,
         "Giữ nguyên", "Header đực XH2.54-4P (dự phòng nạp UART0)", "XH2.54-4P", "Banlinhkien",
         "https://banlinhkien.com/header-4p-xh2.544p-duc-thang-10-chiec-p22290875.html", 400,
         "Debug/nạp UART0 dự phòng (bán gói 10c = 4.000đ -> 400đ/c; hàn chân dán hoặc câu dây)"),
    (17, 10, "J_EXP_3V3,J_EXP_GND,J_EXP_SIG", "PZ254V-11-16P", "HDR-TH_1x16P", "C22465876", 3,
         "Giữ nguyên", "Hàng rào đực đơn 1x40P 2.54mm (cắt 3 đoạn 16P)", "HDR-TH_1x16P (2.54mm)", "Thegioiic",
         "https://www.thegioiic.com/hang-rao-duc-don-2-54mm-40-chan-1-hang-cao-15mm-xuyen-lo", 2052,
         "Mua 2 thanh 1x40P (2.052đ/thanh) đủ cắt 3x16P + 1x4P (giá tính theo 1 thanh/đoạn để dư)"),
    (18, 11, "J_I2C", "PZ254V-11-04P", "HDR-TH_1x4P", "C2691448", 1,
         "Giữ nguyên", "Hàng rào đực đơn 1x4P 2.54mm (cắt từ 1x40P)", "HDR-TH_1x4P (2.54mm)", "Thegioiic",
         "https://www.thegioiic.com/hang-rao-duc-don-2-54mm-40-chan-1-hang-cao-15mm-xuyen-lo", 2052,
         "Cắt từ thanh 1x40P 2.54mm (hoặc tận dụng phần dư từ dòng 10)"),
    (19, 12, "K1,K2,K3", "G5LE-14-DC5", "RELAY-TH_G5LE-14", "C116963", 3,
         "Giữ nguyên", "Relay Omron G5LE-14-5VDC 10A 250VAC (5 chân)", "RELAY-TH_G5LE-14", "IC Đây Rồi",
         "https://icdayroi.com/relay-g5le-14-5vdc-5-chan", 35000,
         "Đã xác minh tồn kho & giá 35.000đ/c tại IC Đây Rồi (Thegioiic: 46.740đ/c)"),
    (20, 13, "LED_PWR,LED_R1,LED_R2,LED_R3", "LTST-C150KRKT", "LED1206-RD", "C125086", 4,
         "Giữ nguyên", "LED Đỏ dán SMD 1206", "LED1206-RD", "Thegioiic",
         "https://www.thegioiic.com/led-do-1206-dan-smd-trong-suot", 342,
         "LED 1206 to dễ hàn tay; kiểm tra chiều vạch Cathode (K) trước khi hàn"),
    (21, 14, "PS1", "HLK-5M05", "PWRM-TH_HLK-5M05", "C917669", 1,
         "Giữ nguyên", "Module nguồn AC-DC 220V -> 5V 5W Hi-Link HLK-5M05", "PWRM-TH_HLK-5M05", "Thegioiic",
         "https://www.thegioiic.com/hlk-5m05-chuyen-doi-ac-dc-220-5v-5w-hi-link", 80940,
         "Giá niêm yết Thegioiic 80.940đ (Banlinhkien: https://banlinhkien.com/module-nguon-acdc-5v5w-hlk5m05-p16842444.html)"),
    (22, 15, "Q1,Q2,Q3,Q9,Q10", "SS8050", "SOT-23-3", "C2150", 5,
         "Thay thế VN (đã chốt)", "Transistor NPN S8050 TO-92 (E-B-C)", "TO-92-3 (P1.27mm TH)", "Thegioiic",
         "https://www.thegioiic.com/s8050-d-transistor-npn-25v-1-5a-3-chan-to-92", 342,
         "Đã đổi TO-92 thành công (Q1-Q3 ở X=67mm >> ranh giới cách ly X=54mm). CHÚ Ý chân TO-92 là 1=E, 2=B, 3=C! (Banlinhkien 4.000đ/10c)"),
    (23, 16, "Q_LV1,Q_LV2", "BSS138", "SOT-23-3", "C3015220", 2,
         "Thay thế VN (đã chốt)", "MOSFET N-ch 2N7000 TO-92 (60V 200mA, S-G-D)", "TO-92-3 (P1.27mm TH)", "Banlinhkien",
         "https://banlinhkien.com/2n7000-to92-5-chiec-p22995498.html", 1000,
         "Đã đổi TO-92 + sửa đúng chân Gate=+3V3 (bán gói 5c = 5.000đ -> 1.000đ/c). CHÚ Ý thứ tự chân 1=S, 2=G, 3=D!"),
    (24, 17, "R3,R4,R5,R6,R_SCL,R_SDA", "4.7kΩ", "R1206", "C137262", 6,
         "Giữ nguyên", "Điện trở dán 1206 4.7kΩ 1% 1/4W", "R1206", "Thegioiic",
         "https://www.thegioiic.com/dien-tro-4-7-kohm-1206-1-", 176,
         "Dễ hàn tay (Banlinhkien gói 50c 5% = 3.500đ: https://banlinhkien.com/tro-1206-5-4.7k-50c-p6651992.html)"),
    (25, 18, "R7,R12,R13,R14,R_PD1,R_PD2,R_PD3", "10kΩ", "R1206", "C132649", 7,
         "Giữ nguyên", "Điện trở dán 1206 10kΩ 1% 1/4W", "R1206", "Thegioiic",
         "https://www.thegioiic.com/dien-tro-10-kohm-1206-1-", 114,
         "Dễ hàn tay (Banlinhkien gói 50c = 3.500đ: https://banlinhkien.com/tro-1206-5-10k-50c-p6651993.html)"),
    (26, 19, "R8,R11", "22Ω", "R1206", "C114943", 2,
         "Giữ nguyên", "Điện trở dán 1206 22Ω 1% 1/4W", "R1206", "Thegioiic",
         "https://www.thegioiic.com/dien-tro-22-ohm-1206-1-", 114,
         "Trở nối tiếp USB D+/D- (đi thẳng TC1 -> R8/R11 -> CH340C)"),
    (27, 20, "R9,R10", "5.1kΩ", "R1206", "C163372", 2,
         "Giữ nguyên", "Điện trở dán 1206 5.1kΩ 1% 1/4W", "R1206", "Banlinhkien",
         "https://banlinhkien.com/tro-1206-1-5.1k-50c-p6651984.html", 60,
         "Trở kéo CC1/CC2 USB-C (bán gói 50c = 3.000đ -> 60đ/c)"),
    (28, 21, "RV1", "MOV 14D471K", "RES-TH_P7.50", "C1527439", 1,
         "Giữ nguyên", "Varistor chống sét 14D471K (470V, Ø14mm)", "RES-TH_P7.50", "Banlinhkien",
         "https://banlinhkien.com/varistor-14d471k-470v-p20973170.html", 2000,
         "Bảo vệ quá áp AC 220V (Thegioiic: 2.280đ/c)"),
    (29, 22, "R_B1,R_B2,R_B3,R_OP1,R_OP2,R_OP3", "1kΩ", "R1206", "C131398", 6,
         "Giữ nguyên", "Điện trở dán 1206 1kΩ 1% 1/4W", "R1206", "Thegioiic",
         "https://www.thegioiic.com/dien-tro-1-kohm-1206-1-", 176,
         "Trở hạn dòng Opto & Base transistor"),
    (30, 23, "R_LD1,R_LD2,R_LD3,R_PWR", "330Ω", "R1206", "C114944", 4,
         "Giữ nguyên", "Điện trở dán 1206 330Ω 1% 1/4W", "R1206", "Thegioiic",
         "https://www.thegioiic.com/dien-tro-330-ohm-1206-1-", 114,
         "Trở hạn dòng LED báo nguồn & 3 kênh relay"),
    (31, 24, "SW1,SW2", "TS-1088-AR02016", "SW-SMD_3.9x3.0", "C720477", 2,
         "Giữ nguyên", "Nút nhấn dán 4 chân SMD 3x4mm cao 2.5mm", "SW-SMD_3.9x3.0", "Thegioiic",
         "https://www.thegioiic.com/nut-nhan-3x4mm-cao-2-5mm-4-chan-smd", 855,
         "Nút RST / BOOT; dùng nhíp & flux kéo 4 chân rất nhanh"),
    (32, 25, "TC1", "USB-TYPE-C-018", "USB-C_16P SMD", "C2927038", 1,
         "Giữ nguyên (có J9 dự phòng)", "Cổng USB Type-C cái 16P SMD (4 chốt xuyên lỗ)", "USB-C_16P SMD", "Banlinhkien",
         "https://banlinhkien.com/usb-3.1-typec-loai-cai-16p-han-dan-p15868099.html", 1000,
         "Dùng nhiều flux + mũi dao/mũi vát kéo chì (chú ý 4 chốt vỏ). Nếu chưa quen hàn có thể nạp qua header J9 + USB-UART rời"),
    (33, 26, "U1", "ESP32-S3-WROOM-1-N16R8", "WIRELM-SMD", "C2913202", 1,
         "Giữ nguyên (bắt buộc)", "Module ESP32-S3-WROOM-1-N16R8 (16MB Flash / 8MB PSRAM)", "WIRELM-SMD", "Thegioiic",
         "https://www.thegioiic.com/esp32-s3-wroom-1-n16r8-module-wifi-bluetooth-16mb-flash-8mb-psram-2-4ghz", 172000,
         "Bắt buộc theo yêu cầu dự án; hàn pad rìa bằng flux trước, bụng GND có thể hàn từ lỗ via mặt dưới hoặc máy khò 330°C"),
    (34, 27, "U2,U4,U5", "CYPC817", "SOP-4", "C385058", 3,
         "Thay thế VN (đã chốt)", "Opto cách ly PC817 DIP-4 (Sharp / PC817C)", "DIP-4 TH (P2.54, LS7.62mm)", "Banlinhkien",
         "https://banlinhkien.com/pc817-dip4-chinh-hang-sharp-p16840981.html", 3500,
         "Đã đổi sang DIP-4 (Thegioiic: 3.078đ/c). Cách ly 5kVrms, cực dễ hàn tay; có thể gắn thêm đế IC 4P nếu muốn"),
    (35, 28, "U3", "AMS1117-3.3", "SOT-223-3", "C2992570", 1,
         "Giữ nguyên", "IC ổn áp tuyến tính AMS1117-3.3V 1A SOT-223", "SOT-223-3", "Banlinhkien",
         "https://banlinhkien.com/ams11173.3v-sot223-p6651251.html", 2500,
         "IC rời SOT-223 (không phải module); Thegioiic: 3.990đ/c (https://www.thegioiic.com/ams1117-3-3v-ic-on-ap-3-3v-1a-sot-223)"),
    (36, 29, "U9", "CH340C", "SOP-16", "C84681", 1,
         "Giữ nguyên", "IC USB-UART CH340C SOP-16 (tích hợp thạch anh nội)", "SOP-16 (P1.27mm)", "Thegioiic",
         "https://www.thegioiic.com/ch340c-ic-usb-transceiver-2mbps-16-sop", 14820,
         "Pitch 1.27mm rộng, dễ kéo chì bằng flux; tích hợp sẵn dao động 12MHz không cần thạch anh ngoài"),
]

# 1. Write BOM_VN_DIY_with_links.csv (UTF-8 with BOM for Excel/Sheets compatibility)
header = [
    "STT", "Designator", "Linh kiện gốc (v2)", "Footprint gốc (v2)", "Mã LCSC gốc",
    "Số lượng", "Hướng xử lý (VN DIY)", "Linh kiện thay thế đề xuất (VN)", "Footprint mới (VN DIY)",
    "Shop đề xuất", "Link mua hàng", "Đơn giá (VNĐ)", "Thành tiền (VNĐ)", "Ghi chú kỹ thuật / Hàn tay"
]

csv_links = os.path.join(FAB, "BOM_VN_DIY_with_links.csv")
total_qty = 0
total_vnd = 0
with open(csv_links, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(header)
    for r in rows:
        _, stt, des, op, ofp, olcsc, qty, act, vnp, nfp, shop, link, price, note = r
        line_total = qty * price
        total_qty += qty
        total_vnd += line_total
        w.writerow([stt, des, op, ofp, olcsc, qty, act, vnp, nfp, shop, link, price, line_total, note])
    w.writerow(["Tổng cộng", "", "", "", "", total_qty, "", "", "", "", "", "", total_vnd, "Ước tính theo đơn giá/chiếc (chưa gồm ship & làm tròn gói 10c/50c)"])

# 2. Write BOM_VN_DIY.csv (clean engineering BOM without D_ESD)
csv_eng = os.path.join(FAB, "BOM_VN_DIY.csv")
with open(csv_eng, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["STT", "Designator", "Quantity", "Part (VN DIY)", "Footprint (VN DIY)", "Reference LCSC", "Unit Price (VND)", "Shop", "Purchase Link"])
    idx = 1
    for r in rows:
        _, stt, des, op, ofp, olcsc, qty, act, vnp, nfp, shop, link, price, note = r
        if qty == 0:
            continue
        w.writerow([idx, des, qty, vnp, nfp, olcsc, price, shop, link])
        idx += 1

# 3. Build gsheets mutate batch JSON payload (update B2 title, G8:M36, O8:O36 — PRESERVING Column N formulas & Row 5/37 summary formulas!)
batch_data = [
    {
        "range": "BOM_VN_DIY!B2",
        "values": [["SmartOutlet_v2_VN_DIY — Bảng Linh Kiện Hàn Tay DIY Việt Nam (BOM_VN_DIY)"]]
    },
    {
        "range": "BOM_VN_DIY!G8:M36",
        "values": [[r[6], r[7], r[8], r[9], r[10], r[11], r[12]] for r in rows]
    },
    {
        "range": "BOM_VN_DIY!O8:O36",
        "values": [[r[13]] for r in rows]
    }
]
batch_path = r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\gsheets_batch.json"
open(batch_path, "w", encoding="utf-8").write(json.dumps({"data": batch_data}, ensure_ascii=False, indent=2))

print(f"Wrote {csv_links}")
print(f"Wrote {csv_eng}")
print(f"Total active soldered components: {total_qty} (expected 77)")
print(f"Total estimated component cost (per-unit): {total_vnd:,} VND")
