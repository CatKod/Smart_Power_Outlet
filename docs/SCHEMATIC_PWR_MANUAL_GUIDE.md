# HUONG DAN SUA SCHEMATIC PWR — tu lam thu cong trong EasyEDA Pro

Bang khoa hoc cua Gemini da duoc chua lai day. Tai lieu nay ghi lai **toa do
that** cua tung linh kien tren trang `PWR`, de ban lam theo ma khong can do lai.

> **Quan trong:** toa do duoi lay tu `sch geometry` (nguon su that cua EasyEDA),
> va **truc Y TANG LEN TREN**. Toa do cua ban co the lech vai don vi do EasyEDA
> hien thi tren man hinh khi zoom — dung do do cua rieng ban, nhung **do lech
> khong doi** (moi thu doi mot hang luon).

---

## 0. Ban do 4 khoi

Sheet PWR kich thuoc **2338 x 1652**. Title block (khung ten do an) nam o
**go cuoi duoi phai** (sheet `y 0..198`).

```
 +-------------------------------------------------------------+
 | TANG TREN                                                  |
 |  [KHOI 1] AC INPUT & PROTECTION   |  [KHOI 2] NGUON 5V/3.3V |
 |   J1 -> F1 -> RV1 -> CN1A        |  PS1 -> C1,C2 -> U3 -> C3,C4|
 +--------------------------+------+---------------------------+
 | TANG DUOI                |      |                           |
 |  [KHOI 3] LAI RELAY     |      |  [KHOI 4] RELAY + AC OUT  |
 |   RELAY_CTRL->R1->U2->R2 |      |   D1 + K1 -> J2            |
 |   ->Q1 (R15 keo xuong)   |      |   CN1B o go duoi phai     |
 +--------------------------+------+---------------------------+
```

---

## 1. Quy tac huong chan (DO BANG THUC NGHIEM tren EasyEDA 4.1.105)

| `rotation` | chan tro toi |
|---|---|
| `0` | **PHAI** |
| `90` | **XUONG** |
| `180` | **TRAI** |
| `270` | **LEN** |

`mirror:"x"` doi chieu ngang, `mirror:"y"` doi chieu doc.

**Ky hieu nguon** (netflag):
- `+5V` / `+3V3`: dat **o tren** dau cap -> ky hieu bay len tren, day noi tu duoi len.
- `GND`: dat **o duoi** dau cap -> ky hieu bay xuong duoi, day noi tu tren xuong.

---

## 2. Cac buoc sua (theo thu tu)

### Buoc A — Sua CN1A (lam cho khop PCB)

`CN1A` hien tai nam o `x=120`, day `AC_L`/`AC_N` cua no chay tu `120` sang
`180` -> **day chay qua body**, va PCB noi `CN1A.1=AC_L`, `CN1A.2=AC_N` nen
2 pin nay khong co net.

- Chon `CN1A` -> **Ctrl+X** -> **Ctrl+V** tai vi tri moi.
- Dat `x = 200`, `y = 520` (gia nguyên `y`).
- Kiem tra: 2 day cua no phai chay tu `200` sang `180` (khong qua body).

Sau buoc nay: **149/149 pin khop PCB, 0 mismatch.**

---

### Buoc B — Dung lai KHOI 2 (nguon 5V -> 3.3V)

Mau chuan PCB:
```
PS1  1=AC_L  2=AC_N  3=GND  4=+5V
U3   1=+5V   2=GND   3=+3V3  4=GND
C1   1=+5V   2=GND        C2  1=+5V  2=GND
C3   1=GND   2=+3V3       C4  1=GND  2=+3V3
```

Tu phai sang trai:

```
        +5V (netflag, dat TREN)
          |
   PS1.4--+----o----+----U3.1        U3.3 (ra +3V3) -> netflag +3V3 dat TREN
          |         |                  |
          |       C1.1  C2.1           C3.2  C4.2
          |         |  |                |    |
          |      (dung) (dung)       (dung)(dung)
          |         |  |                |    |
          +---GND---+--+---U3.2  U3.4--+----+
                     |                   |
        GND (netflag, dat DUOI)  -> netflag GND dat DUOI
```

