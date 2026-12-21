// Sheet 5: MCU_ESP32S3 — Textbook real orthogonal wiring
// Styled after reference PDF Page 13 (MCU.SchDoc)

// Ensure exact active sheet is MCU_ESP32S3 BEFORE deleting anything!
await eda.dmt_EditorControl.openDocument("7688e5268dd3ee50");
await new Promise(r => setTimeout(r, 800));
// Safety guard: verify active sheet REALLY has U1 BEFORE deleting anything!
const probeComps = await eda.sch_PrimitiveComponent.getAll();
const hasU1 = probeComps.some(c => (c.getState_Designator ? c.getState_Designator() : (c.designator || "")) === "U1");
if (!hasU1) {
  throw new Error("ABORT: Active sheet is NOT MCU_ESP32S3 (U1 not found)! Zero primitives deleted.");
}

// 1. Delete old wires, netflags, netports, and decorative texts/rects (keep real components & sheet!)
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
  const flat = [];
  for (const [px, py] of pts) flat.push(px, py);
  await eda.sch_PrimitiveWire.create(flat);
}

// 2. Clean layout matching MCU.SchDoc
await placeAt("U1",        475, 500, 0);    // ESP32-S3-WROOM-1-N16R8
await placeAt("C11",       135, 635, 270);  // 10uF 1206
await placeAt("C12",       190, 635, 270);  // 100nF 1206
await placeAt("R7",        135, 520, 90);   // 10k EN pull-up
await placeAt("C13",       195, 455, 270);  // 100nF EN delay
await placeAt("SW2",       125, 455, 0);    // RESET button (EN)
await placeAt("R14",       135, 345, 90);   // 10k IO0 pull-up
await placeAt("SW1",       125, 280, 0);    // BOOT button (IO0)
await placeAt("J_EXP_SIG", 845, 500, 0);    // Row 1: Unused GPIOs
await placeAt("J_EXP_GND", 955, 500, 0);    // Row 2: GND bus x16
await placeAt("J_EXP_3V3",1065, 500, 0);    // Row 3: +3V3 bus x16

const P = {};
for (const k of Object.keys(byDes)) P[k] = await getPins(k);

// 3. Decoupling cap bank (C11, C12) — single +3V3 top bar & single GND bottom bar
const yDecTop = 670;
const yDecBot = 600;
const c11T = P.C11["2"][1] > P.C11["1"][1] ? P.C11["2"] : P.C11["1"];
const c11B = P.C11["2"][1] > P.C11["1"][1] ? P.C11["1"] : P.C11["2"];
const c12T = P.C12["2"][1] > P.C12["1"][1] ? P.C12["2"] : P.C12["1"];
const c12B = P.C12["2"][1] > P.C12["1"][1] ? P.C12["1"] : P.C12["2"];
await wire([[c11T[0], yDecTop], [c12T[0], yDecTop]], "+3V3");
await wire([[c11T[0], yDecTop], c11T], "+3V3");
await wire([[c12T[0], yDecTop], c12T], "+3V3");
await wire([[162, yDecTop], [162, yDecTop + 20]], "+3V3");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", 162, yDecTop + 20, 0);
await wire([[c11B[0], yDecBot], [c12B[0], yDecBot]], "GND");
await wire([[c11B[0], yDecBot], c11B], "GND");
await wire([[c12B[0], yDecBot], c12B], "GND");
await wire([[162, yDecBot], [162, yDecBot - 15]], "GND");
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", 162, yDecBot - 15, 0);

// 4. EN / RESET RC Circuit (R7 + C13 + SW2 wired cleanly to ESP_EN)
const r7T = P.R7["2"][1] > P.R7["1"][1] ? P.R7["2"] : P.R7["1"];
const r7B = P.R7["2"][1] > P.R7["1"][1] ? P.R7["1"] : P.R7["2"];
const c13T = P.C13["2"][1] > P.C13["1"][1] ? P.C13["2"] : P.C13["1"];
const c13B = P.C13["2"][1] > P.C13["1"][1] ? P.C13["1"] : P.C13["2"];
await wire([r7T, [r7T[0], r7T[1] + 20]], "+3V3");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", r7T[0], r7T[1] + 20, 0);
await wire([r7B, [r7B[0], 490], [235, 490]], "ESP_EN");
await wire([[c13T[0], 490], c13T], "ESP_EN");
await wire([P.SW2["1"], [P.SW2["1"][0] - 10, P.SW2["1"][1]], [P.SW2["1"][0] - 10, 490], [r7B[0], 490]], "ESP_EN");
await eda.sch_PrimitiveComponent.createNetPort("OUT", "ESP_EN", 235, 490, 0);
await wire([c13B, [c13B[0], 420], [P.SW2["2"][0], 420], P.SW2["2"]], "GND");
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", 180, 405, 0);
await wire([[180, 420], [180, 405]], "GND");

