(async () => {
  const layers = await eda.pcb_Layer.getAllLayers();
  const cu = layers.filter(l => l.id === 1 || l.id === 2 || l.id === 11);
  const layerMethods = Object.getOwnPropertyNames(Object.getPrototypeOf(eda.pcb_Layer));
  const mfgMethods = eda.pcb_ManufactureData ? Object.getOwnPropertyNames(Object.getPrototypeOf(eda.pcb_ManufactureData)) : [];
  const pours = await eda.pcb_PrimitivePour.getAll();
  const pourInfo = pours.map(p => ({
    id: p.getState_PrimitiveId(),
    net: p.getState_Net(),
    layer: p.getState_Layer(),
    keys: Object.getOwnPropertyNames(Object.getPrototypeOf(p)).filter(k => /island|dead|remove|copper|pour/i.test(k))
  }));
  return { cu, layerMethods, mfgMethods, pourInfo };
})()
