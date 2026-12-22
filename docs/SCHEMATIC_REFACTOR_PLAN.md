# SCHEMATIC REFACTOR PLAN — smart-power-outlet

Trang PWR (2 trang: PWR + MCU). Mục tiêu: làm lại bố cục theo gop y Gemini.

## 0. Trang thai hien tai (baseline)

Checkpoint goc: `20261130T152804396105500-82cc` (PWR).
Netlist baseline: 147/149 pin, 0 mismatch. Chi thieu CN1A.1 / CN1A.2 (AC_L / AC_N).
MCU page: 149 pin khop PCB.

### He toa do da xac minh (do bang pixel tren render, khong doan)

- Sheet PWR: **2338 x 1652** (A-series landscape, khac A4).
- **Y TANG LEN TREN** (Y-up). Bang chung: title-block keep-out `sheet y 0..198`
  render o DAY ANH (hang nhat cua 3345 px) -> Y nho = thap.
  => `CN1B` o `y=1520` la GOC TREN-TRAI, `title-block` o GOC DUOI-PHAI.
- Grid 10 don vi. Moi linh kien can dinh vao boi soi 10.
- **Quy uoc huong chan (do bang thuc nghiem)**:
  - `rotation=180` -> chan huong **TRAI** (ra khoi body ben trai).
  - `rotation=90`  -> chan huong **XUONG**.
  - `rotation=270` -> chan huong **LEN**.
  - `rotation=0`   -> chan huong **PHAI**.
  - `mirror:"x"`   -> doi chieu ngang. `mirror:"y"` -> doi chieu doc.
  - `mirror:"h"` / `"horizontal"` = giong `"x"`; `"v"` / `"vertical"` = giong `"y"`.
- **Ky hieu nguon**: `+5V`/`+3V3` glyph o TREN anchor (wire noi tu DUOI len);
  `GND` glyph o DUOI anchor (wire noi tu TREN xuong).
  => de "+V len tren, GND xuong duoi": netflag `+5V` dat o tren dau cap,
     netflag `GND` dat o duoi dau cap.
- `sch wire --net <net>` **TU TAO netlabel** tren wire. Do do: bo netlabel
  trung gian = KHONG dung `--net`, hoac xoa attribute `Name` sau khi ve.
- `sch prim-delete --ids <wireId>` xoa ca attribute `Name` (netlabel) gan voi wire.
- **EasyEDA tu gop wire collinear**: 2 doan cung x/y, dung dau cham nhau hoac
  chay qua pin -> gop thanh 1 -> SHORT. Moi net phai co **kenh x rieng**,
  tranh chay qua pin/body khac.

### Bo kiem tra (khong so ten net)

`python partcheck.py` — kiem tra **phan hoach** (pin cung net) thay vi so
ten, vi xoa netlabel lam EasyEDA doi ten net tu dong.
Baseline: `nets: 32  pins: 149  pads: 149  ALL PARTITION CHECKS PASSED`.

## 1. Ba loi kinh dien Gemini chi ra

1. **Lam dung Net Label noi bo** — PWR dung 4 nhan trung gian
   (PC817_AN, PC817_EM, S8050_BASE, RELAY_COIL_N) de noi cac linh kien
   tach rai. Can noi day truc tiep trong khuc.
2. **Sai huong tu loc / ky hieu nguon** — C1..C4 nam ngang, tu phai nua
   +5V/+3V3 xuong, GND xuong duoi. Can dung tu doc: +V len tren, GND xuong duoi.
3. **Linh kien lac trang** — R7 (10k) + C10 (1uF) mach reset ESP_EN nam o goc
   phai trang PWR, phai nam canh chan EN (U1.3) tren trang MCU.

## 2. Ban do 4 khoi tren A4 (2338 x 1652)

