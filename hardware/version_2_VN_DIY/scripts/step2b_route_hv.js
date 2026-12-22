const MIL = 39.37007874;
const mm = v => +(v * MIL).toFixed(3);

// 1. Adjust RV1 to (24.5, 5.5), rot=0 so its two pads sit cleanly under X=17.5 (HV_N) and X=27.5 (HV_L_FUSED)
const comps = await eda.pcb_PrimitiveComponent.getAll();
const rv1 = comps.find(c => c.designator === 'RV1');
await eda.pcb_PrimitiveComponent.modify(rv1.primitiveId, { x: mm(24.5), y: mm(5.5), rotation: 0 });

// Helper to create track segment
async function trk(net, layer, x1, y1, x2, y2, w_mm) {
  const res = await eda.pcb_PrimitiveLine.create(net, layer, mm(x1), mm(y1), mm(x2), mm(y2), mm(w_mm), false);
  if (!res) throw new Error(`Line create failed: ${net} L${layer} (${x1},${y1})->(${x2},${y2})`);
  return res.primitiveId || true;
}

let created = 0;
const add = async (net, layer, x1, y1, x2, y2, w) => { await trk(net, layer, x1, y1, x2, y2, w); created++; };

// 2. PE (Layer 1 Top)
for (const y of [80.92, 58.92, 36.92, 14.92]) {
  await add('PE', 1, 12.20, y, 5.50, y, 1.8);
}
await add('PE', 1, 5.50, 80.92, 5.50, 58.92, 2.0);
await add('PE', 1, 5.50, 58.92, 5.50, 36.92, 2.0);
await add('PE', 1, 5.50, 36.92, 5.50, 14.92, 2.0);

// 3. $2N38 (AC L IN: J1.1 -> F1.1, Layer 1 Top, 10A)
await add('$2N38', 1, 12.20, 91.08, 16.50, 91.08, 1.8);
await add('$2N38', 1, 16.50, 91.08, 24.00, 98.58, 3.0);
await add('$2N38', 1, 24.00, 98.58, 24.00, 99.75, 3.0);

// 4. Top Solder Mask Tinning Window (Layer 5, 2.30mm wide on J1.1 -> F1.1 3.0mm segment; keeps J1.1<->J1.2 dam intact!)
const maskPoly = eda.pcb_MathPolygon.createPolygon([
  mm(16.50), mm(91.08),
  'L',
  mm(24.00), mm(98.58),
  mm(24.00), mm(99.20)
]);
const maskRes = await eda.pcb_PrimitivePolyline.create('', 5, maskPoly, mm(2.30), true);
if (!maskRes) throw new Error('Layer 5 tinning polyline creation failed');

// 5. HV_N (Layer 2 Bottom)
for (const y of [86.0, 64.0, 42.0, 20.0]) {
  await add('HV_N', 2, 12.20, y, 17.50, y, 1.8);
}
await add('HV_N', 2, 17.50, 86.0, 17.50, 64.0, 3.0);
await add('HV_N', 2, 17.50, 64.0, 17.50, 42.0, 3.0);
await add('HV_N', 2, 17.50, 42.0, 17.50, 20.0, 3.0);
// HV_N to PS1.1 (36.70, 92.00)
await add('HV_N', 2, 17.50, 86.0, 27.50, 86.0, 1.5);
await add('HV_N', 2, 27.50, 86.0, 33.50, 92.0, 1.5);
await add('HV_N', 2, 33.50, 92.0, 36.70, 92.0, 1.5);
// HV_N to RV1.1 (20.75, 6.70)
await add('HV_N', 2, 17.50, 20.0, 17.50, 9.95, 2.0);
await add('HV_N', 2, 17.50, 9.95, 20.75, 6.70, 2.0);

// 6. HV_L_FUSED (L1 to PS1.2; L2 down spine to K1/K2/K3 and RV1.2)
// L1: F1.2 (24.00, 77.25) -> PS1.2 (36.70, 86.00)
await add('HV_L_FUSED', 1, 24.00, 77.25, 27.95, 77.25, 3.0);
await add('HV_L_FUSED', 1, 27.95, 77.25, 36.70, 86.00, 3.0);
// L2: F1.2 (24.00, 77.25) -> vertical 3.2mm bus at X=27.50 -> K1/K2/K3 & RV1.2
await add('HV_L_FUSED', 2, 24.00, 77.25, 27.50, 77.25, 3.2);
await add('HV_L_FUSED', 2, 27.50, 77.25, 27.50, 64.00, 3.2);
await add('HV_L_FUSED', 2, 27.50, 64.00, 27.50, 42.00, 3.2);
await add('HV_L_FUSED', 2, 27.50, 42.00, 27.50, 20.00, 3.2);
for (const y of [64.0, 42.0, 20.0]) {
  await add('HV_L_FUSED', 2, 27.50, y, 42.00, y, 2.5);
  await add('HV_L_FUSED', 2, 42.00, y, 48.87, y, 2.0);
}
// HV_L_FUSED to RV1.2 (28.25, 4.30)
await add('HV_L_FUSED', 2, 27.50, 20.00, 27.50, 5.05, 2.0);
await add('HV_L_FUSED', 2, 27.50, 5.05, 28.25, 4.30, 2.0);

// 7. Switched Load L: K1.3->J2.1, K2.3->J3.1, K3.3->J4.1 (Layer 1 Top)
for (const [net, jy, ky] of [['$4N277', 69.08, 70.00], ['$4N290', 47.08, 48.00], ['$4N303', 25.08, 26.00]]) {
  await add(net, 1, 12.20, jy, 16.50, jy, 1.8);
  await add(net, 1, 16.50, jy, 17.42, ky, 3.0);
  await add(net, 1, 17.42, ky, 34.12, ky, 3.0);
}

// 8. Verify RV1 exact pad coordinates after move
const pads = (await eda.pcb_PrimitivePad.getAll()) || [];
const rvPads = pads.filter(p => (p.x/MIL) > 19 && (p.x/MIL) < 30 && (p.y/MIL) < 10).map(p => ({
  net: p.net, padNum: p.padNumber, x: +(p.x/MIL).toFixed(2), y: +(p.y/MIL).toFixed(2)
}));

return { createdTracks: created, maskId: maskRes.primitiveId || true, rvPads };
