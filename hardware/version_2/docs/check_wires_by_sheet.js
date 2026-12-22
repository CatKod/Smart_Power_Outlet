// Check exact wires on COMM_AND_I2C that touch net names
const out = {};
for (const [sheetName, doc] of [
  ["POWER_SUPPLY", "bb0f859a2f4ff512"],
  ["COMM_AND_I2C", "d57a17365c4242e4"],
  ["RELAY_3CH",    "d2bbca3a0eaea884"],
  ["MCU_ESP32S3",  "7688e5268dd3ee50"],
]) {
  await eda.dmt_EditorControl.openDocument(doc);
  await new Promise(r => setTimeout(r, 400));
  const ws = await eda.sch_PrimitiveWire.getAll();
  const netCounts = {};
  for (const w of ws) {
    const n = w.getState_Net ? w.getState_Net() : (w.net || "");
    netCounts[n] = (netCounts[n] || 0) + 1;
  }
  out[sheetName] = { totalWires: ws.length, nets: netCounts };
}
return out;
