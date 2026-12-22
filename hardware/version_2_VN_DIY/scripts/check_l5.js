const polys = (await eda.pcb_PrimitivePolyline.getAll()) || [];
const l5 = polys.filter(p => p.layer === 5 || p.layerId === 5).map(p => ({id: p.primitiveId, layer: p.layer, layerId: p.layerId, w_mm: +(p.lineWidth/39.37007874).toFixed(2), poly: p.polygon}));
const allPolysSample = polys.slice(0, 5).map(p => ({id: p.primitiveId, layer: p.layer, layerId: p.layerId, w: p.lineWidth}));
return { polyTotal: polys.length, l5Count: l5.length, l5, allPolysSample };
