// Add Rich Top Silkscreen + 4x M3 Mounting Holes + Exact Antenna Keepout + Shift F1 down 4mm
await eda.dmt_EditorControl.openDocument("4a4f36dcaad0929a");
await new Promise(r => setTimeout(r, 600));
const MM2MIL = 39.37007874;

// 1. Shift F1 down 4mm (86 -> 82mm) so top pad is >5mm from board edge
const comps = await eda.pcb_PrimitiveComponent.getAll();
for (const c of comps) {
  const des = c.getState_Designator ? c.getState_Designator() : (c.designator || "");
  if (des === "F1") {
    await eda.pcb_PrimitiveComponent.modify(c, { x: Math.round(21.0 * MM2MIL * 100) / 100, y: Math.round(82.0 * MM2MIL * 100) / 100, rotation: 90 });
  }
}

// 2. Replace full-width antenna keepout with exact U1-antenna keepout (X=108..135mm, Y=96.5..105mm)
//    AND add HV Isolation Keepout strip (X=52..59mm, Y=4..74mm)
const oldRegs = await eda.pcb_PrimitiveRegion.getAll();
if (oldRegs && oldRegs.length) await eda.pcb_PrimitiveRegion.delete(oldRegs);

function rectPoly(x0mm, y0mm, x1mm, y1mm) {
  const x0 = Math.round(x0mm * MM2MIL), y0 = Math.round(y0mm * MM2MIL);
  const x1 = Math.round(x1mm * MM2MIL), y1 = Math.round(y1mm * MM2MIL);
  return eda.pcb_MathPolygon.createPolygon([x0, y0, "L", x1, y0, x1, y1, x0, y1]);
}

let keepoutResults = [];
try {
  // Layer 12 = MULTI (all copper layers); rules: 1=NoTrack, 2=NoVia, 3=NoPour (or strings depending on build)
  const antPoly = rectPoly(109.0, 96.5, 134.0, 105.0);
  const r1 = await eda.pcb_PrimitiveRegion.create(12, antPoly, ["NoTrack", "NoVia", "NoPour"], "", 10, false);
  keepoutResults.push({ name: "ANT_KEEPOUT", ok: !!r1 });
} catch (e) {
  keepoutResults.push({ name: "ANT_KEEPOUT", err: String(e) });
}
try {
  const isoPoly = rectPoly(52.0, 3.0, 58.8, 74.5);
  const r2 = await eda.pcb_PrimitiveRegion.create(12, isoPoly, ["NoPour"], "", 10, false);
  keepoutResults.push({ name: "HV_ISO_BARRIER", ok: !!r2 });
} catch (e) {
  keepoutResults.push({ name: "HV_ISO_BARRIER", err: String(e) });
}

// 3. Add 4x M3 Mounting Holes (3.2mm NPTH at corners) — skip if already present
const allPads = await eda.pcb_PrimitivePad.getAll();
const existingMH = new Set((allPads || []).map(p => p.getState_PadNumber ? p.getState_PadNumber() : (p.padNumber || "")));
const m3 = [[5.5, 5.5], [164.5, 5.5], [5.5, 99.5], [164.5, 99.5]];
let m3Created = 0;
for (let i = 0; i < m3.length; i++) {
  const num = "MH" + (i + 1);
  if (existingMH.has(num)) continue;
  const [hx, hy] = m3[i];
  const pad = await eda.pcb_PrimitivePad.create(
    12, num, Math.round(hx * MM2MIL), Math.round(hy * MM2MIL), 0,
    ["ELLIPSE", Math.round(5.4 * MM2MIL), Math.round(5.4 * MM2MIL)],
    "", ["ROUND", Math.round(3.2 * MM2MIL)], 0, 0, 0, false
  );
  if (pad) m3Created++;
}

// 4. Add Rich Top Silkscreen labels (Layer 3 = TopSilkscreen)
// Try clean signature with safe defaults
const labels = [
  [73,  100.8, "SMART POWER OUTLET v2.0 (1206 SMD / 3CH)", 1.7, 0.24, 0],
  [13,  100.8, "DANGER: AC 220V HV!", 1.7, 0.26, 0],
  [3.5,  95.5, "AC IN (L/N/PE)", 1.2, 0.18, 0],
  [3.5,  73.5, "LOAD1 (CH1 10A)", 1.15, 0.18, 0],
  [3.5,  51.5, "LOAD2 (CH2 10A)", 1.15, 0.18, 0],
  [3.5,  29.5, "LOAD3 (CH3 10A)", 1.15, 0.18, 0],
  [35,   74.0, "CH1 RELAY", 1.25, 0.18, 0],
  [35,   52.0, "CH2 RELAY", 1.25, 0.18, 0],
  [35,   30.0, "CH3 RELAY", 1.25, 0.18, 0],
  [55.5, 32.0, "<-- AC 220V | ISOLATION >= 6mm | SELV -->", 1.25, 0.20, 90],
  [76,   98.2, "POWER 5V -> 3.3V", 1.2, 0.18, 0],
  [109,  65.0, "RST", 1.2, 0.18, 0],
  [126,  65.0, "BOOT", 1.2, 0.18, 0],
  [106,  57.5, "UART0 DBG", 1.2, 0.18, 0],
  [104,  12.5, "PZEM-004T", 1.2, 0.18, 0],
  [132,  10.2, "USB-C", 1.2, 0.18, 0],
  [143,  94.5, "I2C: 3V3 GND SDA SCL", 1.15, 0.18, 0],
  [147,  68.0, "GPIO EXP 3x16", 1.25, 0.18, 0],
  [153.2, 20.5, "S", 1.1, 0.18, 0],
  [155.8, 20.5, "G", 1.1, 0.18, 0],
  [158.4, 20.5, "V", 1.1, 0.18, 0],
];

let silkOk = 0;
let silkErr = null;
for (const [xmm, ymm, txt, szMm, lwMm, rot] of labels) {
  try {
    const s = await eda.pcb_PrimitiveString.create(
      3, Math.round(xmm * MM2MIL), Math.round(ymm * MM2MIL), txt,
      undefined, Math.round(szMm * MM2MIL), Math.round(lwMm * MM2MIL),
      undefined, rot, false, 0, false, false
    );
    if (s) silkOk++;
  } catch (e) {
    silkErr = String(e);
    break;
  }
}

try { await eda.dmt_EditorControl.zoomToAllPrimitives(); } catch (_) {}
return { ok: true, keepoutResults, m3Created, silkOk, silkErr };
