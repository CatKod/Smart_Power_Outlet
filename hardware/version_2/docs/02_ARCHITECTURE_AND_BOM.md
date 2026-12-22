# Smart Power Outlet `version_2` — Kiến trúc, Power Tree, Pin Map & BOM (Gate 2)

- **Dự án EasyEDA Pro:** `SmartOutlet_v2`
- **Ngày lập:** 2026-12-20
- **Cơ sở:** Đã duyệt Gate 1 ([`01_SPEC.md`](01_SPEC.md)) — 3 Relay, `1206` SMD ưu tiên, Header `I2C 1×4`, Header `GPIO 3×16`, Silkscreen đầy đủ.

---

## 1. Kiến trúc 5 trang Sơ đồ nguyên lý (theo chuẩn PDF tham khảo)

```mermaid
flowchart LR
  subgraph S1["Sheet 1: OVERVIEW"]
    OV["Sơ đồ khối tổng thể"]
  end

  subgraph S2["Sheet 2: POWER SUPPLY"]
    AC["AC 220V (J1)"] --> PROT["F1 16A + RV1 MOV"]
    PROT --> HLK["PS1: HLK-5M05 (5V/1A)"]
    HLK --> P5["+5V"]
    USB_PWR["USB-C VBUS"] --> D9["D9: 1N5819"] --> P5
    P5 --> LDO["U3: AMS1117-3.3"] --> P3["+3V3"]
  end

  subgraph S3["Sheet 3: COMMUNICATION & I2C"]
    USBC["TC1: USB-C + USBLC6-2SC6"] <--> CH340["U9: CH340C + Auto-Reset"]
    DBG["J9: UART0 Debug"]
    PZEM["CN1B: PZEM-004T"] <--> LVL["BSS138 Level Shifter"]
    I2C["J_I2C (1x4: 3V3/GND/SDA/SCL)"]
  end

  subgraph S4["Sheet 4: RELAY OUTPUT (3 CH)"]
    R1["K1 (CH1) + PC817 + S8050"] --> L1["J2: LOAD1"]
    R2["K2 (CH2) + PC817 + S8050"] --> L2["J3: LOAD2"]
    R3["K3 (CH3) + PC817 + S8050"] --> L3["J4: LOAD3"]
  end

  subgraph S5["Sheet 5: MCU (ESP32-S3)"]
    MCU["U1: ESP32-S3-WROOM-1 (N16R8)"]
    BTN["SW1 BOOT / SW2 RESET"] --> MCU
    MCU <--> EXP["GPIO Exp 3x16 (SIG / GND / 3V3)"]
  end

  P3 --> MCU
  CH340 <-->|"UART0 (IO43/IO44)"| MCU
  DBG <-->|"UART0"| MCU
  LVL <-->|"UART (IO17/IO18)"| MCU
  MCU <-->|"I2C (IO8/IO9)"| I2C
  MCU -->|"IO4"| R1
  MCU -->|"IO5"| R2
  MCU -->|"IO6"| R3
```

