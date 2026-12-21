const findings = [];
function ptOnSeg(px, py, x1, y1, x2, y2, eps = 0.5) {
  return (Math.min(x1,x2)-eps <= px && px <= Math.max(x1,x2)+eps) &&
         (Math.min(y1,y2)-eps <= py && py <= Math.max(y1,y2)+eps) &&
         Math.abs((x2-x1)*(py-y1) - (y2-y1)*(px-x1)) <= eps * (Math.abs(x2-x1)+Math.abs(y2-y1)+1);
}
for (const [name, doc] of [
  ["POWER_SUPPLY", "bb0f859a2f4ff512"],
  ["COMM_AND_I2C", "d57a17365c4242e4"],
  ["RELAY_3CH",    "d2bbca3a0eaea884"],
  ["MCU_ESP32S3",  "7688e5268dd3ee50"],
]) {
  await eda.dmt_EditorControl.openDocument(doc);
  await new Promise(r => setTimeout(r, 300));
  const ws = await eda.sch_PrimitiveWire.getAll();
  const cs = await eda.sch_PrimitiveComponent.getAll();
  const flags = [];
  for (const c of cs) {
    const ct = c.getState_ComponentType ? c.getState_ComponentType() : (c.componentType || "");
    if (ct === "netflag" || ct === "netport") {
      flags.push({
        ct,
        net: c.getState_Net ? c.getState_Net() : (c.net || ""),
        x: c.getState_X ? c.getState_X() : c.x,
        y: c.getState_Y ? c.getState_Y() : c.y,
      });
    }
  }
  // Check exact netnames on flags AND any two flags at same coord
  const seen = {};
  for (const f of flags) {
    const k = `${Math.round(f.x)},${Math.round(f.y)}`;
    if (seen[k] && seen[k] !== f.net) {
      findings.push({ sheet: name, type: "SAME_POS_FLAGS", k, nets: [seen[k], f.net] });
    }
    seen[k] = f.net;
  }
  // Check if any component pin is shorted between two rails via wire
  for (const w of ws) {
    const wnet = w.getState_Net ? w.getState_Net() : (w.net || "");
    const raw = w.getState_Line ? w.getState_Line() : (w.line || []);
    const pts = [];
    if (Array.isArray(raw) && raw.length >= 4 && typeof raw[0] === "number") {
      for (let i = 0; i < raw.length - 1; i += 2) pts.push([raw[i], raw[i+1]]);
    } else if (Array.isArray(raw) && Array.isArray(raw[0])) {
      for (const seg of raw) {
        if (typeof seg[0] === "number") {
          for (let i = 0; i < seg.length - 1; i += 2) pts.push([seg[i], seg[i+1]]);
        }
      }
    }
    const hitNets = new Set();
    for (const f of flags) {
      for (let i = 0; i < pts.length - 1; i++) {
        if (ptOnSeg(f.x, f.y, pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1])) {
          if (f.net) hitNets.add(f.net);
        }
      }
    }
    if (hitNets.size > 1) {
      findings.push({ sheet: name, type: "WIRE_MULTI_FLAG", wnet, hitNets: [...hitNets], pts: pts.slice(0, 6) });
    }
  }
}
return findings;