Cu the can lam:

1. **Xoay C1, C2 dung doc** (`rotation = 90`). Sau khi xoay:
   - `C1.1` o tren (noi +5V), `C1.2` o duoi (noi GND).
   - `C2.1` o tren, `C2.2` o duoi.
   - Dat hai tu **cung chieu doc, song song nhau**, cach nhau ~40 don vi.
2. **Xoay C3, C4 dung doc** (`rotation = 90`):
   - `C3.1` o tren? **KHONG** — PCB quy dinh `C3.1=GND`, `C3.2=+3V3`.
     => can `C3.2` o tren (+3V3) va `C3.1` o duoi (GND).
     Cach lam: xoay `rotation = 90` roi `mirror:"y"` (hoac xoay 270) de
     **chan 2 len tren, chan 1 xuong duoi**.
   - Tuong tu `C4`.
3. **Keo U3 xuong giua** cho can bang: `U3` hien tai o `x=820,y=800`.
   - `U3.1` (vao +5V) o ben phai (`x=770`), `U3.3` (ra +3V3) o ben trai (`x=870`).
   - **NEN xoay U3 180 do** de `+5V` vao tu ben trai va `+3V3` ra ben phai
     (dong chay trai -> phai).
4. Netflag `+5V` cua U3: hien tai o `(710,810)`. Chuyen sang **tren** dau cap
   cua `U3.1` sau khi xoay.
5. Netflag `+3V3` cua U3: hien tai o `(930,810)`. Chuyen sang **tren** dau cap
   cua `U3.3` sau khi xoay.
6. Netflag GND cua U3: hien tai o `(820,730)` (co **hai** ban giong nhau o
   `820,730` — `25cd931b452d51a2` va `64f3c20c6dcd6e6e13`). Xoa mot ban,
   giu lai mot, va chuyen xuong **duoi** U3.

> **LUU Y:** `PS1.3` (GND) va `PS1.4` (+5V) hien dang noi bang 2 netflag
> dat o `(295,805)` va `(295,795)` — **cung x, khac y**. Sau khi xoay U3,
> day `AC_L`/`AC_N` tu PS1 sang U3 phai chay **khong cat nhau** va khong
> cham pin khac.

---

### Buoc C — Gom KHOI 3 (mach lai relay) thanh 1 hang ngang

Mau chuan PCB:
```
R1  1=RELAY_CTRL  2=PC817_AN
U2  1=PC817_AN  2=GND  3=PC817_EM  4=+5V
R2  1=PC817_EM  2=S8050_BASE
R15 1=S8050_BASE  2=GND
Q1  1=S8050_BASE  2=GND  3=RELAY_COIL_N
```

**Toa do moi** (Y len tren, tat ca tren hang `y = 1150` / `1130`):

| Linh kien | Pin | Toa do moi | Ghi chu |
|---|---|---|---|
| `netport RELAY_CTRL` | — | `(80, 1150)` | dau vao duy nhat |
| `R1` | 1 | `(180, 1150)` | ngang, `dy = -110` |
| `R1` | 2 | `(220, 1150)` | |
| `U2` | 1 (AN) | `(230, 1150)` | `dx=+80, dy=+40` |
| `U2` | 2 (CAT) | `(230, 1130)` | |
| `U2` | 3 (EMI) | `(320, 1130)` | |
| `U2` | 4 (COL) | `(320, 1150)` | |
| `R2` | 1 | `(380, 1130)` | `dx=-120, dy=-130` |
| `R2` | 2 | `(420, 1130)` | |
| `Q1` | 1 (B) | `(500, 1130)` | `dx=-305, dy=-130` |
| `Q1` | 2 (E) | `(530, 1110)` | **duoi** -> GND |
| `Q1` | 3 (C) | `(530, 1150)` | **tren** -> cuon relay |
| `R15` | 1 | `(460, 1190)` | **tren**, noi S8050_BASE |
| `R15` | 2 | `(460, 1230)` | **duoi**, noi GND |