// 5. IO0 / BOOT Circuit (R14 + SW1 wired cleanly to ESP_IO0)
const r14T = P.R14["2"][1] > P.R14["1"][1] ? P.R14["2"] : P.R14["1"];
const r14B = P.R14["2"][1] > P.R14["1"][1] ? P.R14["1"] : P.R14["2"];
await wire([r14T, [r14T[0], r14T[1] + 20]], "+3V3");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", r14T[0], r14T[1] + 20, 0);
await wire([r14B, [r14B[0], 315], [235, 315]], "ESP_IO0");
await wire([P.SW1["1"], [P.SW1["1"][0] - 10, P.SW1["1"][1]], [P.SW1["1"][0] - 10, 315], [r14B[0], 315]], "ESP_IO0");
await eda.sch_PrimitiveComponent.createNetPort("OUT", "ESP_IO0", 235, 315, 0);
await wire([P.SW1["2"], [P.SW1["2"][0] + 15, P.SW1["2"][1]], [P.SW1["2"][0] + 15, 255]], "GND");
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", P.SW1["2"][0] + 15, 255, 0);

// 6. ESP32-S3 Power & GND (single clean flag per rail)
await wire([P.U1["1"], [P.U1["1"][0] - 35, P.U1["1"][1]], [P.U1["1"][0] - 35, P.U1["1"][1] + 25]], "GND");
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", P.U1["1"][0] - 35, P.U1["1"][1] + 25, 180);
await wire([P.U1["2"], [P.U1["2"][0] - 55, P.U1["2"][1]], [P.U1["2"][0] - 55, P.U1["2"][1] + 20]], "+3V3");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", P.U1["2"][0] - 55, P.U1["2"][1] + 20, 0);
// Tie U1:40 and U1:41 together on a single right-side GND stub (clear of 58px GPIO1 stub!)
await wire([P.U1["40"], [P.U1["40"][0] + 75, P.U1["40"][1]], [P.U1["40"][0] + 75, P.U1["41"][1]], P.U1["41"]], "GND");
await wire([[P.U1["40"][0] + 75, P.U1["41"][1]], [P.U1["40"][0] + 75, P.U1["41"][1] + 20]], "GND");
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", P.U1["40"][0] + 75, P.U1["41"][1] + 20, 180);

// 7. ESP32-S3 Signal Net Ports (IN vs OUT/BI exact outward rotation -> ZERO text on U1 pins!)
async function portLeft(pin, net, dir = "BI", stub = 58) {
  const [px, py] = P.U1[String(pin)];
  await wire([[px, py], [px - stub, py]]);
  const rot = (dir === "IN") ? 0 : 180;
  await eda.sch_PrimitiveComponent.createNetPort(dir, net, px - stub, py, rot);
}
async function portRight(pin, net, dir = "BI", stub = 58) {
  const [px, py] = P.U1[String(pin)];
  await wire([[px, py], [px + stub, py]]);
  const rot = (dir === "IN") ? 180 : 0;
  await eda.sch_PrimitiveComponent.createNetPort(dir, net, px + stub, py, rot);
}
async function portBot(pin, net, dir = "BI", stub = 48) {
  const [px, py] = P.U1[String(pin)];
  await wire([[px, py], [px, py - stub]], net);
  await eda.sch_PrimitiveComponent.createNetPort(dir, net, px, py - stub, 270);
}

// Left side pins
await portLeft(3,  "ESP_EN",       "IN",  35);
await portLeft(4,  "RELAY1_CTRL",  "OUT", 35);
await portLeft(5,  "RELAY2_CTRL",  "OUT", 35);
await portLeft(6,  "RELAY3_CTRL",  "OUT", 35);
await portLeft(7,  "GPIO7",        "BI",  35);
await portLeft(8,  "GPIO15",       "BI",  35);
await portLeft(9,  "GPIO16",       "BI",  35);
await portLeft(10, "PZEM_UART_TX", "OUT", 35);
await portLeft(11, "PZEM_UART_RX", "IN",  35);
await portLeft(12, "I2C_SDA",      "BI",  35);

