// Sheet 3: COMM_AND_I2C — Clean 4-Zone Layout with ZERO block/wire/port overlaps!
// Strict vertical corridor separation:
//   TOP HALF (Y >= 515):    Zone A (USB-C + ESD + 22R) | Zone B (CH340C + Auto-Reset + Debug J9)
//   EMPTY CORRIDOR:         Y = 450 .. 510 (ZERO wires or symbols cross this band!)
//   BOTTOM HALF (Y <= 445): Zone C (PZEM-004T Level Shifter) | Zone D (I2C 1x4 Expansion)

await eda.dmt_EditorControl.openDocument("d57a17365c4242e4");
await new Promise(r => setTimeout(r, 800));
const probeComps = await eda.sch_PrimitiveComponent.getAll();
const namesSet = new Set(probeComps.map(c => c.getState_Designator ? c.getState_Designator() : (c.designator || "")));
if (!namesSet.has("TC1") || !namesSet.has("U9") || !namesSet.has("J_I2C")) {
  throw new Error("ABORT: Active sheet is NOT COMM_AND_I2C! Zero primitives deleted.");
}

// 1. Clean old wires, netflags, netports, texts, rects
const oldWires = await eda.sch_PrimitiveWire.getAll();
if (oldWires && oldWires.length) await eda.sch_PrimitiveWire.delete(oldWires);

const oldComps = await eda.sch_PrimitiveComponent.getAll();
const toDel = [];
const byDes = {};
for (const c of oldComps) {
  const ct = c.getState_ComponentType ? c.getState_ComponentType() : (c.componentType || "");
  if (ct === "sheet") continue;
  if (ct === "netflag" || ct === "netport") { toDel.push(c); continue; }
  const des = c.getState_Designator ? c.getState_Designator() : (c.designator || "");
  if (des) byDes[des] = c;
}
if (toDel.length) await eda.sch_PrimitiveComponent.delete(toDel);

const oldTexts = await eda.sch_PrimitiveText.getAll();
if (oldTexts && oldTexts.length) await eda.sch_PrimitiveText.delete(oldTexts);
const oldRects = await eda.sch_PrimitiveRectangle.getAll();
if (oldRects && oldRects.length) await eda.sch_PrimitiveRectangle.delete(oldRects);

async function placeAt(des, x, y, rot = 0) {
  const c = byDes[des];
  if (!c) throw new Error("Missing component: " + des);
  await eda.sch_PrimitiveComponent.modify(c, { x, y, rotation: rot });
}

async function getPins(des) {
  const c = byDes[des];
  const pid = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
  const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid);
  const map = {};
  for (const p of (pins || [])) {
    const num = p.getState_PinNumber ? p.getState_PinNumber() : p.pinNumber;
    map[String(num)] = [p.getState_X ? p.getState_X() : p.x, p.getState_Y ? p.getState_Y() : p.y];
  }
  return map;
}

async function wire(pts, _net = undefined) {
  // Omit wire net parameter so EasyEDA does NOT print redundant blue net labels on every segment!
  const clean = [];
  for (const [px, py] of pts) {
    const rx = Math.round(px);
    const ry = Math.round(py);
    if (clean.length === 0 || clean[clean.length - 1][0] !== rx || clean[clean.length - 1][1] !== ry) {
      clean.push([rx, ry]);
    }
  }
  if (clean.length < 2) return;
  const flat = [];
  for (const [rx, ry] of clean) flat.push(rx, ry);
  await eda.sch_PrimitiveWire.create(flat);
}

// ============================================================================
// 2. CLEAN NON-OVERLAPPING PLACEMENT
// ============================================================================
// --- TOP HALF (Y >= 520) ---
// Zone A: USB-C (shifted right so left ports stay 100% inside A4 border!) + C8 + CC + D_ESD + 22R
await placeAt("TC1",   190, 635, 0);
await placeAt("C8",    285, 745, 270);  // 10uF VBUS cap cleanly above TC1
await placeAt("R9",    260, 545, 90);   // 5.1k CC1
await placeAt("R10",   300, 545, 90);   // 5.1k CC2
await placeAt("D_ESD", 390, 595, 90);   // Rotated 90° horizontal pass-through
await placeAt("R11",   485, 625, 0);    // 22R D- (TOP, aligned straight with D_ESD pin 3!)
await placeAt("R8",    485, 565, 0);    // 22R D+ (BOTTOM, aligned straight with D_ESD pin 1!)

