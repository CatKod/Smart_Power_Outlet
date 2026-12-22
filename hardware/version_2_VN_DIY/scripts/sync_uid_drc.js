const fPcb = await eda.pcb_ManufactureData.getNetlistFile('JLCEDA');
const pcb = JSON.parse(await fPcb.text());
await eda.dmt_EditorControl.openDocument('80ba1b5b11c9f3f5');
const fSch = await eda.sch_ManufactureData.getNetlistFile('JLCEDA');
const sch = JSON.parse(await fSch.text());
await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');

const sByDes = Object.fromEntries(Object.values(sch.components || {}).map(c => [c.props.Designator, c.props]));
const comps = await eda.pcb_PrimitiveComponent.getAll();
const updated = [];
for (const des of ['J1', 'F1']) {
  const c = comps.find(x => x.designator === des);
  const targetUid = sByDes[des]['Unique ID'];
  if (c && targetUid && c.uniqueId !== targetUid) {
    await eda.pcb_PrimitiveComponent.modify(c.primitiveId, { uniqueId: targetUid });
    updated.push({ des, oldUid: c.uniqueId, newUid: targetUid });
  }
}
await eda.pcb_Document.save();
const drcStrict = await eda.pcb_Drc.check(true, false, true);
return { updated, drcStrict };