// Bottom side pins
await portBot(17, "I2C_SCL", "OUT", 28);
await portBot(18, "GPIO10",  "BI",  28);
await portBot(19, "GPIO11",  "BI",  28);
await portBot(20, "GPIO12",  "BI",  28);
await portBot(21, "GPIO13",  "BI",  28);
await portBot(22, "GPIO14",  "BI",  28);
await portBot(23, "GPIO21",  "BI",  28);

// Right side pins
await portRight(27, "ESP_IO0",  "IN",  35);
await portRight(31, "GPIO38",   "BI",  35);
await portRight(32, "GPIO39",   "BI",  35);
await portRight(33, "GPIO40",   "BI",  35);
await portRight(34, "GPIO41",   "BI",  35);
await portRight(35, "GPIO42",   "BI",  35);
await portRight(36, "UART0_RX", "IN",  35);
await portRight(37, "UART0_TX", "OUT", 35);
await portRight(38, "GPIO2",    "BI",  58);
await portRight(39, "GPIO1",    "BI",  58);

// 8. 3-Row GPIO Expansion Header (3x16) — SINGLE clean vertical bus on GND & +3V3!
const expGpios = [
  "GPIO1","GPIO2","GPIO7","GPIO10","GPIO11","GPIO12","GPIO13","GPIO14",
  "GPIO15","GPIO16","GPIO21","GPIO38","GPIO39","GPIO40","GPIO41","GPIO42"
];
// Row 1: Signal ports (long 55px stubs so labels sit completely clear!)
for (let i = 0; i < 16; i++) {
  const [px, py] = P.J_EXP_SIG[String(i + 1)];
  await wire([[px, py], [px - 55, py]], expGpios[i]);
  await eda.sch_PrimitiveComponent.createNetPort("BI", expGpios[i], px - 55, py, 180);
}
// Row 2: GND single vertical bus bar!
const xgBus = P.J_EXP_GND["1"][0] - 20;
const yTop = P.J_EXP_GND["1"][1];
const yBot = P.J_EXP_GND["16"][1];
await wire([[xgBus, yTop], [xgBus, yBot - 20]], "GND");
for (let i = 0; i < 16; i++) {
  const [px, py] = P.J_EXP_GND[String(i + 1)];
  await wire([[xgBus, py], [px, py]], "GND");
}
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", xgBus, yBot - 20, 0);

// Row 3: +3V3 single vertical bus bar!
const xvBus = P.J_EXP_3V3["1"][0] - 20;
await wire([[xvBus, yTop + 20], [xvBus, yBot]], "+3V3");
for (let i = 0; i < 16; i++) {
  const [px, py] = P.J_EXP_3V3[String(i + 1)];
  await wire([[xvBus, py], [px, py]], "+3V3");
}
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", xvBus, yTop + 20, 0);

// 9. Royal-Blue Title + Zone Headers (matching MCU.SchDoc)
await eda.sch_PrimitiveText.create(405, 760, "Microcontroller Unit (ESP32-S3)", 0, "#1D4ED8", null, 18, true, false, false, 0);
await eda.sch_PrimitiveText.create(95,  718, "DECOUPLING (1206)", 0, "#1D4ED8", null, 9, true, false, false, 0);
await eda.sch_PrimitiveText.create(95,  580, "RESET (EN) & BOOT (IO0)", 0, "#1D4ED8", null, 9, true, false, false, 0);
await eda.sch_PrimitiveText.create(795, 635, "GPIO EXPANSION 3x16 (2.54mm)", 0, "#059669", null, 9.5, true, false, false, 0);
await eda.sch_PrimitiveText.create(815, 616, "SIG", 0, "#059669", null, 8.5, true, false, false, 0);
await eda.sch_PrimitiveText.create(925, 616, "GND", 0, "#334155", null, 8.5, true, false, false, 0);
await eda.sch_PrimitiveText.create(1035, 616, "3V3", 0, "#DC2626", null, 8.5, true, false, false, 0);

try { await eda.sch_Document.autoZoom(); } catch (_) {}

return { ok: true, sheet: "MCU_ESP32S3", style: "reference_pdf_mcu" };
