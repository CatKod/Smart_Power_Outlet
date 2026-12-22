const res = await eda.sch_Drc.check(false, false, true);
return Array.isArray(res) ? res.filter(x => JSON.stringify(x).includes("GLOBALNETSHORTED")) : res;