| Sheet | Tên trang | Nội dung chính |
| --- | --- | --- |
| **Sheet 1** | `OVERVIEW` | Sơ đồ khối tổng thể (Power Tree bên trái + `MCU` dọc trung tâm) — *đã hoàn thành ở Gate 1* |
| **Sheet 2** | `POWER SUPPLY` | `AC 220V` (`J1`) → `F1` (16A) → `RV1` (`14D471K`) → `PS1` (`HLK-5M05` 5V/1A) → `+5V` → `U3` (`AMS1117-3.3`) → `+3V3` + Diode OR-ing `D9` (`1N5819`) từ `USB_VBUS` + LED báo nguồn (`1206`) |
| **Sheet 3** | `COMMUNICATION & I2C` | `TC1` (`USB-C 16P`) + `D_ESD` (`USBLC6-2SC6`) + `U9` (`CH340C`) + auto-reset (`Q9/Q10`) + `J9` (`UART0 Debug`) + `CN1B` (`PZEM-004T` 4P + Level Shifter `Q2/Q3` `BSS138`) + **`J_I2C` (`1×4`, `2.54 mm`, pull-up `4.7k` `1206`)** |
| **Sheet 4** | `RELAY OUTPUT (3 CH)` | **3 kênh độc lập (`K1` CH1, `K2` CH2, `K3` CH3):** `G5LE-14 5VDC` (10A/250VAC) + `PC817` + `S8050` + `1N4148` flyback + pull-down `10k` (giữ OFF khi reset) + LED báo kênh (`1206`) + terminal ra tải (`J2`, `J3`, `J4`) |
| **Sheet 5** | `MCU (ESP32-S3)` | `U1` (`ESP32-S3-WROOM-1-N16R8`), tụ lọc `1206`, nút `SW1` (`BOOT`/IO0), nút `SW2` (`RESET`/EN), **3 hàng header `1×16` `2.54 mm` (`J_EXP_SIG`, `J_EXP_GND`, `J_EXP_3V3`)** |

---

## 2. Power Tree & Ngân sách dòng (`+5V` & `+3V3`)

```mermaid
flowchart LR
  MAINS["220 VAC (J1)"] --> F1["F1: Fuse 16A"] --> RV1["RV1: MOV 14D471K"]
  RV1 --> PS1["PS1: HLK-5M05 (5V / 1.0A / 5W)"]
  RV1 --> CONTACTS["K1 / K2 / K3 COM Contacts"]
  CONTACTS --> LOADS["J2 / J3 / J4: LOAD1 / LOAD2 / LOAD3"]

  USB["USB-C VBUS (5V)"] --> D9["D9: 1N5819 (Diode OR-ing)"]
  PS1 --> R5V(("+5V Rail"))
  D9 --> R5V

  R5V --> U3["U3: AMS1117-3.3 (LDO)"]
  R5V --> COILS["K1, K2, K3 Coils (3 x 79.4mA = 238.2mA)"]
  R5V --> OPTO["3x PC817 + CH340C + LEDs (~25mA)"]
  R5V --> PZEM5V["CN1B.1: PZEM-004T (+5V)"]

  U3 --> R3V3(("+3V3 Rail"))
  R3V3 --> ESP["ESP32-S3-WROOM-1 (~250mA peak)"]
  R3V3 --> I2CPWR["J_I2C (1x4) + Pull-up 4.7k"]
  R3V3 --> EXPPWR["J_EXP_3V3 (Header 3x16)"]
```

| Nhánh tải (khi **3 relay cùng đóng** + WiFi TX đỉnh) | Dòng trên `+5V` | Ghi chú |
| --- | --- | --- |
| `ESP32-S3-WROOM-1` (qua `AMS1117-3.3`) | **250.0 mA** | Tổn hao LDO ≈ `(5 - 3.3) × 0.25 = 0.43 W` (SOT-223, cần pad đồng tản nhiệt) |
| Relay `K1` (`G5LE-14 5VDC`, 63 Ω) | **79.4 mA** | Theo datasheet Omron (400 mW) |
| Relay `K2` (`G5LE-14 5VDC`, 63 Ω) | **79.4 mA** | Theo datasheet Omron |
| Relay `K3` (`G5LE-14 5VDC`, 63 Ω) | **79.4 mA** | Theo datasheet Omron |
| `CH340C` + 3× `PC817` + 4× LED trạng thái | **~25.0 mA** | `R = 1kΩ / 330Ω` (`1206`) |
| **Tổng tiêu thụ cực đại** | **~513.2 mA** | ✅ An toàn tuyệt đối với **`HLK-5M05` (1 000 mA)** — còn dư **`~487 mA`** cho cảm biến ngoài (`I2C` / `GPIO 3×16` / `PZEM`) |