| Tang | Trai (dau vao / nguon) | Phai (chuyen doi / dau ra) |
|---|---|---|
| Tren | **K1: AC INPUT & PROTECTION** J1 -> F1 -> RV1, re nhanh CN1A | **K2: POWER SUPPLY 5V->3.3V** PS1 -> C1,C2 -> U3 -> C3,C4 |
| Duoi | **K3: RELAY DRIVER** RELAY_CTRL -> R1 -> U2 -> R2,R15 -> Q1 | **K4: AC OUTPUT + PZEM** D1 + K1 -> J2; CN1B goc duoi phai |

## 3. Quy trinh (6 buoc, moi buoc co checkpoint + verify)

### Buoc 1 — Sua CN1A (netlist mau chuan)
CN1A dang o x=120 trong khi day AC_L/AC_N cua no chay 120->180.
Doi x: 120 -> 200. Khong ve day moi.

### Buoc 2 — Xoa 4 netlabel trung gian, noi day truc tiep
Xoa: PC817_AN, PC817_EM, S8050_BASE, RELAY_COIL_N.
Ve day truc tiep giua R1-U2-R2-R15-Q1-D1-K1.

### Buoc 3 — Gom 7 linh kien K3 + K4 thanh 1 hang ngang
R1, U2, R2, R15, Q1, D1, K1 tren cung mot hang (y=1260).

### Buoc 4 — Dung tu doc C1..C4
Xoay 90 do, +5V/+3V3 len tren, GND xuong duoi.

### Buoc 5 — Chuyen R7 + C10 sang trang MCU canh U1.3
U1.3 (EN) o (1815,1195) trang MCU.

### Buoc 6 — Gom CN1B ve goc duoi phai + ve khung phan khoi + tieu de

## 4. Quy tac bat buoc

- Moi lenh ghi -> checkpoint tu dong. Rollback: `sch checkpoint restore <id>`.
- Sau moi buoc: `python state.py check` (phai 149/149, 0 mismatch).
- `sch bridge-check` phai 0 bridge (khong short).
- KHONG ve day qua pin khac (EasyEDA tu gop collinear -> short).
- Netlist mau chuan: PCB1 pad mapping (xem STATE.md).

## 5. Doi chieu PCB (ground truth)

J1: 1=AC_L_IN 2=AC_N 3=PE | RV1: 1=AC_L 2=AC_N | F1: 1=AC_L_IN 2=AC_L
CN1A: 1=AC_L 2=AC_N | PS1: 1=AC_L 2=AC_N 3=GND 4=+5V
U3: 1=+5V 2=GND 3=+3V3 4=GND | C1/C2: 1=+5V 2=GND | C3/C4: 1=GND 2=+3V3
R7: 1=+3V3 2=ESP_EN | C10: 1=ESP_EN 2=GND
R1: 1=RELAY_CTRL 2=PC817_AN | U2: 1=PC817_AN 2=GND 3=PC817_EM 4=+5V
R2: 1=PC817_EM 2=S8050_BASE | R15: 1=S8050_BASE 2=GND | Q1: 1=S8050_BASE 2=GND 3=RELAY_COIL_N
D1: 1=+5V 2=RELAY_COIL_N | K1: 1=AC_L 2=+5V 3=L_OUT 4=NC 5=RELAY_COIL_N
J2: 1=L_OUT 2=AC_N 3=PE | CN1B: 1=+5V 2=GND 3=PZEM_TX 4=PZEM_RX

## 6. He toa do (IMPORTANT)

- Y TANG LEN TREN trong EasyEDA Pro canvas.
- Pin co `rotation` = huong ra ngoai. Day dau phai la endpoint, khong bao gio
  chay qua pin khac.
- Netflag +5V/+3V3: ky hieu o TREN anchor (dang len). Netflag GND: ky hieu o
  DUOI anchor (dang xuong).
- `sch geometry` la nguon su that (component bbox + pin xy + wire segment).
  `schematic.read` / `sch list` co the stale.
- Netlist chuan: `sch connectivity` (co `issues`) + `python state.py check`.

## 7. Da hoan thanh

- [x] Callback PWR ve checkpoint goc (baseline sach)
- [x] Export `.epro2` baseline -> D:\Temp\eda\snap\baseline.epro2
- [x] Render tham chieu PNG/SVG PWR + MCU
