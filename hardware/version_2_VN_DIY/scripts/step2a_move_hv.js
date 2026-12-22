const MIL = 39.37007874;
const mm = v => +(v * MIL).toFixed(3);

// 1. Delete old HV tracks (7 HV nets) & old Layer 5 polyline
const hvNets = new Set(['PE','HV_N','$2N38','HV_L_FUSED','$4N277','$4N290','$4N303']);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const delLineIds = lines.filter(l => hvNets.has(l.net) || l.layerId === 5).map(l => l.primitiveId);
if (delLineIds.length) {
  await eda.pcb_PrimitiveLine.delete(delLineIds);
}
const polys = (await eda.pcb_PrimitivePolyline.getAll()) || [];
const delPolyIds = polys.filter(p => p.layer === 5 || p.layerId === 5).map(p => p.primitiveId);
if (delPolyIds.length) {
  await eda.pcb_PrimitivePolyline.delete(delPolyIds);
}

// 2. Reposition J1-J4, F1, RV1
const comps = await eda.pcb_PrimitiveComponent.getAll();
const moves = {
  J1:  { x: mm(12.2), y: mm(86.0), rotation: 270 },
  J2:  { x: mm(12.2), y: mm(64.0), rotation: 270 },
  J3:  { x: mm(12.2), y: mm(42.0), rotation: 270 },
  J4:  { x: mm(12.2), y: mm(20.0), rotation: 270 },
  F1:  { x: mm(24.0), y: mm(88.5), rotation: 270 },
  RV1: { x: mm(32.0), y: mm(5.5),  rotation: 0   },
};
const moved = [];
for (const c of comps) {
  if (moves[c.designator]) {
    const m = moves[c.designator];
    await eda.pcb_PrimitiveComponent.modify(c.primitiveId, { x: m.x, y: m.y, rotation: m.rotation });
    moved.push({ des: c.designator, id: c.primitiveId, ...m });
  }
}

// 3. Move "DANGER: AC 220V HV!" silkscreen text clear of F1 top (to X=35, Y=101.8 above PS1)
const strs = (await eda.pcb_PrimitiveString.getAll()) || [];
for (const s of strs) {
  if (s.text && s.text.includes('DANGER: AC 220V')) {
    await eda.pcb_PrimitiveString.modify(s.primitiveId, { x: mm(35.0), y: mm(101.8) });
  }
}

// 4. Read back exact pad coordinates of all HV pads
const pads = (await eda.pcb_PrimitivePad.getAll()) || [];
const hvPads = pads.filter(p => hvNets.has(p.net)).map(p => ({
  net: p.net, padNum: p.padNumber,
  x: +(p.x / MIL).toFixed(2), y: +(p.y / MIL).toFixed(2)
}));

return { deletedLines: delLineIds.length, deletedPolys: delPolyIds.length, movedCount: moved.length, hvPads };