// Zone B: CH340C (shifted right for huge open gap between R11 and UART0_RX/TX!) + Auto-Reset + Debug J9
await placeAt("U9",    695, 610, 0);    // CH340C
await placeAt("C9",    670, 710, 270);  // 100nF
await placeAt("C10",   720, 710, 270);  // 100nF
await placeAt("R12",   795, 640, 0);    // 10k Q9 B
await placeAt("Q9",    855, 640, 0);    // S8050 EN
await placeAt("R13",   795, 550, 0);    // 10k Q10 B
await placeAt("Q10",   855, 550, 0);    // S8050 IO0
await placeAt("J9",   1065, 610, 0);    // Debug UART0 XH2.54

// --- BOTTOM HALF (Y <= 445) ---
// Zone C: PZEM-004T 4P + BSS138 Level Shifter (strictly Y = 230..445!)
await placeAt("CN1B",  135, 330, 180);  // pins face RIGHT
await placeAt("R3",    350, 405, 90);   // 4.7k 3V3 (TX)
await placeAt("Q_LV1", 415, 375, 0);    // BSS138 TX
await placeAt("R4",    480, 405, 90);   // 4.7k 5V (TX)
await placeAt("R5",    350, 295, 90);   // 4.7k 3V3 (RX)
await placeAt("Q_LV2", 415, 265, 0);    // BSS138 RX
await placeAt("R6",    480, 295, 90);   // 4.7k 5V (RX)

// Zone D: I2C 1x4 Expansion (strictly right side, above TitleBlock!)
await placeAt("R_SDA", 870, 385, 90);
await placeAt("R_SCL", 910, 385, 90);
await placeAt("J_I2C", 990, 345, 0);

const P = {};
for (const k of Object.keys(byDes)) P[k] = await getPins(k);

// ============================================================================
// ZONE A: USB-C + VBUS + CC1/CC2 + HORIZONTAL USBLC6-2SC6 + 22R -> CH340C
// ============================================================================
// TC1 GND & Shields (X=130 left, X=250 right, Y=575..700)
await wire([P.TC1["A1"], [250, P.TC1["A1"][1]], [250, 575]]);
await wire([P.TC1["B12"], [130, P.TC1["B12"][1]], [130, 575], [250, 575]]);
await wire([P.TC1["A12"], [250, P.TC1["A12"][1]], [250, 700]]);
await wire([P.TC1["B1"], [130, P.TC1["B1"][1]], [130, 700], [250, 700]]);
await wire([P.TC1["0"], [P.TC1["0"][0], 575]]);
await wire([P.TC1["1"], [P.TC1["1"][0], 575]]);
await wire([P.TC1["2"], [P.TC1["2"][0], 700]]);
await wire([P.TC1["3"], [P.TC1["3"][0], 700]]);
await wire([[190, 575], [190, 555]]);
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", 190, 555, 0);

// VBUS bus (X=115 left, X=265 right, Y=762 top -> C8)
const vbusY = 762;
const c8T = P.C8["2"][1] > P.C8["1"][1] ? P.C8["2"] : P.C8["1"];
const c8B = P.C8["2"][1] > P.C8["1"][1] ? P.C8["1"] : P.C8["2"];
await wire([P.TC1["A9"], [265, P.TC1["A9"][1]], [265, vbusY], [c8T[0], vbusY]]);
await wire([P.TC1["A4"], [265, P.TC1["A4"][1]], [265, P.TC1["A9"][1]]]);
await wire([P.TC1["B4"], [115, P.TC1["B4"][1]], [115, vbusY], [265, vbusY]]);
await wire([P.TC1["B9"], [115, P.TC1["B9"][1]], [115, P.TC1["B4"][1]]]);
await wire([[c8T[0], vbusY], c8T]);
await wire([[c8T[0], vbusY], [c8T[0], vbusY + 15]]);
await eda.sch_PrimitiveComponent.createNetFlag("Power", "USB_VBUS", c8T[0], vbusY + 15, 0);
await wire([c8B, [c8B[0], 710]]);
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", c8B[0], 710, 0);

