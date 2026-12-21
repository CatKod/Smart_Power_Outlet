return await (async () => {
  await eda.dmt_EditorControl.openDocument('d57a17365c4242e4'); // COMM_AND_I2C
  await new Promise(r => setTimeout(r, 300));
  const wires = (await eda.sch_PrimitiveWire.getAll()) || [];
  const nearQlv = [];
  for (const w of wires) {
    const line = w.getState_Line ? w.getState_Line() : w.line;
    const flat = Array.isArray(line[0]) ? line.flat() : line;
    for (let i = 0; i < flat.length; i += 2) {
      if ((flat[i] >= 350 && flat[i] <= 460 && flat[i+1] >= 220 && flat[i+1] <= 420) ||
          (flat[i] >= 290 && flat[i] <= 340 && flat[i+1] >= 650 && flat[i+1] <= 690)) {
        nearQlv.push({ pid: w.getState_PrimitiveId ? w.getState_PrimitiveId() : w.primitiveId, net: w.getState_Net ? w.getState_Net() : '', line });
        break;
      }
    }
  }
  const comps = (await eda.sch_PrimitiveComponent.getAll()) || [];
  const nearC = [];
  for (const c of comps) {
    const x = c.getState_X ? c.getState_X() : 0;
    const y = c.getState_Y ? c.getState_Y() : 0;
    if (x >= 330 && x <= 480 && y >= 220 && y <= 430) {
      nearC.push({
        des: c.getState_Designator ? c.getState_Designator() : '',
        type: c.getState_ComponentType ? c.getState_ComponentType() : '',
        net: c.getState_Net ? c.getState_Net() : '',
        x, y
      });
    }
  }
  return { nearQlv, nearC };
})();