> `Q1` hien tai da dung chuan roi (B trai, E xuong, C len) — **khong can xoay**,
> chi can **di chuyen**. `R15` phai **xoay 90 do** de dung doc (chan 1 tren,
> chan 2 duoi) sau do di chuyen `dx=-60, dy=-170`.

**Noi day truc tiep (KHONG netlabel giua):**
```
(80,1150) --RELAY_CTRL--> (180,1150) --R1--> (220,1150) --day--> (230,1150) AN
U2 CAT (230,1130) --xuong--> GND (netflag GND dat DUOI)
U2 EMI (320,1130) --day--> (380,1130) --R2--> (420,1130) --day--> (500,1130) B
Q1 E  (530,1110) --xuong--> GND (netflag GND dat DUOI)
R15 (460,1190) --len--> (460,1130)  [roi sang (420,1130) de noi vao net S8050_BASE]
R15 (460,1230) --xuong--> GND (netflag GND dat DUOI)
```

> **De xoa netlabel trung gian:** chon **chu** `PC817_AN` / `PC817_EM` /
> `S8050_BASE` / `RELAY_COIL_N` roi **Delete**. Net van giu ten dung
> (`PC817_AN`...), chi mat chu hien thi — **khong** lam doi netlist.

> **Canh chinh netlabel:** `R15.1` phai noi vao net `S8050_BASE` **giua**
> `R2.2` va `Q1.B`. Hay noi day ngang `(420,1130)->(500,1130)` roi tach
> `R15` vao mot nhanh rieng, hoac keo `R15` xuong tu **chinh** doan do.

---

### Buoc D — Gom KHOI 4 (relay + AC out + PZEM)

Mau chuan PCB:
```
D1  1=+5V  2=RELAY_COIL_N
K1  1=AC_L  2=+5V  3=L_OUT  4=NC  5=RELAY_COIL_N
J2  1=L_OUT  2=AC_N  3=PE
CN1B 1=+5V  2=GND  3=PZEM_TX  4=PZEM_RX
```

1. **K1**: hien tai `body x604..655, y499..540`.
   - `K1.2` (cuon, +5V) o `(615,490)` = **tren**
   - `K1.5` (cuon, RELAY_COIL_N) o `(615,550)` = **duoi**
   - `K1.3` (L_OUT) o `(645,490)` = **tren ben phai**
   - `K1.1` (AC_L) o `(595,520)` = **giua ben trai**
   - Di chuyen K1 sang **vung giua-phai** (x ~ 700-800), giu nguyen huong.
2. **D1** (flyback diode): **xoay 90 do** de dung doc, `D1.1` (Cathode) o
   **tren** noi `+5V`, `D1.2` (Anode) o **duoi** noi `RELAY_COIL_N`.
   Dat **canh cuon K1** (cung x voi `K1.2`/`K1.5`).
3. **Q1.3 (Collector)** `(530,1150)` noi len **cuon duoi** cua K1
   (`K1.5`).
4. **J2** dat ngay ben phai K1:
   - `K1.3` (L_OUT) -> `J2.1`
   - `AC_N` -> `J2.2`, `PE` -> `J2.3`
5. **CN1B** (header PZEM-004T): chuyen ve **go duoi phai** cua trang PWR.
   Giu nguyen 4 netlabel: `+5V`, `GND`, `PZEM_TX`, `PZEM_RX`.

---

### Buoc E — Chuyen R7 + C10 (mach reset ESP32) sang trang MCU

`U1.3` (EN) tren trang **MCU** nam o `(1815, 1195)`.

- `R7` (10k): chuyen sang MCU, dat **dung doc**, chan 1 (`+3V3`) o **tren**,
  chan 2 (`ESP_EN`) o **duoi**.
