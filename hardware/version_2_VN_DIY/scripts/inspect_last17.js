return await (async () => {
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 300));
  const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
  const info = {};
  for (const c of comps) {
    const des = c.getState_Designator ? c.getState_Designator() : '';
    if (!['TC1','R9','R10','J_EXP_3V3'].includes(des)) continue;
    const pid = c.getState_PrimitiveId();
    const rawPads = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
    info[des] = rawPads.map(p => ({
      num: p.getState_Number ? p.getState_Number() : '',
      net: p.getState_Net ? p.getState_Net() : '',
      x: +((p.getState_X ? p.getState_X() : 0) * 0.0254).toFixed(3),
      y: +((p.getState_Y ? p.getState_Y() : 0) * 0.0254).toFixed(3)
    }));
  }
  const badIds = new Set(['1c24157f529ea247','542c216dee4d6f2c','372345008d20b0e1','ee08fe5d84736fe5']);
  const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
  const badLines = [];
  const usbLines = [];
  for (const l of lines) {
    const pid = l.getState_PrimitiveId();
    const net = l.getState_Net ? l.getState_Net() : '';
    const item = {
      pid, net, layer: l.getState_Layer(),
      w: +(l.getState_LineWidth() * 0.0254).toFixed(3),
      x1: +(l.getState_StartX() * 0.0254).toFixed(3),
      y1: +(l.getState_StartY() * 0.0254).toFixed(3),
      x2: +(l.getState_EndX() * 0.0254).toFixed(3),
      y2: +(l.getState_EndY() * 0.0254).toFixed(3)
    };
    if (badIds.has(pid)) badLines.push(item);
    if (net === '$3N658' || net === 'USB_VBUS' || net === '$3N661') usbLines.push(item);
  }
  return { info, badLines, usbLines };
})();
