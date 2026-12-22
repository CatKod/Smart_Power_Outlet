const hvNets = new Set(['PE','HV_N','$2N38','HV_L_FUSED','$4N277','$4N290','$4N303']);
const lines = (await eda.pcb_PrimitiveLine.getAll()) || [];
const hvLines = lines.filter(l => hvNets.has(l.net) || l.layerId === 5).map(l => ({
  id: l.primitiveId, net: l.net, layer: l.layerId, w_mm: +(l.lineWidth/39.37007874).toFixed(2),
  x1: +(l.startX/39.37007874).toFixed(2), y1: +(l.startY/39.37007874).toFixed(2),
  x2: +(l.endX/39.37007874).toFixed(2), y2: +(l.endY/39.37007874).toFixed(2)
}));
const polys = (await eda.pcb_PrimitivePolyline.getAll()) || [];
const l5Polys = polys.filter(p => p.layerId === 5 || hvNets.has(p.net)).map(p => ({
  id: p.primitiveId, net: p.net, layer: p.layerId, w_mm: +(p.lineWidth/39.37007874).toFixed(2),
  poly: p.polygon ? p.polygon.polygon : null
}));
const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
const hvComps = comps.filter(c => ['J1','J2','J3','J4','F1','RV1','PS1','K1','K2','K3'].includes(c.designator)).map(c => ({
  id: c.primitiveId, des: c.designator, x_mm: +(c.x/39.37007874).toFixed(2), y_mm: +(c.y/39.37007874).toFixed(2), rot: c.rotation, fp: c.footprintName
}));
return { hvLinesCount: hvLines.length, hvLines, l5Polys, hvComps };
