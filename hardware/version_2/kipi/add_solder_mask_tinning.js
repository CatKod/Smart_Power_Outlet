async function run() {
  const K = 39.37007874;
  const wMil = 2.30 * K; // 90.55 mil = 2.30 mm (within 2.2-2.4 mm; leftmost edge = 14.35 mm > 14.0 mm!)
  const poly = eda.pcb_MathPolygon.createPolygon([
    15.5 * K, 81.0 * K,
    'L',
    21.0 * K, 75.5 * K,
    21.0 * K, 70.0 * K
  ]);
  const pl = await eda.pcb_PrimitivePolyline.create('', 5, poly, wMil, true);
  if (!pl) throw new Error('pcb_PrimitivePolyline.create returned null');
  return {
    ok: true,
    primitiveId: pl.getState_PrimitiveId(),
    layer: pl.getState_Layer(),
    lineWidthMil: pl.getState_LineWidth(),
    widthMm: +(pl.getState_LineWidth() / K).toFixed(3),
    source: pl.getState_Polygon().getSource()
  };
}
return await run();
