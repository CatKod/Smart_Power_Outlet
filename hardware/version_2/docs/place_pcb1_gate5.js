// Gate 5 Placement + 4x M3 Mounting Holes + Rich Top Silkscreen (170 x 105 mm)
await eda.dmt_EditorControl.openDocument("4a4f36dcaad0929a");
await new Promise(r => setTimeout(r, 800));
const comps = await eda.pcb_PrimitiveComponent.getAll();
const byDes = {};
for (const c of comps) {
  const des = c.getState_Designator ? c.getState_Designator() : (c.designator || "");
  if (des) byDes[des] = c;
}
const MM2MIL = 39.37007874;
const plan = {"J1": [9.0, 86.0, 90], "J2": [9.0, 64.0, 90], "J3": [9.0, 42.0, 90], "J4": [9.0, 20.0, 90], "F1": [21.0, 86.0, 90], "RV1": [29.0, 86.0, 90], "PS1": [53.5, 89.0, 0], "K1": [41.5, 64.0, 180], "K2": [41.5, 42.0, 180], "K3": [41.5, 20.0, 180], "D1": [60.5, 64.0, 90], "Q1": [67.0, 64.0, 0], "R_PD1": [67.0, 58.0, 0], "R_LD1": [67.0, 70.0, 0], "LED_R1": [74.5, 70.0, 0], "R_B1": [74.5, 64.0, 0], "U2": [85.0, 64.0, 0], "R_OP1": [95.5, 64.0, 0], "D2": [60.5, 42.0, 90], "Q2": [67.0, 42.0, 0], "R_PD2": [67.0, 36.0, 0], "R_LD2": [67.0, 48.0, 0], "LED_R2": [74.5, 48.0, 0], "R_B2": [74.5, 42.0, 0], "U4": [85.0, 42.0, 0], "R_OP2": [95.5, 42.0, 0], "D3": [60.5, 20.0, 90], "Q3": [67.0, 20.0, 0], "R_PD3": [67.0, 14.0, 0], "R_LD3": [67.0, 26.0, 0], "LED_R3": [74.5, 26.0, 0], "R_B3": [74.5, 20.0, 0], "U5": [85.0, 20.0, 0], "R_OP3": [95.5, 20.0, 0], "C1": [78.0, 94.0, 0], "C2": [78.0, 89.5, 0], "D9": [78.5, 83.5, 0], "U3": [89.5, 92.0, 0], "C3": [89.5, 84.0, 0], "C4": [97.0, 84.0, 0], "R_PWR": [99.5, 94.5, 0], "LED_PWR": [99.5, 90.0, 0], "U1": [121.0, 88.0, 0], "C11": [107.0, 95.5, 0], "C12": [107.0, 91.5, 0], "R7": [107.0, 86.0, 0], "C13": [107.0, 81.5, 0], "SW2": [111.0, 70.5, 0], "R14": [119.5, 70.5, 0], "SW1": [128.0, 70.5, 0], "CN1B": [112.0, 7.0, 0], "Q_LV1": [106.0, 21.0, 0], "R3": [106.0, 26.5, 0], "R4": [106.0, 15.5, 0], "Q_LV2": [116.5, 21.0, 0], "R5": [116.5, 26.5, 0], "R6": [116.5, 15.5, 0], "TC1": [136.0, 5.5, 0], "R9": [128.5, 13.0, 0], "R10": [143.5, 13.0, 0], "D_ESD": [136.0, 15.0, 0], "C8": [128.5, 18.0, 0], "R8": [133.0, 22.0, 0], "R11": [139.5, 22.0, 0], "U9": [136.0, 32.5, 0], "C9": [127.0, 32.5, 90], "C10": [144.5, 32.5, 90], "R12": [129.0, 42.0, 0], "Q9": [136.0, 42.0, 0], "R13": [129.0, 48.0, 0], "Q10": [136.0, 48.0, 0], "J9": [113.0, 50.0, 0], "J_I2C": [154.0, 91.0, 0], "R_SDA": [150.5, 85.0, 0], "R_SCL": [157.5, 85.0, 0], "J_EXP_SIG": [154.0, 45.0, 90], "J_EXP_GND": [156.54, 45.0, 90], "J_EXP_3V3": [159.08, 45.0, 90]};
let moved = 0;
for (const [des, [xmm, ymm, rot]] of Object.entries(plan)) {
  const c = byDes[des];
  if (!c) throw new Error("Missing PCB component: " + des);
  await eda.pcb_PrimitiveComponent.modify(c, { x: Math.round(xmm * MM2MIL * 100) / 100, y: Math.round(ymm * MM2MIL * 100) / 100, rotation: rot });
  moved++;
}
// Delete old free silkscreen strings if re-running
const oldStrs = await eda.pcb_PrimitiveString.getAll(3);
if (oldStrs && oldStrs.length) await eda.pcb_PrimitiveString.delete(oldStrs);
// Add RICH TOP SILKSCREEN LABELS (Professor Feedback #1!)
async function silk(xmm, ymm, txt, sizeMm = 1.6, lwMm = 0.22, rot = 0) {
  await eda.pcb_PrimitiveString.create(3, xmm * MM2MIL, ymm * MM2MIL, txt, "default", sizeMm * MM2MIL, lwMm * MM2MIL, 0, rot, false, 0, false, false);
}
await silk(76, 100.5, "SMART POWER OUTLET v2.0  (1206 SMD / 3CH)", 2.0, 0.28, 0);
await silk(16, 100.5, "DANGER: AC 220V HV!", 1.8, 0.28, 0);
await silk(4, 96.0, "AC IN", 1.3, 0.20, 0);
await silk(4, 73.5, "LOAD1 10A", 1.2, 0.18, 0);
await silk(4, 51.5, "LOAD2 10A", 1.2, 0.18, 0);
await silk(4, 29.5, "LOAD3 10A", 1.2, 0.18, 0);
await silk(36, 74.0, "CH1 RELAY", 1.3, 0.20, 0);
await silk(36, 52.0, "CH2 RELAY", 1.3, 0.20, 0);
await silk(36, 30.0, "CH3 RELAY", 1.3, 0.20, 0);
await silk(55.5, 45.0, "ISOLATION >=6mm", 1.4, 0.22, 90);
await silk(77, 98.0, "POWER 5V->3V3", 1.2, 0.18, 0);
await silk(109, 65.5, "RST", 1.2, 0.18, 0);
await silk(126, 65.5, "BOOT", 1.2, 0.18, 0);
await silk(107, 57.5, "UART0 DBG", 1.2, 0.18, 0);
await silk(105, 13.0, "PZEM-004T", 1.2, 0.18, 0);
await silk(131.5, 10.5, "USB-C", 1.2, 0.18, 0);
await silk(146, 94.5, "I2C: 3V3 GND SDA SCL", 1.2, 0.18, 0);
await silk(148.5, 68.0, "GPIO EXP 3x16", 1.3, 0.20, 0);
await silk(152.8, 21.0, "S", 1.1, 0.18, 0);
await silk(155.4, 21.0, "G", 1.1, 0.18, 0);
await silk(158.0, 21.0, "V", 1.1, 0.18, 0);
// 4x M3 Mounting Holes (3.2mm NPTH at corners)
const m3 = [[5.5, 5.5], [164.5, 5.5], [5.5, 99.5], [164.5, 99.5]];
for (let i = 0; i < m3.length; i++) {
  const [hx, hy] = m3[i];
  await eda.pcb_PrimitivePad.create(12, "MH" + (i+1), hx * MM2MIL, hy * MM2MIL, 0, ["ELLIPSE", 5.5 * MM2MIL, 5.5 * MM2MIL], "", ["ROUND", 3.2 * MM2MIL], 0, 0, 0, false);
}
try { await eda.dmt_EditorControl.zoomToAllPrimitives(); } catch (_) {}
return { ok: true, moved, boardMm: "170x105", silkCount: 21, m3Holes: 4 };