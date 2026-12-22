// Sheet 2: POWER_SUPPLY — Redrawn with textbook real orthogonal wiring
// Styled after reference PDF Page 2 (Power Supply.SchDoc)

// Ensure exact active sheet is POWER_SUPPLY BEFORE deleting anything!
await eda.dmt_EditorControl.openDocument("bb0f859a2f4ff512");
await new Promise(r => setTimeout(r, 800));

// 1. Delete old wires, netflags, netports, and decorative texts/rects (keep real components & A4 sheet!)
const oldWires = await eda.sch_PrimitiveWire.getAll();
if (oldWires && oldWires.length) await eda.sch_PrimitiveWire.delete(oldWires);

const oldComps = await eda.sch_PrimitiveComponent.getAll();
const toDel = [];
const byDes = {};
for (const c of oldComps) {
  const ct = c.getState_ComponentType ? c.getState_ComponentType() : (c.componentType || "");
  if (ct === "sheet") continue;
  if (ct === "netflag" || ct === "netport") {
    toDel.push(c);
    continue;
  }
  const des = c.getState_Designator ? c.getState_Designator() : (c.designator || "");
  if (des) byDes[des] = c;
}
if (toDel.length) await eda.sch_PrimitiveComponent.delete(toDel);

const oldTexts = await eda.sch_PrimitiveText.getAll();
if (oldTexts && oldTexts.length) await eda.sch_PrimitiveText.delete(oldTexts);
const oldRects = await eda.sch_PrimitiveRectangle.getAll();
if (oldRects && oldRects.length) await eda.sch_PrimitiveRectangle.delete(oldRects);

// 2. Helpers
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
    const px = p.getState_X ? p.getState_X() : p.x;
    const py = p.getState_Y ? p.getState_Y() : p.y;
    map[String(num)] = [px, py];
  }
  return map;
}

async function wire(pts, _net = undefined) {
  // Omit wire net parameter so EasyEDA does NOT print redundant blue net labels on every segment!
  // Nets are cleanly carried by NetFlags (+5V, +3V3, USB_VBUS, GND, PE) and NetPorts (HV_L_FUSED, HV_N).
  const flat = [];
  for (const [px, py] of pts) { flat.push(px, py); }
  await eda.sch_PrimitiveWire.create(flat);
}

// 3. Position & orient all 12 components in a clean horizontal Power Flow
await placeAt("J1",      120, 560, 180);  // AC IN pins face RIGHT
await placeAt("F1",      255, 595, 0);    // Fuse 16A horizontal on Line
await placeAt("RV1",     365, 550, 90);   // MOV vertical between L and N
await placeAt("PS1",     495, 560, 0);    // HLK-5M05 (AC left, +5V/-VO right)
await placeAt("D9",      525, 390, 180);  // 1N5819 Schottky: A left (USB_VBUS), C right (+5V)
await placeAt("C1",      640, 520, 270);  // 10uF 1206: pin1 UP, pin2 DOWN
await placeAt("C2",      695, 520, 270);  // 100nF 1206: pin1 UP, pin2 DOWN
await placeAt("U3",      820, 560, 0);    // AMS1117-3.3
await placeAt("C3",      945, 520, 270);  // 10uF 1206: pin1 UP, pin2 DOWN
await placeAt("C4",     1000, 520, 270);  // 100nF 1206: pin1 UP, pin2 DOWN
await placeAt("R_PWR",  1075, 565, 90);   // 330R 1206
await placeAt("LED_PWR",1075, 485, 90);   // Red LED 1206

// Read back EXACT live pin coordinates after repositioning
const P = {};
for (const k of Object.keys(byDes)) P[k] = await getPins(k);

// 4. REAL ORTHOGONAL WIRING — Left to Right Power Flow!

// --- AC 220V Primary Side ---
// Line (HV_L_IN): J1.1 -> F1.1
await wire([P.J1["1"], [P.F1["1"][0] - 25, P.J1["1"][1]], [P.F1["1"][0] - 25, P.F1["1"][1]], P.F1["1"]], "HV_L_IN");
// Fused Line (HV_L_FUSED): F1.2 -> RV1 top -> PS1 AC(L)
const rvTop = P.RV1["2"][1] > P.RV1["1"][1] ? P.RV1["2"] : P.RV1["1"];
const rvBot = P.RV1["2"][1] > P.RV1["1"][1] ? P.RV1["1"] : P.RV1["2"];
const yL = P.F1["2"][1];
const xRv = rvTop[0];
const xMidL = 420;
await wire([P.F1["2"], [xRv, yL], [xMidL, yL], [xMidL, P.PS1["2"][1]], P.PS1["2"]], "HV_L_FUSED");
await wire([[xRv, yL], rvTop], "HV_L_FUSED");
await eda.sch_PrimitiveComponent.createNetPort("OUT", "HV_L_FUSED", xMidL + 20, yL + 30, 0);
await wire([[xMidL, yL], [xMidL, yL + 30], [xMidL + 20, yL + 30]], "HV_L_FUSED");

// Neutral (HV_N): J1.2 -> RV1 bot -> PS1 AC(N)
const yN = P.J1["2"][1];
const xMidN = 405;
await wire([P.J1["2"], [xRv, yN], [xMidN, yN], [xMidN, P.PS1["1"][1]], P.PS1["1"]], "HV_N");
await wire([[xRv, yN], rvBot], "HV_N");
await eda.sch_PrimitiveComponent.createNetPort("OUT", "HV_N", xMidN - 15, yN - 55, 180);
await wire([[xMidN, yN], [xMidN, yN - 55], [xMidN - 15, yN - 55]], "HV_N");

