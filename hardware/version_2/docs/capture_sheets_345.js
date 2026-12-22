const targets = [
  { name: "sheet3_comm",  doc: "d57a17365c4242e4" },
  { name: "sheet4_relay", doc: "d2bbca3a0eaea884" },
  { name: "sheet5_mcu",   doc: "7688e5268dd3ee50" },
];
const out = {};
for (const t of targets) {
  await eda.dmt_EditorControl.openDocument(t.doc);
  await new Promise(r => setTimeout(r, 800));
  try { await eda.dmt_EditorControl.zoomToAllPrimitives(); } catch (_) {}
  await new Promise(r => setTimeout(r, 500));
  const blob = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
  if (!blob) { out[t.name] = null; continue; }
  const buf = new Uint8Array(await blob.arrayBuffer());
  let bin = "";
  const chunk = 0x8000;
  for (let i = 0; i < buf.length; i += chunk) {
    bin += String.fromCharCode.apply(null, buf.subarray(i, i + chunk));
  }
  out[t.name] = btoa(bin);
}
return out;
