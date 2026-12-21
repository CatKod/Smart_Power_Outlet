async function run() {
  const op = __CLI__.args.op;
  if (op === 'generate') {
    const f = await eda.pcb_ManufactureData.get3DFile(
      'SmartOutlet_v2_3D', 'step', ['Component Model'], 'Outfit', true
    );
    if (!f) throw new Error('get3DFile returned null');
    const buf = new Uint8Array(await f.arrayBuffer());
    globalThis.__GATE8_STEP = buf;
    return { name: f.name, size: buf.length, type: f.type };
  } else if (op === 'chunk') {
    const buf = globalThis.__GATE8_STEP;
    if (!buf) throw new Error('no cached step buffer');
    const start = __CLI__.args.start;
    const end = Math.min(buf.length, start + __CLI__.args.len);
    const slice = buf.subarray(start, end);
    let bin = '';
    const c = 0x8000;
    for (let i = 0; i < slice.length; i += c) {
      bin += String.fromCharCode.apply(null, slice.subarray(i, i + c));
    }
    if (end >= buf.length) delete globalThis.__GATE8_STEP;
    return { start, end, total: buf.length, b64: btoa(bin) };
  }
}
return await run();
