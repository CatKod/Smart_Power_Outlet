async function run() {
  const kind = __CLI__.args.kind;
  let f = null;
  if (kind === 'gerber') {
    f = await eda.pcb_ManufactureData.getGerberFile(
      'Gerber_SmartOutlet_v2_2oz', false, 'mm', { integerNumber: 4, decimalNumber: 5 }
    );
  } else if (kind === 'bom_csv') {
    f = await eda.pcb_ManufactureData.getBomFile('BOM_SmartOutlet_v2', 'csv');
  } else if (kind === 'bom_xlsx') {
    f = await eda.pcb_ManufactureData.getBomFile('BOM_SmartOutlet_v2', 'xlsx');
  } else if (kind === 'cpl_csv') {
    f = await eda.pcb_ManufactureData.getPickAndPlaceFile('CPL_SmartOutlet_v2', 'csv', 'mm');
  } else if (kind === 'cpl_xlsx') {
    f = await eda.pcb_ManufactureData.getPickAndPlaceFile('CPL_SmartOutlet_v2', 'xlsx', 'mm');
  } else if (kind === 'step') {
    f = await eda.pcb_ManufactureData.get3DFile(
      'SmartOutlet_v2_3D', 'step', ['Component Model'], 'Outfit', true
    );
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
