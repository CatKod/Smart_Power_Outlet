return await (async () => {
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 300));
  const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
  const checkDes = new Set(['R3','R4','R5','R6','R7','R8','R9','R10','R11','R12','R13','R14','R_B1','R_B2','R_B3','R_OP1','R_OP2','R_OP3','R_PD1','R_PD2','R_PD3','TC1','C11','C12','C13','PS1']);
  const near = [];
  for (const c of comps) {
    const des = c.getState_Designator ? c.getState_Designator() : '';
    if (!checkDes.has(des)) continue;
    near.push({
      des,
      x_mm: +((c.getState_X ? c.getState_X() : 0) * 0.0254).toFixed(2),
      y_mm: +((c.getState_Y ? c.getState_Y() : 0) * 0.0254).toFixed(2),
      rot: c.getState_Rotation ? c.getState_Rotation() : 0
    });
  }
  const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
  const hvNets = new Set(['$2N38','HV_L_FUSED','HV_N','PE','$4N277','$4N290','$4N303','USB_DP','USB_DN']);
  const hvLines = [];
  for (const l of lines) {
    const net = l.getState_Net ? l.getState_Net() : '';
    if (!hvNets.has(net)) continue;
    hvLines.push({
      pid: l.getState_PrimitiveId ? l.getState_PrimitiveId() : l.primitiveId,
      net,
      layer: l.getState_Layer ? l.getState_Layer() : 0,
      w_mm: +((l.getState_LineWidth ? l.getState_LineWidth() : 0) * 0.0254).toFixed(2),
      x1: +((l.getState_StartX ? l.getState_StartX() : 0) * 0.0254).toFixed(2),
      y1: +((l.getState_StartY ? l.getState_StartY() : 0) * 0.0254).toFixed(2),
      x2: +((l.getState_EndX ? l.getState_EndX() : 0) * 0.0254).toFixed(2),
      y2: +((l.getState_EndY ? l.getState_EndY() : 0) * 0.0254).toFixed(2)
    });
  }
  const polys = (await eda.pcb_PrimitivePolyline.getAll()) || [];
  const maskPolys = [];
  for (const p of polys) {
    const layer = p.getState_Layer ? p.getState_Layer() : 0;
    if (layer === 5 || layer === 6) {
      maskPolys.push({
        pid: p.getState_PrimitiveId ? p.getState_PrimitiveId() : p.primitiveId,
        layer,
        w_mm: +((p.getState_LineWidth ? p.getState_LineWidth() : 0) * 0.0254).toFixed(2)
      });
    }
  }
  return { near, hvLines, maskPolys };
})();
