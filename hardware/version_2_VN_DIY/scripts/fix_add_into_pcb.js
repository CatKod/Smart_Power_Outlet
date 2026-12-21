return await (async () => {
  const sheets = ['bb0f859a2f4ff512', 'd57a17365c4242e4', 'd2bbca3a0eaea884'];
  const targets = new Set(['J1','J2','J3','J4','F1','U2','U4','U5','Q1','Q2','Q3','Q9','Q10','Q_LV1','Q_LV2']);
  const fixed = [];

  for (const suuid of sheets) {
    await eda.dmt_EditorControl.openDocument(suuid);
    await new Promise(r => setTimeout(r, 350));
    const comps = (await eda.sch_PrimitiveComponent.getAll()) || [];
    for (const c of comps) {
      const des = c.getState_Designator ? c.getState_Designator() : '';
      if (!targets.has(des)) continue;
      const pid = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
      await eda.sch_PrimitiveComponent.modify(pid, { addIntoBom: true, addIntoPcb: true });
      fixed.push(des);
    }
    if (suuid === 'd57a17365c4242e4') {
      // Clear duplicate net names on left/right USB_DP/DN stubs so ONENETNAME warn disappears
      try { await eda.sch_PrimitiveWire.modify('b9bca2bf3a0515d3', { net: '' }); } catch(e){}
      try { await eda.sch_PrimitiveWire.modify('8d8a18e8a3770fda', { net: '' }); } catch(e){}
    }
    await eda.sch_Document.save();
  }

  const erc = await eda.sch_Drc.check(false, false, true);
  const netlist = await eda.sch_Netlist.getNetlist();
  return { fixed, erc, netlist };
})();
