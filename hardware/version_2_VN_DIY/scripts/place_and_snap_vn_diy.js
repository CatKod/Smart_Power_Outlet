return await (async () => {
  const MM = 1 / 0.0254; // mm -> mil (EasyEDA Pro PCB API uses mil)
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a');
  await new Promise(r => setTimeout(r, 400));

  const placements = {
    'J1':    { x: 9.0,   y: 86.0, rot: 90 },
    'J2':    { x: 9.0,   y: 64.0, rot: 90 },
    'J3':    { x: 9.0,   y: 42.0, rot: 90 },
    'J4':    { x: 9.0,   y: 20.0, rot: 90 },
    'F1':    { x: 21.0,  y: 82.0, rot: 90 },
    'U2':    { x: 85.0,  y: 64.0, rot: 270 },
    'U4':    { x: 85.0,  y: 42.0, rot: 270 },
    'U5':    { x: 85.0,  y: 20.0, rot: 270 },
    'Q1':    { x: 67.0,  y: 64.0, rot: 90 },
    'Q2':    { x: 67.0,  y: 42.0, rot: 90 },
    'Q3':    { x: 67.0,  y: 20.0, rot: 90 },
    'Q9':    { x: 136.0, y: 41.5, rot: 0 },
    'Q10':   { x: 136.0, y: 48.0, rot: 0 },
    'Q_LV1': { x: 106.0, y: 21.0, rot: 0 },
    'Q_LV2': { x: 116.5, y: 21.0, rot: 0 }
  };

  const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
  const moved = [];
  for (const c of comps) {
    const des = c.getState_Designator ? c.getState_Designator() : '';
    if (!placements[des]) continue;
    const pid = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
    const p = placements[des];
    await eda.pcb_PrimitiveComponent.modify(pid, {
      x: +(p.x * MM).toFixed(3),
      y: +(p.y * MM).toFixed(3),
      rotation: p.rot
    });
    moved.push(`${des}@(${p.x},${p.y})r${p.rot}`);
  }

  // Snap HV track endpoints cleanly to exact new 5.08mm / 22.50mm pad centers
  const lineFixes = [
    // J1.1 -> F1.1 ($2N38)
    { pid: 'a65ec4a158ceecd9', x1: 9.0,  y1: 80.92, x2: 15.5, y2: 81.0 },
    { pid: 'd694ef2697649289', x1: 21.0, y1: 75.5,  x2: 21.0, y2: 70.75 },
    // F1.2 -> RV1 (HV_L_FUSED)
    { pid: 'cba7888018076054', x1: 21.0, y1: 93.25, x2: 26.0, y2: 93.25 },
    { pid: '4ead4e1034e737c3', x1: 26.0, y1: 93.25, x2: 30.2, y2: 89.75 },
    // PE bus & J1..J4.3 stubs
    { pid: '1a08fa8da0f14d85', x1: 9.0, y1: 91.08, x2: 3.2, y2: 91.08 },
    { pid: 'beea019516aa7450', x1: 3.2, y1: 91.08, x2: 3.2, y2: 69.08 },
    { pid: 'e996f6e6ea9194de', x1: 3.2, y1: 69.08, x2: 9.0, y2: 69.08 },
    { pid: '1776e94282ad2c98', x1: 3.2, y1: 69.08, x2: 3.2, y2: 47.08 },
    { pid: '1fc77e6f6fe0d676', x1: 3.2, y1: 47.08, x2: 9.0, y2: 47.08 },
    { pid: 'd51f51429dc27996', x1: 3.2, y1: 47.08, x2: 3.2, y2: 25.08 },
    { pid: '703475880d5559ce', x1: 3.2, y1: 25.08, x2: 9.0, y2: 25.08 },
    // J2..J4.1 L_OUT stubs
    { pid: '8e83eb1290ed1061', x1: 9.0, y1: 58.92, x2: 15.0, y2: 59.0 },
    { pid: 'a6472d61367eb499', x1: 9.0, y1: 36.92, x2: 15.0, y2: 37.0 },
    { pid: 'a29ef5fcd1f154ab', x1: 9.0, y1: 14.92, x2: 15.0, y2: 15.0 }
  ];
  for (const lf of lineFixes) {
    await eda.pcb_PrimitiveLine.modify(lf.pid, {
      startX: +(lf.x1 * MM).toFixed(3),
      startY: +(lf.y1 * MM).toFixed(3),
      endX:   +(lf.x2 * MM).toFixed(3),
      endY:   +(lf.y2 * MM).toFixed(3)
    });
  }

  // Update Top Solder Mask tinning window (Layer 5, 2.30 mm wide, dam kept at X < 14 mm)
  try { await eda.pcb_PrimitivePolyline.delete('c39df52f925c5f9c'); } catch(e){}
  const poly = eda.pcb_MathPolygon.createPolygon([
    +(15.5 * MM).toFixed(3), +(81.0 * MM).toFixed(3),
    'L',
    +(21.0 * MM).toFixed(3), +(75.5 * MM).toFixed(3),
    +(21.0 * MM).toFixed(3), +(70.75 * MM).toFixed(3)
  ]);
  await eda.pcb_PrimitivePolyline.create('', 5, poly, +(2.30 * MM).toFixed(3), true);

  // Rip up SELV tracks on nets directly touching swapped SELV parts so rerouting is crisp & collision-free
  const ripNets = new Set([
    '$4N268','$4N271','$4N272','$4N274',
    '$4N281','$4N284','$4N285','$4N287',
    '$4N294','$4N297','$4N298','$4N300',
    '$3N680','$3N681','$3N682','$3N683',
    '$3N695','$3N699','PZEM_UART_TX','PZEM_UART_RX'
  ]);
  const allLines = (await eda.pcb_PrimitiveLine.getAll()) || [];
  let rippedLines = 0;
  for (const l of allLines) {
    const net = l.getState_Net ? l.getState_Net() : '';
    if (ripNets.has(net)) {
      await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
      rippedLines++;
    }
  }
  const allVias = (await eda.pcb_PrimitiveVia.getAll()) || [];
  let rippedVias = 0;
  for (const v of allVias) {
    const net = v.getState_Net ? v.getState_Net() : '';
    if (ripNets.has(net)) {
      await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
      rippedVias++;
    }
  }

  await eda.pcb_Document.save();
  return { moved, rippedLines, rippedVias };
})();
