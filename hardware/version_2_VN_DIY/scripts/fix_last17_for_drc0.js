return await (async () => {
  const MM = 1 / 0.0254;
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 400));

  // 1. Delete 3 colliding Top GND tracks near TC1 slots & 3 Bottom $3N658 segments grazing slot
  const delLines = [
    '1c24157f529ea247', '542c216dee4d6f2c', '372345008d20b0e1',
    '2fb7643281dd4f72', 'ee08fe5d84736fe5', 'ecda3584997118af'
  ];
  for (const id of delLines) {
    try { await eda.pcb_PrimitiveLine.delete(id); } catch (e) {}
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

  // 2. Connect all 16 pins of J_EXP_3V3 (+3V3 vertical bus on Top Layer)
  await track('+3V3', 1, 159.08, 25.951, 159.08, 64.051, 0.45);

  // 3. Re-route $3N658 on Bottom Layer cleanly to the RIGHT of slot e71e63 (X=140.325, Y=7.206)
  await track('$3N658', 2, 139.05, 10.198, 141.9, 10.198, 0.254);
  await track('$3N658', 2, 141.9,  10.198, 141.9,  4.6,   0.254);
  await track('$3N658', 2, 141.9,   4.6,  140.325, 3.025, 0.254);

  // 4. Bridge USB_VBUS TC1_B9 (133.751, 7.973) <-> TC1_B4 (138.25, 7.973) on Layer 1 at Y=4.5
  await track('USB_VBUS', 1, 133.751, 7.973, 133.751, 4.5, 0.28);
  await track('USB_VBUS', 1, 133.751, 4.5,   138.25,  4.5, 0.28);
  await track('USB_VBUS', 1, 138.25,  4.5,   138.25,  7.973, 0.28);

  // 5. Route $3N661 TC1_A5 (134.75, 7.973) <-> R9_2 (129.979, 13.0) via Bottom Layer
  await track('$3N661', 1, 134.75, 7.973, 134.75, 6.2, 0.22);
  await via('$3N661', 134.75, 6.2, 0.30, 0.60);
  await track('$3N661', 2, 134.75, 6.2, 129.979, 10.971, 0.22);
  await via('$3N661', 129.979, 10.971, 0.30, 0.60);
  await track('$3N661', 1, 129.979, 10.971, 129.979, 13.0, 0.22);

  await eda.pcb_Document.save();
  return { ok: true };
})();
