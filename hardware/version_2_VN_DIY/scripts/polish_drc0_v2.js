return await (async () => {
  const MM = 1 / 0.0254;
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 300));

  // Delete our temporary USB_VBUS bridge (Y < 7.97), $3N661 tracks/vias, and $3N658 tracks/vias north of Y=7.97
  const allLines = (await eda.pcb_PrimitiveLine.getAll()) || [];
  for (const l of allLines) {
    const net = l.getState_Net ? l.getState_Net() : '';
    const y1 = l.getState_StartY() * 0.0254;
    const y2 = l.getState_EndY() * 0.0254;
    const x1 = l.getState_StartX() * 0.0254;
    const x2 = l.getState_EndX() * 0.0254;
    if (net === 'USB_VBUS' && Math.min(y1, y2) < 7.5 && Math.min(x1, x2) > 132) {
      await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    }
    if (net === '$3N661') {
      await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    }
    if (net === '$3N658' && Math.max(y1, y2) > 3.5 && Math.max(x1, x2) > 138 && !(Math.abs(y1 - 7.976) < 0.05 && Math.abs(y2 - 7.976) < 0.05)) {
      await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    }
  }
  const allVias = (await eda.pcb_PrimitiveVia.getAll()) || [];
  for (const v of allVias) {
    const net = v.getState_Net ? v.getState_Net() : '';
    if (net === '$3N661' || net === '$3N658') {
      await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
    }
  }

  async function track(net, layer, x1, y1, x2, y2, w_mm) {
    return await eda.pcb_PrimitiveLine.create(
      net, layer,
      +(x1 * MM).toFixed(3), +(y1 * MM).toFixed(3),
      +(x2 * MM).toFixed(3), +(y2 * MM).toFixed(3),
      +(w_mm * MM).toFixed(3), false
    );
  }
  async function via(net, x, y, hole_mm, dia_mm) {
    return await eda.pcb_PrimitiveVia.create(
      net, +(x * MM).toFixed(3), +(y * MM).toFixed(3),
      +(hole_mm * MM).toFixed(3), +(dia_mm * MM).toFixed(3),
      undefined, undefined, undefined, false
    );
  }

  // 1. $3N658: straight north to Y=9.05, east to via at (140.4, 9.75), Bottom Layer east & south around slot to (140.325, 3.025)
  await track('$3N658', 1, 139.05, 7.973, 139.05, 9.05, 0.22);
  await track('$3N658', 1, 139.05, 9.05,  139.75, 9.75, 0.22);
  await track('$3N658', 1, 139.75, 9.75,  140.6,  9.75, 0.22);
  await via('$3N658', 140.6, 9.75, 0.30, 0.60);
  await track('$3N658', 2, 140.6,  9.75,  141.9,  9.75, 0.254);
  await track('$3N658', 2, 141.9,  9.75,  141.9,  4.6,  0.254);
  await track('$3N658', 2, 141.9,  4.6,   140.325, 3.025, 0.254);

  // 2. USB_VBUS: straight north from TC1_B4 (138.25, 7.973) -> (138.25, 10.35) -> NE to via (139.6, 11.7) -> Bottom Layer -> via (129.144, 8.956)
  await track('USB_VBUS', 1, 138.25, 7.973, 138.25, 10.35, 0.215);
  await track('USB_VBUS', 1, 138.25, 10.35, 139.6,  11.7,  0.215);
  await via('USB_VBUS', 139.6, 11.7, 0.30, 0.60);
  await track('USB_VBUS', 2, 139.6, 11.7, 139.6, 10.4, 0.254);
  await track('USB_VBUS', 2, 139.6, 10.4, 136.8,  7.6, 0.254);
  await track('USB_VBUS', 2, 136.8,  7.6, 136.8,  4.4, 0.254);
  await track('USB_VBUS', 2, 136.8,  4.4, 133.5,  4.4, 0.254);
  await track('USB_VBUS', 2, 133.5,  4.4, 129.144, 8.756, 0.254);
  await track('USB_VBUS', 2, 129.144, 8.756, 129.144, 8.956, 0.254);
  await via('USB_VBUS', 129.144, 8.956, 0.30, 0.60);

  // 3. $3N661: straight south from TC1_A5 (134.75, 7.973) past SMD pads to Y=6.6 -> via (135.2, 6.15) -> Bottom Layer -> via (129.979, 11.371) -> R9_2
  await track('$3N661', 1, 134.75, 7.973, 134.75, 6.6,  0.21);
  await track('$3N661', 1, 134.75, 6.6,   135.2,  6.15, 0.21);
  await via('$3N661', 135.2, 6.15, 0.30, 0.60);
  await track('$3N661', 2, 135.2, 6.15, 129.979, 11.371, 0.22);
  await via('$3N661', 129.979, 11.371, 0.30, 0.60);
  await track('$3N661', 1, 129.979, 11.371, 129.979, 13.0, 0.22);

  await eda.pcb_Document.save();
  return { ok: true };
})();
