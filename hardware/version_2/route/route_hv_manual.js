// Gate 6A — Manual Deterministic Routing of ALL 7 AC 220V HV Nets (excludeNets)
// All tracks strictly X <= 50.5mm (keeping >= 8.5mm physical gap to SELV >= 59.3mm!),
// locked (primitiveLock = true) so FreeRouting CANNOT touch or modify any HV net!

await eda.dmt_EditorControl.openDocument("4a4f36dcaad0929a");
await new Promise(r => setTimeout(r, 600));
const MM2MIL = 39.37007874;

const EXCLUDE_NETS = new Set(["$2N38", "HV_L_FUSED", "$4N277", "$4N290", "$4N303", "HV_N", "PE"]);

// Clean any prior tracks on HV nets before redrawing
const oldLines = await eda.pcb_PrimitiveLine.getAll();
const toDel = [];
for (const l of (oldLines || [])) {
  const n = l.getState_Net ? l.getState_Net() : (l.net || "");
  if (EXCLUDE_NETS.has(n)) toDel.push(l);
}
if (toDel.length) await eda.pcb_PrimitiveLine.delete(toDel);

// Helper: draw locked multi-segment trace in mm (layer: 1=Top, 2=Bottom)
let segCount = 0;
async function trace(net, layer, widthMm, ptsMm) {
  const wMil = Math.round(widthMm * MM2MIL * 10) / 10;
  for (let i = 0; i < ptsMm.length - 1; i++) {
    const [x1, y1] = ptsMm[i];
    const [x2, y2] = ptsMm[i + 1];
    const res = await eda.pcb_PrimitiveLine.create(
      net, layer,
      Math.round(x1 * MM2MIL * 10) / 10, Math.round(y1 * MM2MIL * 10) / 10,
      Math.round(x2 * MM2MIL * 10) / 10, Math.round(y2 * MM2MIL * 10) / 10,
      wMil, true
    );
    if (!res) throw new Error(`Failed HV line ${net} seg ${i}`);
    segCount++;
  }
}

// ============================================================================
// 1. PE (Protective Earth) — TOP LAYER (1), Far-left spine X=3.2mm, 2.0mm wide
// ============================================================================
await trace("PE", 1, 1.8, [[9.0, 91.0], [3.2, 91.0]]);
await trace("PE", 1, 2.0, [[3.2, 91.0], [3.2, 25.0]]);
await trace("PE", 1, 1.8, [[3.2, 69.0], [9.0, 69.0]]);
await trace("PE", 1, 1.8, [[3.2, 47.0], [9.0, 47.0]]);
await trace("PE", 1, 1.8, [[3.2, 25.0], [9.0, 25.0]]);

// ============================================================================
// 2. HV_N (Neutral, 10A 2oz) — BOTTOM LAYER (2), Vertical spine X=16.0mm, 3.0mm wide
//    Tapered 1.8mm at 5mm-pitch terminal pads for >= 1.6mm L-to-N clearance!
// ============================================================================
await trace("HV_N", 2, 1.8, [[9.0, 86.0], [16.0, 86.0]]);
await trace("HV_N", 2, 3.0, [[16.0, 86.0], [16.0, 20.0]]);
await trace("HV_N", 2, 1.8, [[16.0, 64.0], [9.0, 64.0]]);
await trace("HV_N", 2, 1.8, [[16.0, 42.0], [9.0, 42.0]]);
await trace("HV_N", 2, 1.8, [[16.0, 20.0], [9.0, 20.0]]);
// Branch on BOTTOM layer to RV1.1 (27.8, 82.25) -> PS1.1 (36.7, 92.0) (<= 0.5A PSU input)
await trace("HV_N", 2, 1.5, [[16.0, 86.0], [24.0, 86.0], [27.8, 82.25]]);
await trace("HV_N", 2, 1.5, [[27.8, 82.25], [33.0, 87.5], [33.0, 92.0], [36.7, 92.0]]);

// ============================================================================
// 3. $2N38 (HV_L_IN, 10A 2oz) — TOP LAYER (1), J1.1 (9, 81) -> F1.1 (21, 70)
// ============================================================================
await trace("$2N38", 1, 1.8, [[9.0, 81.0], [15.5, 81.0]]);
await trace("$2N38", 1, 3.0, [[15.5, 81.0], [21.0, 75.5], [21.0, 70.0]]);

// ============================================================================
// 4. $4N277 / $4N290 / $4N303 (HV_L_OUT1/2/3, 10A 2oz) — TOP LAYER (1), 3.0mm wide!
// ============================================================================
// CH1: J2.1 (9, 59) -> K1.3 (34.12, 70)
await trace("$4N277", 1, 1.8, [[9.0, 59.0], [15.0, 59.0]]);
await trace("$4N277", 1, 3.0, [[15.0, 59.0], [23.0, 59.0], [29.0, 70.0], [34.12, 70.0]]);
// CH2: J3.1 (9, 37) -> K2.3 (34.12, 48)
await trace("$4N290", 1, 1.8, [[9.0, 37.0], [15.0, 37.0]]);
await trace("$4N290", 1, 3.0, [[15.0, 37.0], [23.0, 37.0], [29.0, 48.0], [34.12, 48.0]]);
// CH3: J4.1 (9, 15) -> K3.3 (34.12, 26)
await trace("$4N303", 1, 1.8, [[9.0, 15.0], [15.0, 15.0]]);
await trace("$4N303", 1, 3.0, [[15.0, 15.0], [23.0, 15.0], [29.0, 26.0], [34.12, 26.0]]);

// ============================================================================
// 5. HV_L_FUSED (Main Fused Line, 10A+ 2oz)
//    - TOP LAYER (1): F1.2 (21, 94) -> RV1.2 (30.2, 89.75) -> PS1.2 (36.7, 86.0)
//      (cleanly ABOVE Bottom-layer HV_N without touching!)
//    - BOTTOM LAYER (2): PS1.2 (36.7, 86.0) -> vertical spine X=27.5mm (11.5mm clear of HV_N!)
//      -> 3 horizontal branches straight down K1/K2/K3 center channel (Y=64, 42, 20) to COM (48.87)!
// ============================================================================
await trace("HV_L_FUSED", 1, 3.0, [[21.0, 94.0], [26.0, 94.0], [30.2, 89.75], [36.7, 86.0]]);
// Drop from through-hole pad PS1.2 (36.7, 86.0) on BOTTOM layer cleanly around RV1.1 to spine X=27.5mm
await trace("HV_L_FUSED", 2, 3.2, [[36.7, 86.0], [36.7, 77.5], [27.5, 77.5], [27.5, 20.0]]);
// Branch into K1.1 COM (48.87, 64.0) — 2.5mm trunk tapered to 2.0mm inside relay for >=4.1mm clearance to coils
await trace("HV_L_FUSED", 2, 2.5, [[27.5, 64.0], [42.0, 64.0]]);
await trace("HV_L_FUSED", 2, 2.0, [[42.0, 64.0], [48.87, 64.0]]);
// Branch into K2.1 COM (48.87, 42.0)
await trace("HV_L_FUSED", 2, 2.5, [[27.5, 42.0], [42.0, 42.0]]);
await trace("HV_L_FUSED", 2, 2.0, [[42.0, 42.0], [48.87, 42.0]]);
// Branch into K3.1 COM (48.87, 20.0)
await trace("HV_L_FUSED", 2, 2.5, [[27.5, 20.0], [42.0, 20.0]]);
await trace("HV_L_FUSED", 2, 2.0, [[42.0, 20.0], [48.87, 20.0]]);

return { ok: true, hvNetsRouted: 7, segmentsLocked: segCount };
