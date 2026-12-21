return await (async () => {
  const LIB = '0819f05c4eef4c71ace90d822a990e87';
  const candidates = [
    { label: 'PC817_DIP4', uuid: '7240a6ad4e60488989a1215ec4228ffb' },
    { label: 'KF301_508_3P_DB128H', uuid: '9846f1c88f8947988f3c03cf89404499' },
    { label: 'FUSE_BLX_A', uuid: 'f269fc0d1cc046f49ee21868724030d0' },
    { label: 'FUSE_5X20_22P6', uuid: 'f175980ede1842089fa35040a882f69b' },
    { label: 'FUSE_CLIP_C3130', uuid: '99879709dd7d4e61b2eb5f466bd6a811' },
    { label: '2N7000_TO92', uuid: '13dd993e358d48509ba4015351897cd6' },
    { label: 'S8050_TO92', uuid: 'a7113481d5a94ac885c18cacf55f32d7' }
  ];

  await eda.dmt_EditorControl.openDocument('d57a17365c4242e4'); // COMM_AND_I2C
  await new Promise(r => setTimeout(r, 400));
  const wires = (await eda.sch_PrimitiveWire.getAll()) || [];
  const nearDesd = [];
  for (const w of wires) {
    const line = w.getState_Line ? w.getState_Line() : w.line;
    const flat = Array.isArray(line[0]) ? line.flat() : line;
    let hit = false;
    for (let i = 0; i < flat.length; i += 2) {
      if (flat[i] >= 280 && flat[i] <= 475 && flat[i+1] >= 540 && flat[i+1] <= 650) { hit = true; break; }
    }
    if (hit) {
      nearDesd.push({
        pid: w.getState_PrimitiveId ? w.getState_PrimitiveId() : w.primitiveId,
        net: w.getState_Net ? w.getState_Net() : w.net,
        line
      });
    }
  }
  const compsComm = (await eda.sch_PrimitiveComponent.getAll()) || [];
  const nearFlags = [];
  for (const c of compsComm) {
    const x = c.getState_X ? c.getState_X() : 0;
    const y = c.getState_Y ? c.getState_Y() : 0;
    if (x >= 280 && x <= 480 && y >= 530 && y <= 660) {
      nearFlags.push({
        pid: c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId,
        des: c.getState_Designator ? c.getState_Designator() : '',
        type: c.getState_ComponentType ? c.getState_ComponentType() : '',
        net: c.getState_Net ? c.getState_Net() : '',
        x, y
      });
    }
  }

  // Probe candidate pin offsets on POWER_SUPPLY (delete immediately after)
  await eda.dmt_EditorControl.openDocument('bb0f859a2f4ff512'); // POWER_SUPPLY
  await new Promise(r => setTimeout(r, 400));
  const probed = [];
  for (const cand of candidates) {
    try {
      const c = await eda.sch_PrimitiveComponent.create({ libraryUuid: LIB, uuid: cand.uuid }, 1500, 1500, undefined, 0, false, false, false);
      const pid = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
      const rawPins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
      const pins = rawPins.map(p => ({
        num: p.getState_PinNumber ? p.getState_PinNumber() : p.pinNumber,
        name: p.getState_PinName ? p.getState_PinName() : p.pinName,
        dx: (p.getState_X ? p.getState_X() : p.x) - 1500,
        dy: (p.getState_Y ? p.getState_Y() : p.y) - 1500
      }));
      await eda.sch_PrimitiveComponent.delete(pid);
      probed.push({ label: cand.label, uuid: cand.uuid, pins });
    } catch (e) {
      probed.push({ label: cand.label, uuid: cand.uuid, err: String(e) });
    }
  }

  // Inspect PCB current placement & pad centers of targets
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a'); // PCB1
  await new Promise(r => setTimeout(r, 500));
  const pcbComps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
  const targetDes = new Set(['J1','J2','J3','J4','F1','D_ESD','Q_LV1','Q_LV2','Q9','Q10','U2','U4','U5','Q1','Q2','Q3']);
  const pcbTargets = [];
  for (const pc of pcbComps) {
    const des = pc.getState_Designator ? pc.getState_Designator() : '';
    if (!targetDes.has(des)) continue;
    const pid = pc.getState_PrimitiveId ? pc.getState_PrimitiveId() : pc.primitiveId;
    const rawPads = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
    pcbTargets.push({
      des,
      x_mm: +((pc.getState_X ? pc.getState_X() : 0) * 0.0254).toFixed(2),
      y_mm: +((pc.getState_Y ? pc.getState_Y() : 0) * 0.0254).toFixed(2),
      rot: pc.getState_Rotation ? pc.getState_Rotation() : 0,
      pads: rawPads.map(p => ({
        num: p.getState_Number ? p.getState_Number() : (p.number || ''),
        net: p.getState_Net ? p.getState_Net() : '',
        x_mm: +((p.getState_X ? p.getState_X() : 0) * 0.0254).toFixed(2),
        y_mm: +((p.getState_Y ? p.getState_Y() : 0) * 0.0254).toFixed(2)
      }))
    });
  }

  return { nearDesd, nearFlags, probed, pcbTargets };
})();
