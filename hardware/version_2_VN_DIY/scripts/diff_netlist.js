const fPcb = await eda.pcb_ManufactureData.getNetlistFile('JLCEDA');
const pcb = JSON.parse(await fPcb.text());
// Open schematic page briefly to read schematic netlist, then restore PCB tab
const tabId = await eda.dmt_SelectControl.getCurrentDocumentInfo();
const schTab = await eda.dmt_EditorControl.openDocument('80ba1b5b11c9f3f5');
const fSch = await eda.sch_ManufactureData.getNetlistFile('JLCEDA');
const sch = fSch ? JSON.parse(await fSch.text()) : null;
// Switch back to PCB1
await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
if (!sch) return { err: 'still no sch netlist' };

const pByDes = Object.fromEntries(Object.values(pcb.components || {}).map(c => [c.props.Designator, c]));
const sByDes = Object.fromEntries(Object.values(sch.components || {}).map(c => [c.props.Designator, c]));
const onlyPcb = Object.keys(pByDes).filter(d => !sByDes[d]);
const onlySch = Object.keys(sByDes).filter(d => !pByDes[d]);
const uidDiffs = [];
const pinDiffs = [];
for (const d of Object.keys(sByDes)) {
  if (!pByDes[d]) continue;
  const sc = sByDes[d], pc = pByDes[d];
  if (sc.props.Footprint !== pc.props.Footprint || sc.props['Unique ID'] !== pc.props['Unique ID']) {
    uidDiffs.push({ des: d, schFp: sc.props.Footprint, pcbFp: pc.props.Footprint });
  }
  if (JSON.stringify(sc.pins) !== JSON.stringify(pc.pins)) {
    pinDiffs.push({ des: d, schPins: sc.pins, pcbPins: pc.pins });
  }
}
return { onlyPcb, onlySch, uidDiffs, pinDiffs };
