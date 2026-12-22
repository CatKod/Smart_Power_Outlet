return await (async () => {
  const LIB = '0819f05c4eef4c71ace90d822a990e87';
  const DEV = {
    PC817:  { libraryUuid: LIB, uuid: '7240a6ad4e60488989a1215ec4228ffb' },
    KF301:  { libraryUuid: LIB, uuid: '9846f1c88f8947988f3c03cf89404499' },
    FUSE:   { libraryUuid: LIB, uuid: 'f269fc0d1cc046f49ee21868724030d0' },
    M2N7000:{ libraryUuid: LIB, uuid: '13dd993e358d48509ba4015351897cd6' },
    S8050:  { libraryUuid: LIB, uuid: 'a7113481d5a94ac885c18cacf55f32d7' }
  };

  const log = [];

  async function findByDes(des) {
    const comps = (await eda.sch_PrimitiveComponent.getAll()) || [];
    for (const c of comps) {
      const d = c.getState_Designator ? c.getState_Designator() : '';
      if (d === des) return c;
    }
    return null;
  }

  async function replaceByDes(des, dev, x, y, rot, extraProps) {
    const old = await findByDes(des);
    if (old) {
      const oldPid = old.getState_PrimitiveId ? old.getState_PrimitiveId() : old.primitiveId;
      await eda.sch_PrimitiveComponent.delete(oldPid);
    }
    const c = await eda.sch_PrimitiveComponent.create(dev, x, y, undefined, rot, false, false, false);
    const newPid = c.getState_PrimitiveId ? c.getState_PrimitiveId() : c.primitiveId;
    const props = Object.assign({ designator: des }, extraProps || {});
    await eda.sch_PrimitiveComponent.modify(newPid, props);
    log.push(`Replaced ${des} -> ${newPid} @(${x},${y}) rot=${rot}`);
    return newPid;
  }

  // 1. POWER_SUPPLY
  await eda.dmt_EditorControl.openDocument('bb0f859a2f4ff512');
  await new Promise(r => setTimeout(r, 400));
  await replaceByDes('J1', DEV.KF301, 120, 560, 180, { name: 'KF301-3P 5.08mm' });
  await replaceByDes('F1', DEV.FUSE,  255, 595,   0, { name: 'Fuse Holder 5x20mm (10A/250V)' });
  await eda.sch_Document.save();
  log.push('Saved POWER_SUPPLY');

  // 2. COMM_AND_I2C
  await eda.dmt_EditorControl.openDocument('d57a17365c4242e4');
  await new Promise(r => setTimeout(r, 400));
  const desd = await findByDes('D_ESD');
  if (desd) {
    await eda.sch_PrimitiveComponent.delete(desd.getState_PrimitiveId());
    try { await eda.sch_PrimitiveComponent.delete('621c295bae0dea74'); } catch(e){}
    try { await eda.sch_PrimitiveWire.delete('e77b8edacdf58052'); } catch(e){}
    try { await eda.sch_PrimitiveWire.delete('2fc4d187dbd0bfd4'); } catch(e){}
    await eda.sch_PrimitiveWire.create([330, 565, 450, 565]);
    await eda.sch_PrimitiveWire.create([330, 625, 450, 625]);
    log.push('Removed D_ESD and bridged USB_DP/USB_DN');
  }

  await replaceByDes('Q9',    DEV.S8050,   845, 640, 0, { name: 'S8050 (TO-92)' });
  await replaceByDes('Q10',   DEV.S8050,   845, 550, 0, { name: 'S8050 (TO-92)' });
  await replaceByDes('Q_LV1', DEV.M2N7000, 405, 375, 0, { name: '2N7000 (TO-92)' });
  await replaceByDes('Q_LV2', DEV.M2N7000, 405, 265, 0, { name: '2N7000 (TO-92)' });

  try {
    await eda.sch_PrimitiveWire.delete('58a86a6bdd05673a');
    await eda.sch_PrimitiveWire.create([300, 355, 415, 355]);
    await eda.sch_PrimitiveWire.create([350, 355, 350, 385]);
    await eda.sch_PrimitiveComponent.createNetFlag('Power', '+3V3', 385, 375, 0);
    await eda.sch_PrimitiveWire.delete('96c044fe09f3ae00');
    await eda.sch_PrimitiveWire.create([300, 245, 415, 245]);
    await eda.sch_PrimitiveWire.create([350, 245, 350, 275]);
    await eda.sch_PrimitiveComponent.createNetFlag('Power', '+3V3', 385, 265, 0);
    log.push('Fixed Q_LV1/Q_LV2 Gate=+3V3 and Source=PZEM_UART_TX/RX');
  } catch (e) {
    log.push('Q_LV wire fix err: ' + String(e));
  }

  await eda.sch_Document.save();
  log.push('Saved COMM_AND_I2C');

  // 3. RELAY_3CH
  await eda.dmt_EditorControl.openDocument('d2bbca3a0eaea884');
  await new Promise(r => setTimeout(r, 400));
  await replaceByDes('U2', DEV.PC817, 305, 655, 0, { name: 'PC817 (DIP-4)' });
  await replaceByDes('U4', DEV.PC817, 305, 495, 0, { name: 'PC817 (DIP-4)' });
  await replaceByDes('U5', DEV.PC817, 305, 335, 0, { name: 'PC817 (DIP-4)' });

  await replaceByDes('Q1', DEV.S8050, 530, 645, 0, { name: 'S8050 (TO-92)' });
  await replaceByDes('Q2', DEV.S8050, 530, 485, 0, { name: 'S8050 (TO-92)' });
  await replaceByDes('Q3', DEV.S8050, 530, 325, 0, { name: 'S8050 (TO-92)' });

  await replaceByDes('J2', DEV.KF301, 1055, 655, 0, { name: 'KF301-3P 5.08mm' });
  await replaceByDes('J3', DEV.KF301, 1055, 495, 0, { name: 'KF301-3P 5.08mm' });
  await replaceByDes('J4', DEV.KF301, 1055, 335, 0, { name: 'KF301-3P 5.08mm' });

  await eda.sch_Document.save();
  log.push('Saved RELAY_3CH');

  // Run Schematic ERC & Netlist check
  let erc = null;
  try { erc = await eda.sch_Drc.check(false, false, true); } catch (e) { erc = { err: String(e) }; }
  let netlist = null;
  try { netlist = await eda.sch_Netlist.getNetlist(); } catch (e) { netlist = { err: String(e) }; }

  return { log, erc, netlist };
})();
