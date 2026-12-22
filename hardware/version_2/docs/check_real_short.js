const res = await eda.sch_Drc.check(false, false, true);
const g = (Array.isArray(res) ? res : []).filter(x => x.rule === "GLOBALNETSHORTED");
const nl = await eda.sch_Netlist.getNetlist("JLCEDA");
return {
  globalShortCount: g.length,
  firstRuleSample: g[0] ? { net: g[0].net, prims: g[0].primitives.slice(0, 6) } : null,
  netlistType: typeof nl,
  netlistPreview: typeof nl === "string" ? nl.slice(0, 1200) : Object.keys(nl || {}).slice(0, 10)
};
