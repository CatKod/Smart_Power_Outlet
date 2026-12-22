return await (async () => {
  await eda.dmt_EditorControl.openDocument('4a4f36dcaad0929a'); // PCB1
  await new Promise(r => setTimeout(r, 500));
  const methods = Object.keys(eda.pcb_Document || {}).filter(k => typeof eda.pcb_Document[k] === 'function');
  const schMethods = Object.keys(eda.sch_Document || {}).filter(k => typeof eda.sch_Document[k] === 'function');
  const dmtPcb = Object.keys(eda.dmt_Pcb || {}).filter(k => typeof eda.dmt_Pcb[k] === 'function');
  return { pcb_Document: methods, sch_Document: schMethods, dmt_Pcb };
})();