> **Chốt Gate 2 (2026-12-21):** Đã nâng `PS1` từ `HLK-PM01` (3W / 0.6A) lên **`HLK-5M05` (5W / 1.0A, mã LCSC `C917669`)**.

---

## 3. Pin Map chi tiết (`ESP32-S3-WROOM-1-N16R8`)

### 3.1 Chân chức năng cố định (KHÔNG đưa ra header mở rộng)

| GPIO / Chân | Net | Chức năng | Ghi chú an toàn / Boot |
| --- | --- | --- | --- |
| `EN` (CHIP_PU) | `ESP_EN` | Reset chip (`SW2` + `Q9` auto-reset) | Pull-up `10kΩ` + tụ `100nF` (`1206`) |
| `GPIO0` | `ESP_IO0` | Nút `BOOT` (`SW1` + `Q10` auto-reset) | Strapping pin — pull-up `10kΩ` (`1206`) |
| `GPIO43` (TXD0) | `UART0_TX` | `CH340C` RX + `J9` Debug | Nạp code & log |
| `GPIO44` (RXD0) | `UART0_RX` | `CH340C` TX + `J9` Debug | Nạp code & log |
| `GPIO4` | `RELAY1_CTRL` | Điều khiển **Relay K1 (CH1)** qua `PC817` | Pull-down `10kΩ` giữ OFF khi khởi động |
| `GPIO5` | `RELAY2_CTRL` | Điều khiển **Relay K2 (CH2)** qua `PC817` | Pull-down `10kΩ` giữ OFF khi khởi động |
| `GPIO6` | `RELAY3_CTRL` | Điều khiển **Relay K3 (CH3)** qua `PC817` | Pull-down `10kΩ` giữ OFF khi khởi động |
| `GPIO8` | `I2C_SDA` | Header **`J_I2C`** (`1×4`, `2.54 mm`) | Pull-up `4.7kΩ` lên `+3V3` (`1206`) |
| `GPIO9` | `I2C_SCL` | Header **`J_I2C`** (`1×4`, `2.54 mm`) | Pull-up `4.7kΩ` lên `+3V3` (`1206`) |
| `GPIO17` | `PZEM_UART_TX` | Level shifter `Q2` (`BSS138`) → `CN1B` | UART1/2 TX sang `PZEM-004T` |
| `GPIO18` | `PZEM_UART_RX` | Level shifter `Q3` (`BSS138`) ← `CN1B` | UART1/2 RX từ `PZEM-004T` |
| `GPIO35, 36, 37` | *(Không nối)* | Reserved Octal PSRAM (bản `N16R8`) | **CẤM sử dụng** |
| `GPIO3, 45, 46` | *(Không nối)* | Strapping pins | Tránh xung đột boot; để trống |
| `GPIO19, 20` | *(Để trống / tùy chọn)* | USB Native D-/D+ | Không dùng vì đã có `CH340C` |

### 3.2 Header mở rộng **GPIO 3 hàng `2.54 mm`** (`3 × 16` chân = **16 GPIO trống an toàn**)

Bố trí **3 thanh header đực `1×16` (`PZ254V-11-16P`, bước `2.54 mm`) đặt song song cạnh nhau** — dễ mua ở mọi cửa hàng linh kiện Việt Nam, cắm vừa jumper Dupont 3P:
- **Hàng 1 (`J_EXP_SIG`):** Tín hiệu 16 chân GPIO trống
- **Hàng 2 (`J_EXP_GND`):** Toàn bộ 16 chân nối **`GND`**
- **Hàng 3 (`J_EXP_3V3`):** Toàn bộ 16 chân nối **`+3V3`**