- `C10` (1uF): dat **dung doc**, chan 1 (`ESP_EN`) o **tren**, chan 2 (GND) o
  **duoi**.
- Netflag `+3V3` o tren, netflag `GND` o duoi.
- `ESP_EN` noi truc tiep voi `U1.3`.

---

### Buoc F — Ve khung phan khoi + tieu de

- Dung `Rectangle` voi net **dashed**, mau xam hoac xanh nhat, ke khung
  bao quanh tung khoi.
- Dung `Text` (co chu lon, in dam, mau xanh duong) dat ten **phia tren** khung:
  1. `1. AC INPUT & PROTECTION`
  2. `2. POWER SUPPLY (5V -> 3.3V)`
  3. `3. RELAY DRIVER`
  4. `4. RELAY & AC OUTPUT / PZEM-004T`
- Canh thang hang: chon C1+C2 roi Align giong nhau; tuong tu C3+C4.

---

## 3. Kiem tra sau moi buoc

| Cong cu | Lenh | Tien ich |
|---|---|---|
| Khop PCB | `python D:\Temp\eda\fr\state.py check` | `149/149, 0 mismatch` |
| Phan hoach net | `python D:\Temp\eda\fr\partcheck.py` | `ALL PARTITION CHECKS PASSED` |
| Short | `easyeda sch bridge-check` | 0 bridge |
| DRC | `easyeda sch drc` | 0 error |
| Hinh anh | `easyeda sch export-image --out D:\Temp\eda\snap\x.png` | soi mat bang mat |

> `partcheck.py` kiem tra **phan hoach** (pin nao cung net) thay vi so **ten**
> net, vi khi xoa netlabel EasyEDA doi ten net tu dong.

---

## 4. Canh bao khi ve day

1. **EasyEDA tu gop wire collinear.** Hai doan cung x hoac cung y, **dung dau
   cham nhau** hoac **mot doan chay qua pin/body khac** -> bi gop thanh mot
   -> **short**. Moi net nen co **kenh x rieng**, tranh chay qua pin khac.
2. Day phai **bat dau hoac ket thuc** dung tai chan, khong chay xuyen qua
   body linh kien.
3. Netflag `+V` dat **tren**, `GND` dat **duoi**.
4. Moi lan ghi -> EasyEDA tu tao **checkpoint**. Rollback:
   `easyeda sch checkpoint restore <id>`
   (checkpoint goc cua PWR: `20261130T152804396105500-82cc`).

---

## 5. Trang thai hien tai (sau rollback)

- PWR: **147/149** pin khop PCB, 0 mismatch. Thieu `CN1A.1 = AC_L` va
  `CN1A.2 = AC_N` (Buoc A chua lam).
- 4 netlabel trung gian **da co lai** (rollback ve nguyen trang).
- R7/C10 van o trang PWR (Buoc E chua lam).
- C1..C4 van nam ngang (Buoc B chua lam).

---

## 6. Ghi chu ve CN1A (Buoc A) — de sua khong that thoai

`CN1A` **khong** phai la component that: `CN1A` la **header 2 pin**, body
`x 109.5..130.5`, chân o `x=100` (trai body).

O trang goc, day `AC_L`/`AC_N` cua no bat dau tu `x=120` — **ben trong body**
-> EasyEDA bao loi `wire-through-body` va **2 pin AC khong co net**
(147/149).

**Khong the ve day moi tu x=100** cung bi chan: `sch wire` tu choi
vi doan do cham body.

**Cach sua dung (da kiem chua):**
1. Chon `CN1A` -> **Ctrl+X**, dan lai tai `x = 200`, `y = 520`.
   Luc nay chân o `x=200`, body o `209.5..230.5` -> chân **ngoài** body.
2. Xoa 2 day cu (chay `120 -> 180`).
3. Ve day moi `AC_L`: `(200,525) -> (180,525)`; `AC_N`: `(200,515) -> (180,515)`.

Ket qua: **149/149 pin khop PCB, 0 mismatch.**

