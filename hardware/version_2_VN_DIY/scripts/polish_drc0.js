return await (async () => {
  const MM = 1 / 0.0254;
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 300));

  // 1. Delete 6 redundant GND tracks crossing +3V3/$3N661/$3N658 (solid Top/Bottom GND pours handle GND)
  const delGnd = [
    'ebef59cd0ace5653', '10371deda66a8552',
    '6e4a6693308a98d3', '5f577a675c444e64',
    '60ebf5b4fc99e3e4', '206a52d962f7cc53'
  ];
  for (const id of delGnd) {
    try { await eda.pcb_PrimitiveLine.delete(id); } catch (e) {}
  }

  // 2. Replace USB_VBUS bridge & shift $3N661 via slightly right to give >20mil clearance from TC1 slots
  // Find & delete the 3 USB_VBUS segments at Y<=7.973 and $3N661 segments/via we just added
  const allLines = (await eda.pcb_PrimitiveLine.getAll()) || [];
  for (const l of allLines) {
    const net = l.getState_Net ? l.getState_Net() : '';
    const y1 = l.getState_StartY() * 0.0254;
    const y2 = l.getState_EndY() * 0.0254;
    if (net === 'USB_VBUS' && Math.min(y1, y2) < 6.0) {
      await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    }
    if (net === '$3N661') {
      await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    }
  }
  const allVias = (await eda.pcb_PrimitiveVia.getAll()) || [];
  for (const v of allVias) {
    const net = v.getState_Net ? v.getState_Net() : '';
    if (net === '$3N661') {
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

  // USB_VBUS tucked inward (+0.6mm clear of TC1 shield slots!)
  await track('USB_VBUS', 1, 133.751, 7.973, 134.35, 7.374, 0.254);
  await track('USB_VBUS', 1, 134.35,  7.374, 134.35, 4.4,   0.254);
  await track('USB_VBUS', 1, 134.35,  4.4,   137.65, 4.4,   0.254);
  await track('USB_VBUS', 1, 137.65,  4.4,   137.65, 7.374, 0.254);
  await track('USB_VBUS', 1, 137.65,  7.374, 138.25, 7.973, 0.254);

  // $3N661 clean dog-leg to via at (135.3, 6.0) -> Bottom Layer -> via at (129.979, 10.971) -> R9_2
  await track('$3N661', 1, 134.75,  7.973, 135.3,   7.423, 0.22);
  await track('$3N661', 1, 135.3,   7.423, 135.3,   6.0,   0.22);
  await via('$3N661', 135.3, 6.0, 0.30, 0.60);
  await track('$3N661', 2, 135.3,   6.0,   129.979, 11.321, 0.22);
  await via('$3N661', 129.979, 11.321, 0.30, 0.60);
  await track('$3N661', 1, 129.979, 11.321, 129.979, 13.0, 0.22);

  await eda.pcb_Document.save();
  return { ok: true };
})();
