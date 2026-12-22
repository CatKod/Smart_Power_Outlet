async function run() {
  const kind = __CLI__.args.kind;
  let f = null;
  if (kind === 'gerber') {
    f = await eda.pcb_ManufactureData.getGerberFile(
      'Gerber_SmartOutlet_v2_VN_DIY_2oz', false, 'mm', { integerNumber: 4, decimalNumber: 5 }
    );
  } else if (kind === 'bom_csv') {
    f = await eda.pcb_ManufactureData.getBomFile('BOM_VN_DIY_raw', 'csv');
  } else if (kind === 'epro2') {
    f = await eda.sys_FileManager.getProjectArchiveFile('SmartOutlet_v2_VN_DIY_final');
  }
  if (!f) throw new Error('Exporter returned null/undefined for ' + kind);
  const buf = new Uint8Array(await f.arrayBuffer());
  let bin = '';
  const chunk = 0x8000;
  for (let i = 0; i < buf.length; i += chunk) {
    bin += String.fromCharCode.apply(null, buf.subarray(i, i + chunk));
  }
  return { name: f.name, size: buf.length, type: f.type, b64: btoa(bin) };
}
return await run();
