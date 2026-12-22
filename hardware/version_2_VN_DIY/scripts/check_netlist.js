const fPcb = await eda.pcb_ManufactureData.getNetlistFile('JLCEDA');
const pcbTxt = fPcb ? await fPcb.text() : null;
const comps = await eda.pcb_PrimitiveComponent.getAll();
const pads = await eda.pcb_PrimitivePad.getAll();
const hvNets = new Set(['PE','HV_N','$2N38','HV_L_FUSED','$4N277','$4N290','$4N303']);
// Check if any track has a net not in pads, or if any pad net is empty
const padNets = new Set(pads.map(p => p.net).filter(Boolean));
const lines = await eda.pcb_PrimitiveLine.getAll();
const extraLineNets = [...new Set(lines.map(l => l.net).filter(n => n && !padNets.has(n)))];
// Check drc without strict/schematic? Check signature of pcb_Drc.check
return {
  compCount: comps.length,
  extraLineNets,
  pcbNetSample: pcbTxt ? pcbTxt.slice(0, 600) : null,
  drcSig: eda.pcb_Drc.check.toString().slice(0, 200)
};