| Pin # | GPIO | Khả năng ngoại vi | Pin # | GPIO | Khả năng ngoại vi |
| --- | --- | --- | --- | --- | --- |
| **1** | `GPIO1` | ADC1_CH0 | **9** | `GPIO15` | ADC2_CH4 / XTAL_32K_P |
| **2** | `GPIO2` | ADC1_CH1 | **10** | `GPIO16` | ADC2_CH5 / XTAL_32K_N |
| **3** | `GPIO7` | ADC1_CH6 | **11** | `GPIO21` | Digital IO / PWM |
| **4** | `GPIO10` | SPI_CS / ADC1_CH9 | **12** | `GPIO38` | Digital IO / PWM |
| **5** | `GPIO11` | SPI_MOSI / ADC2_CH0 | **13** | `GPIO39` | JTAG_TCK / IO |
| **6** | `GPIO12` | SPI_CLK / ADC2_CH1 | **14** | `GPIO40` | JTAG_TDO / IO |
| **7** | `GPIO13` | SPI_MISO / ADC2_CH2 | **15** | `GPIO41` | JTAG_TDI / IO |
| **8** | `GPIO14` | ADC2_CH3 | **16** | `GPIO42` | JTAG_TMS / IO |

### 3.3 Header mở rộng **I2C 4 chân** (`J_I2C`, `1×4`, `2.54 mm`)

| Pin | Nhãn Silkscreen | Net | Ghi chú |
| --- | --- | --- | --- |
| **1** | `3V3` | `+3V3` | Nguồn cảm biến I2C |
| **2** | `GND` | `GND` | Mass chung SELV |
| **3** | `SDA` | `I2C_SDA` (`GPIO8`) | Pull-up `4.7kΩ` (`1206`) |
| **4** | `SCL` | `I2C_SCL` (`GPIO9`) | Pull-up `4.7kΩ` (`1206`) |

---

## 4. BOM đầy đủ đã xác minh mã LCSC (ưu tiên gói **`1206`**)

### 4.1 Linh kiện thụ động & LED (Nâng toàn bộ lên **`1206`** — đã tra trực tiếp qua EasyEDA Pro Library)

| Giá trị / Loại | SL dự kiến | Footprint | MPN | Mã LCSC (đã verify) | Công dụng |
| --- | --- | --- | --- | --- | --- |
| **100 nF 50V X7R** | 8 | **`C1206`** | `CL31B104KBCNNNC` | **`C24497`** | Bypass MCU, CH340C, EN, LDO |
| **10 µF 50V X5R** | 5 | **`C1206`** | `CL31A106KBHNNNE` | **`C13585`** | Lọc nguồn `+5V`, `+3V3`, `VBUS` |
| **10 kΩ ±1%** | 12 | **`R1206`** | `RC1206FR-0710KL` | **`C132649`** | Pull-up EN/IO0, base Q9/Q10, pull-down base 3×Relay |
| **4.7 kΩ ±1%** | 6 | **`R1206`** | `RC1206FR-074K7L` | **`C137262`** | Pull-up `I2C SDA/SCL` (2×) + Level shifter PZEM (4×) |
| **1 kΩ ±1%** | 6 | **`R1206`** | `RC1206FR-071KL` | **`C131398`** | Base driver `Q1/Q2/Q3` + hạn dòng opto `PC817` (3×) |
| **330 Ω ±1%** | 4 | **`R1206`** | `RC1206FR-07330RL` | **`C114944`** | Hạn dòng LED nguồn + 3× LED kênh Relay |
| **5.1 kΩ ±1%** | 2 | **`R1206`** | `RC1206FR-075K1L` | **`C163372`** | USB-C `CC1`/`CC2` pull-down |
| **22 Ω ±1%** | 2 | **`R1206`** | `RC1206FR-0722RL` | **`C114943`** | Trở nối tiếp `USB D+`/`D-` |
| **LED Đỏ 1206** | 4 | **`LED1206-RD`** | `LTST-C150KRKT` | **`C125086`** | Báo nguồn `3V3` + trạng thái `CH1`/`CH2`/`CH3` |

### 4.2 IC, Relay, Nguồn, Bảo vệ & Connector (Kế thừa mã đã kiểm chứng từ `v1` + bổ sung `v2`)