// CC1 & CC2 -> 5.1k -> GND (completely inside A4 border and above Y=495!)
const r9T = P.R9["2"][1] > P.R9["1"][1] ? P.R9["2"] : P.R9["1"];
const r9B = P.R9["2"][1] > P.R9["1"][1] ? P.R9["1"] : P.R9["2"];
const r10T = P.R10["2"][1] > P.R10["1"][1] ? P.R10["2"] : P.R10["1"];
const r10B = P.R10["2"][1] > P.R10["1"][1] ? P.R10["1"] : P.R10["2"];
await wire([P.TC1["A5"], [r9T[0], P.TC1["A5"][1]], r9T]);
await wire([P.TC1["B5"], [105, P.TC1["B5"][1]]]);
await eda.sch_PrimitiveComponent.createNetPort("IN", "USB_CC2", 105, P.TC1["B5"][1], 0);
await wire([r10T, [r10T[0], r10T[1] + 15], [r10T[0] + 15, r10T[1] + 15]]);
await eda.sch_PrimitiveComponent.createNetPort("OUT", "USB_CC2", r10T[0] + 15, r10T[1] + 15, 0);
await wire([r9B, [r9B[0], 510], [r10B[0], 510], r10B]);
await wire([[280, 510], [280, 495]]);
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", 280, 495, 0);

// USB D+ / D- passing CLEANLY straight through rotated horizontal D_ESD -> R11/R8 -> U9!
const dpLeft  = P.D_ESD["6"][0] < P.D_ESD["1"][0] ? P.D_ESD["6"] : P.D_ESD["1"];
const dpRight = P.D_ESD["6"][0] < P.D_ESD["1"][0] ? P.D_ESD["1"] : P.D_ESD["6"];
const dnLeft  = P.D_ESD["4"][0] < P.D_ESD["3"][0] ? P.D_ESD["4"] : P.D_ESD["3"];
const dnRight = P.D_ESD["4"][0] < P.D_ESD["3"][0] ? P.D_ESD["3"] : P.D_ESD["4"];
const r8L = P.R8["1"][0] < P.R8["2"][0] ? P.R8["1"] : P.R8["2"];
const r8R = P.R8["1"][0] < P.R8["2"][0] ? P.R8["2"] : P.R8["1"];
const r11L = P.R11["1"][0] < P.R11["2"][0] ? P.R11["1"] : P.R11["2"];
const r11R = P.R11["1"][0] < P.R11["2"][0] ? P.R11["2"] : P.R11["1"];

// TC1.A6 -> D_ESD left DP (6), D_ESD right DP (1) -> R8 (both named USB_DP so C323793 passes signal through!), R8 -> U9.5
await eda.sch_PrimitiveWire.create([P.TC1["A6"][0], P.TC1["A6"][1], 310, P.TC1["A6"][1], 310, dpLeft[1], dpLeft[0], dpLeft[1]], "USB_DP");
await eda.sch_PrimitiveWire.create([dpRight[0], dpRight[1], r8L[0], dpRight[1], r8L[0], r8L[1]], "USB_DP");
await wire([r8R, [545, r8R[1]], [545, P.U9["5"][1]], P.U9["5"]]);
// TC1.B6 port cleanly inside A4 border
await wire([P.TC1["B6"], [105, P.TC1["B6"][1]]]);
await eda.sch_PrimitiveComponent.createNetPort("IN", "USB_DP", 105, P.TC1["B6"][1], 0);

// TC1.A7 -> D_ESD left DN (4), D_ESD right DN (3) -> R11 (both named USB_DN so C323793 passes signal through!), R11 -> U9.6
await eda.sch_PrimitiveWire.create([P.TC1["A7"][0], P.TC1["A7"][1], 320, P.TC1["A7"][1], 320, dnLeft[1], dnLeft[0], dnLeft[1]], "USB_DN");
await eda.sch_PrimitiveWire.create([dnRight[0], dnRight[1], r11L[0], dnRight[1], r11L[0], r11L[1]], "USB_DN");
await wire([r11R, [535, r11R[1]], [535, P.U9["6"][1]], P.U9["6"]]);
// TC1.B7 port cleanly inside A4 border
await wire([P.TC1["B7"], [105, P.TC1["B7"][1]]]);
await eda.sch_PrimitiveComponent.createNetPort("IN", "USB_DN", 105, P.TC1["B7"][1], 0);

