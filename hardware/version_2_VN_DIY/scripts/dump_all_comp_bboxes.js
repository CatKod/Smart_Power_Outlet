return await (async () => {
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 400));
  const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
  const out = [];
  for (const c of comps) {
    const des = c.getState_Designator ? c.getState_Designator() : '';
    const pid = c.getState_PrimitiveId();
    const x = +(c.getState_X() * 0.0254).toFixed(3);
    const y = +(c.getState_Y() * 0.0254).toFixed(3);
    const rot = c.getState_Rotation ? c.getState_Rotation() : 0;
    const fp = c.getState_FootprintName ? c.getState_FootprintName() : (c.footprintName || '');
    const layer = c.getState_Layer ? c.getState_Layer() : 1;
    let bbox = null;
    try {
      const b = await eda.pcb_PrimitiveComponent.getComponentBoundingBox(pid);
      if (b) bbox = b;
    } catch (e) {}
    let pads = [];
    try {
      const rawPads = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
      pads = rawPads.map(p => ({
        num: p.getState_Number ? p.getState_Number() : '',
        net: p.getState_Net ? p.getState_Net() : '',
        x: +(p.getState_X() * 0.0254).toFixed(3),
        y: +(p.getState_Y() * 0.0254).toFixed(3)
      }));
    } catch (e) {}
    out.push({ des, pid, fp, x, y, rot, layer, bbox, pads });
  }
  return out;
})();
