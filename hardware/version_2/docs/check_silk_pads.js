const strs = await eda.pcb_PrimitiveString.getAll(3); const pads = await eda.pcb_PrimitivePad.getAll(); return { silkCount: strs ? strs.length : 0, freePadCount: pads ? pads.length : 0 };