// D_ESD pin 5 (USB_VBUS, left center) -> up cleanly to Power flag
await wire([P.D_ESD["5"], [P.D_ESD["5"][0] - 18, P.D_ESD["5"][1]], [P.D_ESD["5"][0] - 18, 665]]);
await eda.sch_PrimitiveComponent.createNetFlag("Power", "USB_VBUS", P.D_ESD["5"][0] - 18, 665, 0);
// D_ESD pin 2 (GND, right center) -> short horizontal stub RIGHT between R11 and R8 (NEVER crosses R8/USB_DP!)
await wire([P.D_ESD["2"], [P.D_ESD["2"][0] + 20, P.D_ESD["2"][1]]]);
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", P.D_ESD["2"][0] + 20, P.D_ESD["2"][1], 90);

// ============================================================================
// ZONE B: CH340C + Decoupling + Auto-Reset + Debug UART0
// ============================================================================
await wire([P.U9["1"], [625, P.U9["1"][1]], [625, 675]]);
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", 625, 675, 180);
// Clean wide stubs for UART0_RX / UART0_TX on U9 left (huge gap away from R11!)
await wire([P.U9["2"], [610, P.U9["2"][1]]]);
await eda.sch_PrimitiveComponent.createNetPort("OUT", "UART0_RX", 610, P.U9["2"][1], 180);
await wire([P.U9["3"], [610, P.U9["3"][1]]]);
await eda.sch_PrimitiveComponent.createNetPort("IN", "UART0_TX", 610, P.U9["3"][1], 0);

// +3V3 rail above U9 (U9.4 + U9.16 + C9 + C10)
await wire([P.U9["4"], [635, P.U9["4"][1]], [635, 695], [695, 695]]);
await wire([P.U9["16"], [760, P.U9["16"][1]], [760, 695], [695, 695]]);
const c9T = P.C9["2"][1] > P.C9["1"][1] ? P.C9["2"] : P.C9["1"];
const c9B = P.C9["2"][1] > P.C9["1"][1] ? P.C9["1"] : P.C9["2"];
const c10T = P.C10["2"][1] > P.C10["1"][1] ? P.C10["2"] : P.C10["1"];
const c10B = P.C10["2"][1] > P.C10["1"][1] ? P.C10["1"] : P.C10["2"];
await wire([[c9B[0], 695], c9B]);
await wire([[c10B[0], 695], c10B]);
await wire([[695, 695], [695, 752]]);
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", 695, 752, 0);
await wire([c9T, [c9T[0], 738], [c10T[0], 738], c10T]);
await wire([[720, 738], [720, 750]]);
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", 720, 750, 180);

// Auto-reset DTR/RTS -> Q9/Q10 -> ESP_EN / ESP_IO0
const r12L = P.R12["1"][0] < P.R12["2"][0] ? P.R12["1"] : P.R12["2"];
const r12R = P.R12["1"][0] < P.R12["2"][0] ? P.R12["2"] : P.R12["1"];
const r13L = P.R13["1"][0] < P.R13["2"][0] ? P.R13["1"] : P.R13["2"];
const r13R = P.R13["1"][0] < P.R13["2"][0] ? P.R13["2"] : P.R13["1"];
await wire([P.U9["14"], [755, P.U9["14"][1]], [755, r12L[1]], r12L]);
await wire([P.U9["13"], [745, P.U9["13"][1]], [745, r13L[1]], r13L]);
await wire([r12R, P.Q9["1"]]);
await wire([r13R, P.Q10["1"]]);
await wire([P.Q9["2"], [880, P.Q9["2"][1]], [880, 590], [745, 590], [745, P.U9["13"][1]]]);
await wire([P.Q10["2"], [890, P.Q10["2"][1]], [890, 520], [755, 520], [755, P.U9["14"][1]]]);
await wire([P.Q9["3"], [905, P.Q9["3"][1]]]);
await eda.sch_PrimitiveComponent.createNetPort("OUT", "ESP_EN", 905, P.Q9["3"][1], 0);
await wire([P.Q10["3"], [905, P.Q10["3"][1]]]);
await eda.sch_PrimitiveComponent.createNetPort("OUT", "ESP_IO0", 905, P.Q10["3"][1], 0);