// Protective Earth (PE): J1.3 -> PE flag pointing DOWN
await wire([P.J1["3"], [P.J1["3"][0] + 25, P.J1["3"][1]], [P.J1["3"][0] + 25, P.J1["3"][1] - 40]], "PE");
await eda.sch_PrimitiveComponent.createNetFlag("ProtectGround", "PE", P.J1["3"][0] + 25, P.J1["3"][1] - 40, 0);

// --- +5V Bus Rail (Horizontal bus at Y = 610) ---
const Y_5V = 610;
const x5vStart = P.PS1["4"][0] + 20;
const x5vEnd = P.U3["3"][0];
await wire([P.PS1["4"], [x5vStart, P.PS1["4"][1]], [x5vStart, Y_5V], [x5vEnd, Y_5V], P.U3["3"]], "+5V");
// +5V power flag up cleanly above bus
await wire([[640, Y_5V], [640, Y_5V + 25]], "+5V");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+5V", 640, Y_5V + 25, 0);
// Drop to C1, C2
const c1Top = P.C1["2"][1] > P.C1["1"][1] ? P.C1["2"] : P.C1["1"];
const c1Bot = P.C1["2"][1] > P.C1["1"][1] ? P.C1["1"] : P.C1["2"];
const c2Top = P.C2["2"][1] > P.C2["1"][1] ? P.C2["2"] : P.C2["1"];
const c2Bot = P.C2["2"][1] > P.C2["1"][1] ? P.C2["1"] : P.C2["2"];
await wire([[c1Top[0], Y_5V], c1Top], "+5V");
await wire([[c2Top[0], Y_5V], c2Top], "+5V");
// Diode OR-ing D9 (A left <- USB_VBUS, C right -> +5V bus!)
const d9A = P.D9["2"];
const d9C = P.D9["1"];
await wire([d9C, [595, d9C[1]], [595, Y_5V]], "+5V");
await wire([d9A, [d9A[0] - 40, d9A[1]]], "USB_VBUS");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "USB_VBUS", d9A[0] - 40, d9A[1], 90);

// --- +3V3 Bus Rail (Horizontal bus at Y = 610) ---
const Y_3V3 = 610;
const x3vStart = P.U3["4"][0] + 20;
const x3vEnd = P.R_PWR["2"][0];
// Tie U3 OUT pins (2 and 4) cleanly to +3V3 bus
await wire([P.U3["2"], [x3vStart, P.U3["2"][1]], [x3vStart, P.U3["4"][1]], P.U3["4"]], "+3V3");
await wire([[x3vStart, P.U3["4"][1]], [x3vStart, Y_3V3], [x3vEnd, Y_3V3], P.R_PWR["2"]], "+3V3");
await wire([[945, Y_3V3], [945, Y_3V3 + 25]], "+3V3");
await eda.sch_PrimitiveComponent.createNetFlag("Power", "+3V3", 945, Y_3V3 + 25, 0);
// Drop to C3, C4
const c3Top = P.C3["2"][1] > P.C3["1"][1] ? P.C3["2"] : P.C3["1"];
const c3Bot = P.C3["2"][1] > P.C3["1"][1] ? P.C3["1"] : P.C3["2"];
const c4Top = P.C4["2"][1] > P.C4["1"][1] ? P.C4["2"] : P.C4["1"];
const c4Bot = P.C4["2"][1] > P.C4["1"][1] ? P.C4["1"] : P.C4["2"];
await wire([[c3Top[0], Y_3V3], c3Top], "+3V3");
await wire([[c4Top[0], Y_3V3], c4Top], "+3V3");
// Power LED chain: R_PWR bottom -> LED_PWR A (top)
await wire([P.R_PWR["1"], P.LED_PWR["2"]], "LED_PWR_A");

// --- Shared Horizontal GND Bus (Y = 435) ---
const Y_GND = 435;
const xGndStart = 570;
const xGndEnd = P.LED_PWR["1"][0];
await wire([[xGndStart, Y_GND], [xGndEnd, Y_GND]], "GND");
await wire([P.PS1["3"], [xGndStart, P.PS1["3"][1]], [xGndStart, Y_GND]], "GND");
await wire([c1Bot, [c1Bot[0], Y_GND]], "GND");
await wire([c2Bot, [c2Bot[0], Y_GND]], "GND");
await wire([P.U3["1"], [P.U3["1"][0], Y_GND]], "GND");
await wire([c3Bot, [c3Bot[0], Y_GND]], "GND");
await wire([c4Bot, [c4Bot[0], Y_GND]], "GND");
await wire([P.LED_PWR["1"], [P.LED_PWR["1"][0], Y_GND]], "GND");
// Single clean GND symbol pointing DOWN at center of bus
await wire([[820, Y_GND], [820, Y_GND - 20]], "GND");
await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", 820, Y_GND - 20, 0);

// 5. Royal-Blue Centered Title (matching reference PDF Page 2!)
await eda.sch_PrimitiveText.create(410, 748, "Power Supply 220VAC, 5V, 3.3V", 0, "#1D4ED8", null, 18, true, false, false, 0);
await eda.sch_PrimitiveText.create(105, 675, "AC 220V PRIMARY (HV)", 0, "#B91C1C", null, 10, true, false, false, 0);
await eda.sch_PrimitiveText.create(585, 675, "SELV DC RAILS (+5V / +3.3V)  -  SMD 1206", 0, "#1D4ED8", null, 10, true, false, false, 0);

// Subtle dashed isolation line between Primary AC and Secondary SELV
await eda.sch_PrimitiveRectangle.create(475, 665, 2, 260, 0, 0, "#D97706", null, 1.2, 1, 0);

try { await eda.sch_Document.autoZoom(); } catch (_) {}

return { ok: true, sheet: "POWER_SUPPLY", style: "reference_pdf_manhattan" };
