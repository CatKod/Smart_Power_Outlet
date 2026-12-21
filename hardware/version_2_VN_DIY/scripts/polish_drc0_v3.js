return await (async () => {
  const MM = 1 / 0.0254;
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 300));

  // Remove only the USB_VBUS bridge segments & vias we placed in polish_drc0_v2
  const allLines = (await eda.pcb_PrimitiveLine.getAll()) || [];
  for (const l of allLines) {
    const net = l.getState_Net ? l.getState_Net() : '';
    if (net !== 'USB_VBUS') continue;
    const x1 = l.getState_StartX() * 0.0254, y1 = l.getState_StartY() * 0.0254;
    const x2 = l.getState_EndX() * 0.0254, y2 = l.getState_EndY() * 0.0254;
    const layer = l.getState_Layer();
    // Delete our Layer 2 bridge (Y < 13, X > 128) and our Layer 1 east exit (X > 137, Y > 7.97 & Y < 12)
    if ((layer === 2 && Math.max(y1, y2) < 13 && Math.min(x1, x2) > 128) ||
        (layer === 1 && Math.min(x1, x2) > 137.8 && Math.max(y1, y2) < 12.5 && !(Math.abs(y1 - 7.976) < 0.05 && Math.abs(y2 - 7.976) < 0.05))) {
      await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    }
  }
  const allVias = (await eda.pcb_PrimitiveVia.getAll()) || [];
  for (const v of allVias) {
    const net = v.getState_Net ? v.getState_Net() : '';
    if (net !== 'USB_VBUS') continue;
    const x = v.getState_X() * 0.0254, y = v.getState_Y() * 0.0254;
    if (y < 13 && x > 128) {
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

  // USB_VBUS east exit: straight north to Y=10.35 -> east-northeast to via at (140.0, 11.2) (>1.2mm from USB_CC2!)
  await track('USB_VBUS', 1, 138.25, 7.973, 138.25, 10.35, 0.215);
  await track('USB_VBUS', 1, 138.25, 10.35, 139.1,  11.2,  0.215);
  await track('USB_VBUS', 1, 139.1,  11.2,  140.0,  11.2,  0.215);
  await via('USB_VBUS', 140.0, 11.2, 0.30, 0.60);

  // Bottom Layer: south-west clear of all slots, west to X=129.144 (>2.5mm clear of TC1_0!), north to via at (129.144, 8.956)
  await track('USB_VBUS', 2, 140.0,  11.2,  136.8,  8.0,   0.254);
  await track('USB_VBUS', 2, 136.8,   8.0,  136.8,  4.6,   0.254);
  await track('USB_VBUS', 2, 136.8,   4.6,  129.144, 4.6,  0.254);
  await track('USB_VBUS', 2, 129.144, 4.6,  129.144, 8.956, 0.254);
  await via('USB_VBUS', 129.144, 8.956, 0.30, 0.60);

  await eda.pcb_Document.save();
  return { ok: true };
})();