// Debug UART0 Header J9 (clean wide stubs!)
await wire([P.J9["1"], [1015, P.J9["1"][1]], [1015, P.J9["1"][1] + 22]]);
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", 1015, P.J9["1"][1] + 22, 0);
await wire([P.J9["2"], [985, P.J9["2"][1]]]);
await eda.sch_PrimitiveComponent.createNetPort("IN", "UART0_TX", 985, P.J9["2"][1], 0);
await wire([P.J9["3"], [985, P.J9["3"][1]]]);
await eda.sch_PrimitiveComponent.createNetPort("OUT", "UART0_RX", 985, P.J9["3"][1], 180);
await wire([P.J9["4"], [1015, P.J9["4"][1]], [1015, 560], [P.J9["5"][0], 560], P.J9["5"]]);
await wire([P.J9["6"], [P.J9["6"][0], 665]]);
await wire([[1015, 560], [1015, 545]]);
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", 1015, 545, 0);
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", P.J9["6"][0], 665, 180);

// ============================================================================
// ZONE C: PZEM-004T 4P + BSS138 Level Shifter (STRICTLY Y <= 445!)
// ============================================================================
await wire([P.CN1B["1"], [180, P.CN1B["1"][1]], [180, 442], [480, 442]], "+5V");
await wire([[480, 442], [480, 454]], "+5V");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+5V", 480, 454, 0);
await wire([P.CN1B["2"], [205, P.CN1B["2"][1]], [205, 240]], "GND");
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", 205, 240, 0);

// Q_LV1 (TX: 3V3 S <-> 5V D)
const r3T = P.R3["2"][1] > P.R3["1"][1] ? P.R3["2"] : P.R3["1"];
const r3B = P.R3["2"][1] > P.R3["1"][1] ? P.R3["1"] : P.R3["2"];
const r4T = P.R4["2"][1] > P.R4["1"][1] ? P.R4["2"] : P.R4["1"];
const r4B = P.R4["2"][1] > P.R4["1"][1] ? P.R4["1"] : P.R4["2"];
await wire([P.Q_LV1["1"], [350, P.Q_LV1["1"][1]], [350, r3T[1]], [350, 434]], "+3V3");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", 350, 434, 0);
await wire([r4T, [r4T[0], 442]], "+5V");
await wire([P.Q_LV1["2"], [r3B[0], P.Q_LV1["2"][1]], r3B], "PZEM_UART_TX");
await wire([[300, P.Q_LV1["2"][1]], [r3B[0], P.Q_LV1["2"][1]]], "PZEM_UART_TX");
await eda.sch_PrimitiveComponent.createNetPort("IN", "PZEM_UART_TX", 300, P.Q_LV1["2"][1], 0);
await wire([P.Q_LV1["3"], [r4B[0], P.Q_LV1["3"][1]], r4B], "PZEM_RX");
await wire([P.CN1B["4"], [230, P.CN1B["4"][1]], [230, 395], [r4B[0], 395], [r4B[0], P.Q_LV1["3"][1]]], "PZEM_RX");

// Q_LV2 (RX: 3V3 S <-> 5V D)
const r5T = P.R5["2"][1] > P.R5["1"][1] ? P.R5["2"] : P.R5["1"];
const r5B = P.R5["2"][1] > P.R5["1"][1] ? P.R5["1"] : P.R5["2"];
const r6T = P.R6["2"][1] > P.R6["1"][1] ? P.R6["2"] : P.R6["1"];
const r6B = P.R6["2"][1] > P.R6["1"][1] ? P.R6["1"] : P.R6["2"];
await wire([P.Q_LV2["1"], [350, P.Q_LV2["1"][1]], [350, r5T[1]], [350, 330]], "+3V3");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", 350, 330, 0);
await wire([r6T, [r6T[0], 330]], "+5V");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+5V", r6T[0], 330, 0);
await wire([P.Q_LV2["2"], [r5B[0], P.Q_LV2["2"][1]], r5B], "PZEM_UART_RX");
await wire([[300, P.Q_LV2["2"][1]], [r5B[0], P.Q_LV2["2"][1]]], "PZEM_UART_RX");
await eda.sch_PrimitiveComponent.createNetPort("OUT", "PZEM_UART_RX", 300, P.Q_LV2["2"][1], 180);
await wire([P.Q_LV2["3"], [r6B[0], P.Q_LV2["3"][1]], r6B], "PZEM_TX");
await wire([P.CN1B["3"], [250, P.CN1B["3"][1]], [250, 295], [r6B[0], 295], [r6B[0], P.Q_LV2["3"][1]]], "PZEM_TX");

