return await (async () => {
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 300));
  const hvNets = new Set(['$2N38','HV_L_FUSED','$4N277','$4N290','$4N303','HV_N','PE']);
  const lNets  = new Set(['$2N38','HV_L_FUSED','$4N277','$4N290','$4N303']);
  const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
  const hvPads = [], selvPads = [];
  for (const c of comps) {
    const des = c.getState_Designator ? c.getState_Designator() : '';
    const pid = c.getState_PrimitiveId();
    const pads = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
    for (const p of pads) {
      const net = p.getState_Net ? p.getState_Net() : '';
      if (!net) continue;
      const x = +(p.getState_X() * 0.0254).toFixed(2);
      const y = +(p.getState_Y() * 0.0254).toFixed(2);
      const rec = { des, net, x, y };
      if (hvNets.has(net)) hvPads.push(rec);
      else selvPads.push(rec);
    }
  }
  let minHvSelv = { d: 999, a: null, b: null };
  for (const a of hvPads) {
    for (const b of selvPads) {
      if (a.des === b.des && ['K1','K2','K3','PS1'].includes(a.des)) continue;
      const d = Math.hypot(a.x - b.x, a.y - b.y);
      if (d < minHvSelv.d) minHvSelv = { d: +d.toFixed(2), a, b };
    }
  }
  let minLN = { d: 999, a: null, b: null };
  for (const a of hvPads) {
    if (!lNets.has(a.net)) continue;
    for (const b of hvPads) {
      if (b.net !== 'HV_N') continue;
      const d = Math.hypot(a.x - b.x, a.y - b.y);
      if (d < minLN.d) minLN = { d: +d.toFixed(2), a, b };
    }
  }
  // Check min X of all SELV tracks
  const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
  let minSelvTrackX = 999, maxHvTrackX = 0;
  for (const l of lines) {
    const layer = l.getState_Layer();
    if (layer !== 1 && layer !== 2) continue;
    const net = l.getState_Net ? l.getState_Net() : '';
    if (!net) continue;
    const x1 = l.getState_StartX() * 0.0254, x2 = l.getState_EndX() * 0.0254;
    if (hvNets.has(net)) maxHvTrackX = Math.max(maxHvTrackX, x1, x2);
    else minSelvTrackX = Math.min(minSelvTrackX, x1, x2);
  }
  // Check Q1..Q3 min X
  const qPos = comps.filter(c => ['Q1','Q2','Q3','U2','U4','U5'].includes(c.getState_Designator())).map(c => ({
    des: c.getState_Designator(), x: +(c.getState_X()*0.0254).toFixed(2), y: +(c.getState_Y()*0.0254).toFixed(2)
  }));
  return { minHvSelv, minLN, maxHvTrackX: +maxHvTrackX.toFixed(2), minSelvTrackX: +minSelvTrackX.toFixed(2), qPos };
})();
