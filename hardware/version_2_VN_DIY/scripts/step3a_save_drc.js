await eda.pcb_Document.save();
const drc = await eda.pcb_Drc.check(false, true, true);
return { saved: true, drc };