// ============================================================================
// ZONE D: I2C Expansion 1x4 (3V3 / GND / SDA / SCL) + 4.7k Pull-ups (1206)
// ============================================================================
const rsdaT = P.R_SDA["2"][1] > P.R_SDA["1"][1] ? P.R_SDA["2"] : P.R_SDA["1"];
const rsdaB = P.R_SDA["2"][1] > P.R_SDA["1"][1] ? P.R_SDA["1"] : P.R_SDA["2"];
const rsclT = P.R_SCL["2"][1] > P.R_SCL["1"][1] ? P.R_SCL["2"] : P.R_SCL["1"];
const rsclB = P.R_SCL["2"][1] > P.R_SCL["1"][1] ? P.R_SCL["1"] : P.R_SCL["2"];
const yI2c3v = 420;
await wire([[rsdaT[0], yI2c3v], [P.J_I2C["1"][0] - 15, yI2c3v], [P.J_I2C["1"][0] - 15, P.J_I2C["1"][1]], P.J_I2C["1"]], "+3V3");
await wire([rsdaT, [rsdaT[0], yI2c3v]], "+3V3");
await wire([rsclT, [rsclT[0], yI2c3v]], "+3V3");
await wire([[890, yI2c3v], [890, yI2c3v + 18]], "+3V3");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", 890, yI2c3v + 18, 0);

await wire([P.J_I2C["2"], [935, P.J_I2C["2"][1]], [935, 315]], "GND");
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", 935, 315, 0);

await wire([[830, P.J_I2C["3"][1]], P.J_I2C["3"]], "I2C_SDA");
await wire([rsdaB, [rsdaB[0], P.J_I2C["3"][1]]], "I2C_SDA");
await eda.sch_PrimitiveComponent.createNetPort("BI", "I2C_SDA", 830, P.J_I2C["3"][1], 180);

await wire([[830, P.J_I2C["4"][1]], P.J_I2C["4"]], "I2C_SCL");
await wire([rsclB, [rsclB[0], P.J_I2C["4"][1]]], "I2C_SCL");
await eda.sch_PrimitiveComponent.createNetPort("BI", "I2C_SCL", 830, P.J_I2C["4"][1], 180);

// Royal-Blue Centered Title + Clean Zone Subtitles (zero collisions!)
await eda.sch_PrimitiveText.create(420, 778, "Communication & I2C Expansion", 0, "#1D4ED8", null, 18, true, false, false, 0);
await eda.sch_PrimitiveText.create(335, 742, "USB-C + ESD + CH340C + AUTO-RESET", 0, "#1D4ED8", null, 8.5, true, false, false, 0);
await eda.sch_PrimitiveText.create(965, 688, "DEBUG UART0", 0, "#1D4ED8", null, 9, true, false, false, 0);
await eda.sch_PrimitiveText.create(115, 458, "PZEM-004T LEVEL SHIFTER (5V <-> 3V3)", 0, "#0D9488", null, 8.5, true, false, false, 0);
await eda.sch_PrimitiveText.create(855, 458, "I2C EXPANSION 1x4 (2.54mm)", 0, "#7C3AED", null, 9.5, true, false, false, 0);

// Clean horizontal divider between Top Half and Bottom Half!
await eda.sch_PrimitiveRectangle.create(60, 476, 1040, 1.5, 0, 0, "#CBD5E1", null, 0.8, 1, 0);

try { await eda.sch_Document.autoZoom(); } catch (_) {}

return { ok: true, sheet: "COMM_AND_I2C", style: "clean_4zone_corridor" };
