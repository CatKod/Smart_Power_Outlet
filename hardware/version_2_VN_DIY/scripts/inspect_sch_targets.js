return await (async () => {
  const proj = await eda.dmt_Project.getCurrentProjectInfo();
  const schs = (await eda.dmt_Schematic.getAllSchematicsInfo()) || [];
  const pcbs = (await eda.dmt_Pcb.getAllPcbsInfo()) || [];
  const sheetInfos = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
  const out = {
    projectName: proj ? proj.friendlyName : null,
    projectUuid: proj ? proj.uuid : null,
    schs: schs.map(s => ({ uuid: s.uuid, name: s.name })),
    allSheets: sheetInfos.map(s => ({ uuid: s.uuid, name: s.name })),
    pcbs: pcbs.map(p => ({ uuid: p.uuid, name: p.name })),
    sheets: []
  };

  const targetDes = new Set([
    'J1','J2','J3','J4','F1','D_ESD','Q_LV1','Q_LV2','Q9','Q10','U2','U4','U5','Q1','Q2','Q3',
    'TC1','R8','R11','U9','CN1B','RV1'
  ]);

  for (const s of sheetInfos) {
    if (!['POWER_SUPPLY','COMM_AND_I2C','RELAY_3CH'].includes(s.name)) continue;
    await eda.dmt_EditorControl.openDocument(s.uuid);
    await new Promise(r => setTimeout(r, 500));
    const comps = (await eda.sch_PrimitiveComponent.getAll()) || [];
    const found = [];
    for (const c of comps) {
      const des = c.getState_Designator ? c.getState_Designator() : (c.designator || '');
      if (!targetDes.has(des)) continue;
      const pid = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
      let pins = [];
      try {
        const rawPins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid);
        pins = (rawPins || []).map(p => ({
          num: p.getState_PinNumber ? p.getState_PinNumber() : p.pinNumber,
          name: p.getState_PinName ? p.getState_PinName() : p.pinName,
          x: p.getState_X ? p.getState_X() : p.x,
          y: p.getState_Y ? p.getState_Y() : p.y,
          net: p.getState_Net ? p.getState_Net() : p.net
        }));
      } catch (e) {
        pins = [{ err: String(e) }];
      }
      found.push({
        des,
        pid,
        name: c.getState_Name ? c.getState_Name() : '',
        x: c.getState_X ? c.getState_X() : null,
        y: c.getState_Y ? c.getState_Y() : null,
        rot: c.getState_Rotation ? c.getState_Rotation() : 0,
        mirror: c.getState_Mirror ? c.getState_Mirror() : false,
        pins
      });
    }
    out.sheets.push({ uuid: s.uuid, name: s.name, targets: found });
  }
  return out;
})();
