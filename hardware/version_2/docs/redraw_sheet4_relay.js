// Sheet 4: RELAY_3CH — Textbook real orthogonal wiring (3 identical channels)
// Styled after reference PDF Page 11 (Digital Output.SchDoc)

// Ensure exact active sheet is RELAY_3CH BEFORE deleting anything!
await eda.dmt_EditorControl.openDocument("d2bbca3a0eaea884");
await new Promise(r => setTimeout(r, 800));
const probeComps = await eda.sch_PrimitiveComponent.getAll();
const probeNames = new Set(probeComps.map(c => c.getState_Designator ? c.getState_Designator() : (c.designator || "")));
if (!probeNames.has("R_OP1") || !probeNames.has("K1") || !probeNames.has("K3")) {
  throw new Error("ABORT: Active sheet is NOT RELAY_3CH! Zero primitives deleted.");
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

const channels = [
  { ch: 1, y: 655, ctrl: "RELAY1_CTRL", u: "U2", q: "Q1", k: "K1", d: "D1", j: "J2", rop: "R_OP1", rb: "R_B1", rpd: "R_PD1", rld: "R_LD1", led: "LED_R1" },
  { ch: 2, y: 495, ctrl: "RELAY2_CTRL", u: "U4", q: "Q2", k: "K2", d: "D2", j: "J3", rop: "R_OP2", rb: "R_B2", rpd: "R_PD2", rld: "R_LD2", led: "LED_R2" },
  { ch: 3, y: 335, ctrl: "RELAY3_CTRL", u: "U5", q: "Q3", k: "K3", d: "D3", j: "J4", rop: "R_OP3", rb: "R_B3", rpd: "R_PD3", rld: "R_LD3", led: "LED_R3" },
];

// Position all 3 rows identically (extra room above TitleBlock & clean port stubs!)
for (const c of channels) {
  const y = c.y;
  await placeAt(c.rop, 200, y + 10, 0);    // 1k 1206 opto LED limit
  await placeAt(c.u,   305, y,      0);    // PC817 opto
  await placeAt(c.rb,  425, y - 10, 0);    // 1k 1206 base resistor
  await placeAt(c.rpd, 485, y - 55, 90);   // 10k 1206 pull-down
  await placeAt(c.q,   540, y - 10, 0);    // S8050 NPN driver
  await placeAt(c.d,   635, y + 10, 270);  // 1N4148 flyback: C (1) UP to +5V, A (2) DOWN to COIL_N
  await placeAt(c.rld, 705, y + 35, 90);   // 330R 1206 status LED limit
  await placeAt(c.led, 705, y - 20, 90);   // LED Red 1206: rot=90 -> A (2) UP to R_LD, K (1) DOWN to COIL_N!
  await placeAt(c.k,   840, y,      0);    // G5LE-14-DC5 Relay
  await placeAt(c.j,  1055, y,      0);    // XY301V-A-5.0-3P LOAD terminal
}

// Read live pin maps
const P = {};
for (const k of Object.keys(byDes)) P[k] = await getPins(k);

// Wire each channel with clean orthogonal Manhattan wires
for (const c of channels) {
  const y = c.y;
  const coilN = `RLY${c.ch}_COIL_N`;
  const hvOut = `HV_L_OUT${c.ch}`;
  const opAn  = `OP${c.ch}_AN`;
  const opEm  = `OP${c.ch}_EM`;
  const qb    = `RLY${c.ch}_B`;
  const ledA  = `LED_R${c.ch}_A`;

  // --- 1. Opto input side (MCU control -> R_OP -> PC817 AN, CAT -> GND) ---
  const ropL = P[c.rop]["1"][0] < P[c.rop]["2"][0] ? P[c.rop]["1"] : P[c.rop]["2"];
  const ropR = P[c.rop]["1"][0] < P[c.rop]["2"][0] ? P[c.rop]["2"] : P[c.rop]["1"];
  await wire([[145, ropL[1]], ropL], c.ctrl);
  await eda.sch_PrimitiveComponent.createNetPort("IN", c.ctrl, 145, ropL[1], 0);
  await wire([ropR, [P[c.u]["1"][0] - 10, ropR[1]], [P[c.u]["1"][0] - 10, P[c.u]["1"][1]], P[c.u]["1"]], opAn);
  await wire([P[c.u]["2"], [P[c.u]["2"][0] - 15, P[c.u]["2"][1]], [P[c.u]["2"][0] - 15, y - 55]], "GND");
  await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", P[c.u]["2"][0] - 15, y - 55, 0);

  // --- 2. +5V Top Rail per channel ---
  const y5 = y + 70;
  const dC = P[c.d]["1"][1] > P[c.d]["2"][1] ? P[c.d]["1"] : P[c.d]["2"];
  const dA = P[c.d]["1"][1] > P[c.d]["2"][1] ? P[c.d]["2"] : P[c.d]["1"];
  const rldT = P[c.rld]["1"][1] > P[c.rld]["2"][1] ? P[c.rld]["1"] : P[c.rld]["2"];
  const rldB = P[c.rld]["1"][1] > P[c.rld]["2"][1] ? P[c.rld]["2"] : P[c.rld]["1"];
  const ledA_pin = P[c.led]["2"]; // Pin 2 = Anode (TOP at rot=90)
  const ledK_pin = P[c.led]["1"]; // Pin 1 = Cathode (BOTTOM at rot=90)

  await wire([[P[c.u]["4"][0] + 15, y5], [P[c.k]["5"][0], y5]], "+5V");
  await eda.sch_PrimitiveComponent.createNetFlag("Power", "+5V", dC[0], y5 + 15, 0);
  await wire([[dC[0], y5], [dC[0], y5 + 15]], "+5V");
  // Drop from +5V rail to PC817 COL (4), Flyback D (C), R_LD (top), Relay K (5 COIL+)
  await wire([P[c.u]["4"], [P[c.u]["4"][0] + 15, P[c.u]["4"][1]], [P[c.u]["4"][0] + 15, y5]], "+5V");
  await wire([[dC[0], y5], dC], "+5V");
  await wire([[rldT[0], y5], rldT], "+5V");
  await wire([[P[c.k]["5"][0], y5], P[c.k]["5"]], "+5V");

  // --- 3. Opto EMI (3) -> R_B -> Node (R_PD top & Q Base) ---
  const rbL = P[c.rb]["1"][0] < P[c.rb]["2"][0] ? P[c.rb]["1"] : P[c.rb]["2"];
  const rbR = P[c.rb]["1"][0] < P[c.rb]["2"][0] ? P[c.rb]["2"] : P[c.rb]["1"];
  const rpdT = P[c.rpd]["1"][1] > P[c.rpd]["2"][1] ? P[c.rpd]["1"] : P[c.rpd]["2"];
  const rpdB = P[c.rpd]["1"][1] > P[c.rpd]["2"][1] ? P[c.rpd]["2"] : P[c.rpd]["1"];

  await wire([P[c.u]["3"], [rbL[0], P[c.u]["3"][1]], rbL], opEm);
  await wire([rbR, [P[c.q]["1"][0], rbR[1]], P[c.q]["1"]], qb);
  await wire([[rpdT[0], P[c.q]["1"][1]], rpdT], qb);
  // R_PD bottom & Q Emitter -> GND
  await wire([rpdB, [rpdB[0], y - 80], [P[c.q]["2"][0], y - 80], P[c.q]["2"]], "GND");
  await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", P[c.q]["2"][0], y - 80, 0);

  // --- 4. Collector Bus (RLYx_COIL_N): Q.C -> D.A -> LED.K -> K.2 (COIL-) ---
  const yCoil = y - 55;
  await wire([P[c.q]["3"], [590, P[c.q]["3"][1]], [590, yCoil], [P[c.k]["2"][0], yCoil], P[c.k]["2"]], coilN);
  await wire([[dA[0], yCoil], dA], coilN);
  await wire([[ledK_pin[0], yCoil], ledK_pin], coilN);
  // R_LD bottom -> LED A (top)
  await wire([rldB, ledA_pin], ledA);

  // --- 5. Primary AC 220V Contacts -> LOAD Terminal Jx (clean wide stubs!) ---
  await wire([[P[c.k]["1"][0] - 42, P[c.k]["1"][1]], P[c.k]["1"]], "HV_L_FUSED");
  await eda.sch_PrimitiveComponent.createNetPort("IN", "HV_L_FUSED", P[c.k]["1"][0] - 42, P[c.k]["1"][1], 0);
  // NO (3) -> Jx.1 (LOAD)
  await wire([P[c.k]["3"], [920, P[c.k]["3"][1]], [920, P[c.j]["1"][1]], P[c.j]["1"]], hvOut);
  // Jx.2 -> HV_N (clean left stub, zero overlap with J body!)
  await wire([[980, P[c.j]["2"][1]], P[c.j]["2"]], "HV_N");
  await eda.sch_PrimitiveComponent.createNetPort("IN", "HV_N", 980, P[c.j]["2"][1], 0);
  // Jx.3 -> PE
  await wire([[1010, P[c.j]["3"][1]], P[c.j]["3"]], "PE");
  await eda.sch_PrimitiveComponent.createNetFlag("ProtectGround", "PE", 1010, P[c.j]["3"][1] - 20, 0);
  await wire([[1010, P[c.j]["3"][1]], [1010, P[c.j]["3"][1] - 20]], "PE");

  // Channel label on left
  await eda.sch_PrimitiveText.create(42, y + 32, `CH${c.ch}`, 0, "#B91C1C", null, 11, true, false, false, 0);
}

// Royal-Blue Centered Title + Isolation Barrier Line
await eda.sch_PrimitiveText.create(410, 760, "Relay Output — 3 Channels (10A / 250VAC)", 0, "#1D4ED8", null, 18, true, false, false, 0);
await eda.sch_PrimitiveText.create(240, 725, "SELV LOGIC / OPTO ISOLATION (PC817)", 0, "#1D4ED8", null, 9.5, true, false, false, 0);
await eda.sch_PrimitiveText.create(875, 725, "AC 220V LOAD CONTACTS (HV)", 0, "#B91C1C", null, 9.5, true, false, false, 0);

// Dashed isolation barrier right across PC817 / relay separation
await eda.sch_PrimitiveRectangle.create(745, 725, 2, 485, 0, 0, "#D97706", null, 1.2, 1, 0);

try { await eda.sch_Document.autoZoom(); } catch (_) {}

return { ok: true, sheet: "RELAY_3CH", style: "reference_pdf_digital_output", channels: 3 };
