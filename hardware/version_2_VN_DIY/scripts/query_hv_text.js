const strings = (await eda.pcb_PrimitiveString.getAll()) || [];
const MIL = 39.37007874;
const hvStrings = strings.filter(s => (s.x / MIL) < 60).map(s => ({
  id: s.primitiveId, text: s.text, layer: s.layer, x: +(s.x/MIL).toFixed(2), y: +(s.y/MIL).toFixed(2), rot: s.rotation
}));
return { count: hvStrings.length, hvStrings };
