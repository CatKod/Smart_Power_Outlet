return await (async () => {
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 400));
  const hvNets = new Set(['$2N38','HV_L_FUSED','$4N277','$4N290','$4N303','HV_N','PE']);
  const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
  let delL = 0, keptL = 0;
  for (const l of lines) {
    const net = l.getState_Net ? l.getState_Net() : '';
    const layer = l.getState_Layer ? l.getState_Layer() : 0;
    if (layer !== 1 && layer !== 2) continue;
    if (hvNets.has(net)) { keptL++; continue; }
    await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    delL++;
  }
  const arcs = (await eda.pcb_PrimitiveArc.getAll()) || [];
  let delA = 0;
  for (const a of arcs) {
    const net = a.getState_Net ? a.getState_Net() : '';
    const layer = a.getState_Layer ? a.getState_Layer() : 0;
    if (layer !== 1 && layer !== 2) continue;
    if (hvNets.has(net)) continue;
    await eda.pcb_PrimitiveArc.delete(a.getState_PrimitiveId());
    delA++;
  }
  const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
  let delV = 0, keptV = 0;
  for (const v of vias) {
    const net = v.getState_Net ? v.getState_Net() : '';
    if (hvNets.has(net)) { keptV++; continue; }
    await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
    delV++;
  }
  await eda.pcb_Document.save();
  return { delL, keptL, delA, delV, keptV };
})();