| Ref | SL | Tên linh kiện | Footprint | Mã LCSC | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| `U1` | 1 | `ESP32-S3-WROOM-1-N16R8` | `WIRELM-SMD_ESP32-S3-WROOM-1` | **`C2913202`** | MCU WiFi/BLE |
| `PS1` | 1 | `HLK-5M05` (5V / 1.0A / 5W) | `PWRM-TH_HLK-5M12_C917670` | **`C917669`** | Đã nâng cấp từ `HLK-PM01` *(đã verify)* |
| `U3` | 1 | `AMS1117-3.3` | `SOT-223-3` | **`C2992570`** | LDO 3.3V |
| `U9` | 1 | `CH340C` | `SOP-16` | **`C84681`** | USB-UART |
| `TC1` | 1 | `USB-TYPE-C-018` (16P) | `USB-C_SMD-TYPE-C-31-M-12` | **`C2927038`** | Cổng nạp code |
| `D_ESD` | 1 | `USBLC6-2SC6` | `SOT-23-6` | **`C323793`** | Bảo vệ ESD USB-C *(đã verify)* |
| `D9` | 1 | `1N5819` (Schottky) | `SMA` | **`C437199`** | Diode OR-ing `VBUS → +5V` |
| **`K1, K2, K3`** | **3** | `G5LE-14 5VDC` (10A/250VAC) | `RELAY-TH_G5LE-14-XX` | **`C116963`** | **3 kênh Relay** *(nâng cấp v2)* |
| **`U2, U4, U5`** | **3** | `CYPC817(C-TP2)` | `SOP-4` | **`C385058`** | Opto cách ly 3 kênh |
| **`Q1, Q2, Q3, Q9, Q10`** | **5** | `S8050` (NPN) | `SOT-23-3` | **`C2150`** | Lái 3 Relay + 2 auto-reset |
| `Q_LV1, Q_LV2` | 2 | `BSS138` (NMOS) | `SOT-23-3` | **`C3015220`** | Level shifter PZEM `5V↔3.3V` |
| **`D1, D2, D3`** | **3** | `1N4148` | `DO-35` | **`C85057`** | Flyback diode 3 cuộn relay |
| `F1` | 1 | `SCT520PT16A250V` (16A) | `FUSE-TH` (5×20mm) | **`C22447836`** | Cầu chì AC 220V |
| `RV1` | 1 | `MOV-14D471K` | `RES-TH` | **`C1527439`** | Chống quá áp / sét |
| **`J1, J2, J3, J4`** | **4** | `XY301V-A-5.0-3P` (3P 5.0mm) | `CONN-TH_XY301V-A-5.0-3P` | **`C557652`** | 1× AC IN + 3× LOAD (`CH1/2/3`) |
| `CN1B` | 1 | `DB2EV-5.08-4P-BK` | `CONN-TH_4P-P5.08` | **`C430444`** | Cổng `PZEM-004T` |
| `J9` | 1 | `BX-XH2.54-4PWT` | `CONN-SMD_4P-P2.50` | **`C18077874`** | Debug `UART0` |
| **`J_I2C`** | **1** | `PZ254V-11-04P` (`1×4`, `2.54mm`) | `HDR-TH_4P-P2.54-V-M` | **`C2691448`** | **Mở rộng I2C 4 chân** *(đã verify)* |
| **`J_EXP_SIG/GND/3V3`** | **3** | `PZ254V-11-16P` (`1×16`, `2.54mm`) | `HDR-TH_PZ254V-11-16P` | **`C22465876`** | **Mở rộng GPIO 3 hàng `3×16`** *(đã verify)* |
| `SW1, SW2` | 2 | `TS-1088-AR02016` | `SW-SMD_L3.9-W3.0` | **`C720477`** | Nút `BOOT` (`IO0`) & `RESET` (`EN`) |
