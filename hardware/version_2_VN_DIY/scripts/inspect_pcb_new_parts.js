return await (async () => {
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 400));
  const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
  const targets = new Set(['J1','J2','J3','J4','F1','U2','U4','U5','Q1','Q2','Q3','Q9','Q10','Q_LV1','Q_LV2','RV1','K1','K2','K3','D1','D2','D3','U9','CN1B']);
  const out = [];
  for (const c of comps) {
    const des = c.getState_Designator ? c.getState_Designator() : '';
    if (!targets.has(des)) continue;
    const pid = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
    const cx = (c.getState_X ? c.getState_X() : 0) * 0.0254;
    const cy = (c.getState_Y ? c.getState_Y() : 0) * 0.0254;
    const rot = c.getState_Rotation ? c.getState_Rotation() : 0;
    const rawPads = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
    const pads = rawPads.map(p => ({
      num: p.getState_Number ? p.getState_Number() : (p.number || ''),
      net: p.getState_Net ? p.getState_Net() : '',
      x_mm: +((p.getState_X ? p.getState_X() : 0) * 0.0254).toFixed(2),
      y_mm: +((p.getState_Y ? p.getState_Y() : 0) * 0.0254).toFixed(2),
      dx_mm: +(((p.getState_X ? p.getState_X() : 0) * 0.0254) - cx).toFixed(2),
      dy_mm: +(((p.getState_Y ? p.getState_Y() : 0) * 0.0254) - cy).toFixed(2)
    }));
    out.push({ des, pid, x_mm: +cx.toFixed(2), y_mm: +cy.toFixed(2), rot, pads });
  }
  return out;
})();
