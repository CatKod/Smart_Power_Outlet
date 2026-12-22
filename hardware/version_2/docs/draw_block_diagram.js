// SmartOutlet_v2 - OVERVIEW Block Diagram (Gate 1)
// Styled strictly after the reference engineering PDF (Page 1: Overview.SchDoc):
//   - Soft cream-yellow blocks (#FFFFC8), crisp thin dark border (#4A3520), square corners
//   - Royal blue centered title ("OVERVIEW")
//   - Left column: Power Tree rail converters with +/- stub leads
//   - Center: Tall vertical MCU block ("MCU") with Sheet cross-reference
//   - Left & Right flanks: Functional blocks with orthogonal horizontal arrows + bus labels
//   - Sheet A4 Landscape: X [0..1170], Y [0..825], TitleBlock keepout: [468..1170, 0..198]

// 1. Clear previous graphic primitives on this page (keep A4 sheet frame)
const oldRects = await eda.sch_PrimitiveRectangle.getAll();
if (oldRects && oldRects.length) await eda.sch_PrimitiveRectangle.delete(oldRects);
const oldTexts = await eda.sch_PrimitiveText.getAll();
if (oldTexts && oldTexts.length) await eda.sch_PrimitiveText.delete(oldTexts);
const oldPolys = await eda.sch_PrimitivePolygon.getAll();
if (oldPolys && oldPolys.length) await eda.sch_PrimitivePolygon.delete(oldPolys);

// Palette matching the reference Overview.SchDoc
const FILL_CREAM = "#FFFFC8";
const BORDER = "#5C4033";
const TITLE_BLUE = "#1D4ED8";
const INK = "#111827";
const LINE_BLK = "#1F2937";
const HV_RED = "#B91C1C";
const MUTED = "#4B5563";

// Helpers (EasyEDA Pro schematic is Y-up; topLeftY = y + h)
async function drawRect(x, y, w, h, border = BORDER, fill = FILL_CREAM, lw = 1.0, lt = 0) {
  await eda.sch_PrimitiveRectangle.create(
    x, y + h, w, h, 0, 0, border, fill, lw, lt, 1
  );
}

async function drawText(x, y, content, color = INK, size = 9, bold = false, rotation = 0) {
  await eda.sch_PrimitiveText.create(
    x, y, content, rotation, color, null, size, bold, false, false, 0
  );
}

// Thin crisp polygon line segment (keeps schematic ERC clean with zero dummy nets)
async function drawLine(x1, y1, x2, y2, color = LINE_BLK, thickness = 1.0) {
  const dx = x2 - x1;
  const dy = y2 - y1;
  const len = Math.hypot(dx, dy) || 1;
  const nx = (-dy / len) * (thickness / 2);
  const ny = (dx / len) * (thickness / 2);
  await eda.sch_PrimitivePolygon.create(
    [x1 + nx, y1 + ny, x2 + nx, y2 + ny, x2 - nx, y2 - ny, x1 - nx, y1 - ny],
    color, color, 0.2, 0
  );
}

async function drawArrowHead(x, y, dir = "right", color = LINE_BLK) {
  const s = 5;
  let pts;
  if (dir === "right") pts = [x, y, x - s * 1.3, y + s * 0.7, x - s * 1.3, y - s * 0.7];
  else if (dir === "left") pts = [x, y, x + s * 1.3, y + s * 0.7, x + s * 1.3, y - s * 0.7];
  else if (dir === "up") pts = [x, y, x - s * 0.7, y - s * 1.3, x + s * 0.7, y - s * 1.3];
  else pts = [x, y, x - s * 0.7, y + s * 1.3, x + s * 0.7, y + s * 1.3];
  await eda.sch_PrimitivePolygon.create(pts, color, color, 0.2, 0);
}

async function drawHArrow(x1, y, x2, label = "", labelOffset = 0, bidi = false) {
  await drawLine(x1, y, x2, y, LINE_BLK, 1.0);
  if (x2 > x1) {
    await drawArrowHead(x2, y, "right", LINE_BLK);
    if (bidi) await drawArrowHead(x1, y, "left", LINE_BLK);
  } else {
    await drawArrowHead(x2, y, "left", LINE_BLK);
    if (bidi) await drawArrowHead(x1, y, "right", LINE_BLK);
  }
  if (label) {
    const lx = Math.min(x1, x2) + Math.abs(x2 - x1) / 2 - label.length * 2.5 + labelOffset;
    await drawText(lx, y + 6, label, INK, 7.5, false);
  }
}

// Power rail converter box with +/- stubs (matching left side of Overview.SchDoc)
async function drawPowerStage(x, y, w, h, title, sub, inLabel, outLabel, isHv = false) {
  const bColor = isHv ? HV_RED : BORDER;
  // Input stubs (+ top, - bottom)
  const stubLen = 40;
  const yTop = y + h * 0.72;
  const yBot = y + h * 0.28;
  await drawLine(x - stubLen, yTop, x, yTop, LINE_BLK, 1.0);
  await drawArrowHead(x, yTop, "right", LINE_BLK);
  await drawLine(x - stubLen, yBot, x, yBot, LINE_BLK, 1.0);
  await drawText(x - stubLen + 2, yTop + 5, "+", INK, 8, false);
  await drawText(x - stubLen + 2, yBot - 11, "-", INK, 8, false);
  if (inLabel) {
    await drawText(x - stubLen + 4, y + h * 0.44, inLabel, isHv ? HV_RED : INK, 7.5, false);
  }

  // Box
  await drawRect(x, y, w, h, bColor, FILL_CREAM, 1.1, 0);
  const tx = x + Math.max(6, (w - title.length * 5.2) / 2);
  if (sub) {
    await drawText(tx, y + h * 0.56, title, isHv ? HV_RED : INK, 8.5, true);
    const sx = x + Math.max(6, (w - sub.length * 4.5) / 2);
    await drawText(sx, y + h * 0.28, sub, MUTED, 7.5, false);
  } else {
    await drawText(tx, y + h * 0.43, title, isHv ? HV_RED : INK, 8.5, true);
  }

  // Output stubs (+ top, - bottom)
  if (outLabel !== null) {
    await drawLine(x + w, yTop, x + w + stubLen, yTop, LINE_BLK, 1.0);
    await drawArrowHead(x + w + stubLen, yTop, "right", LINE_BLK);
    await drawLine(x + w, yBot, x + w + stubLen, yBot, LINE_BLK, 1.0);
    await drawText(x + w + stubLen - 10, yTop + 5, "+", INK, 8, false);
    await drawText(x + w + stubLen - 10, yBot - 11, "-", INK, 8, false);
    if (outLabel) {
      await drawText(x + w + 8, y + h * 0.44, outLabel, INK, 7.5, false);
    }
  }
}

// Clean rectangular block with centered multi-line text (matching Overview.SchDoc)
async function drawBlock(x, y, w, h, lines, border = BORDER, fill = FILL_CREAM) {
  await drawRect(x, y, w, h, border, fill, 1.1, 0);
  const totalH = lines.length * 13;
  let curY = y + h / 2 + totalH / 2 - 10;
  for (const item of lines) {
    const txt = typeof item === "string" ? item : item.text;
    const col = typeof item === "string" ? INK : (item.color || INK);
    const sz = typeof item === "string" ? 8.5 : (item.size || 8.5);
    const bld = typeof item === "string" ? false : (item.bold || false);
    const estW = txt.length * (sz * 0.56);
    const tx = x + Math.max(6, (w - estW) / 2);
    await drawText(tx, curY, txt, col, sz, bld);
    curY -= 13;
  }
}

// ============================================================================
// PAGE TITLE (Royal Blue, centered top - exact style of Overview.SchDoc)
// ============================================================================
await drawText(445, 760, "Overview", TITLE_BLUE, 20, true);
await drawText(340, 738, "Smart Power Outlet v2  |  3-Channel Relay  |  1206 SMD  |  I2C 4-Pin  |  GPIO 3-Row Exp", MUTED, 8.5, false);

// ============================================================================
// LEFT COLUMN: POWER TREE (Exact vertical cascade style of Overview.SchDoc)
// ============================================================================
await drawText(76, 702, "POWER TREE", TITLE_BLUE, 9.5, true);

// Chain 1: 220VAC -> HLK-PM01 -> +5V -> AMS1117-3.3V -> +3.3V
await drawPowerStage(80, 628, 128, 52, "HLK-5M05", "AC-DC 5V/5W", "220VAC", "+5V", true);
await drawPowerStage(248, 628, 108, 52, "AMS1117-3.3", "LDO 3.3V", "", "+3.3V", false);

// Chain 2: USB-C 5V -> SS14 -> +5V_SYS
await drawPowerStage(80, 548, 128, 50, "USB-C + SS14", "Diode OR-ing", "5V USB", "+5V", false);

// Chain 3: Isolated 220VAC -> 3x Relay Coil / Contacts
await drawPowerStage(80, 466, 128, 50, "ISO RELAY CH1", "G5LE-1A4 10A", "220VAC", "LOAD1", true);
await drawPowerStage(80, 396, 128, 50, "ISO RELAY CH2", "G5LE-1A4 10A", "220VAC", "LOAD2", true);
await drawPowerStage(80, 326, 128, 50, "ISO RELAY CH3", "G5LE-1A4 10A", "220VAC", "LOAD3", true);

// Chain 4: Meter PZEM-004T
await drawPowerStage(80, 248, 128, 50, "PZEM-004T", "V3.0 Meter", "220VAC", "UART", true);

// Subtle vertical divider separating Power Tree from MCU Architecture
await drawLine(426, 224, 426, 718, "#CBD5E1", 0.9);

// ============================================================================
// CENTER: TALL MCU BLOCK ("MCU" rotated 90 deg, Sheet 5)
// ============================================================================
const mcuX = 676;
const mcuY = 236;
const mcuW = 148;
const mcuH = 468;
await drawRect(mcuX, mcuY, mcuW, mcuH, BORDER, FILL_CREAM, 1.3, 0);
await drawText(mcuX + 86, mcuY + 215, "MCU", INK, 22, true, 90);
await drawText(mcuX + 18, mcuY + 34, "ESP32-S3-WROOM-1", MUTED, 7.5, false);
await drawText(mcuX + 48, mcuY + 18, "(Sheet 5)", MUTED, 7.5, false);

// ============================================================================
// LEFT SIDE OF MCU: POWER, USB, DEBUG, PZEM, BUTTONS
// ============================================================================
const lx = 464;
const lw = 146;

// USB-C & CH340C (Sheet 3)
await drawBlock(lx, 636, lw, 60, [
  { text: "USB-C + CH340C", bold: true },
  "ESD USBLC6-2SC6",
  { text: "(Sheet 3)", color: MUTED, size: 7.5 }
]);
await drawHArrow(lx + lw, 666, mcuX, "USB/UART0", 0, true);

// Power Supply (Sheet 2)
await drawBlock(lx, 550, lw, 60, [
  { text: "POWER SUPPLY", bold: true },
  "220VAC / 5V / 3.3V",
  { text: "(Sheet 2)", color: MUTED, size: 7.5 }
]);
await drawHArrow(lx + lw, 580, mcuX, "3.3V", 0, false);

// PZEM-004T Interface (Sheet 3)
await drawBlock(lx, 462, lw, 62, [
  { text: "PZEM-004T V3.0", bold: true },
  "Level Shifter 5V<->3V3",
  { text: "(Sheet 3)", color: MUTED, size: 7.5 }
]);
await drawHArrow(lx + lw, 493, mcuX, "UART", 0, true);

// Debug UART0 Header (Sheet 3)
await drawBlock(lx, 376, lw, 58, [
  { text: "DEBUG UART0", bold: true },
  "Header XH2.54",
  { text: "(Sheet 3)", color: MUTED, size: 7.5 }
]);
await drawHArrow(lx + lw, 405, mcuX, "TX0/RX0", 0, true);

// Buttons BOOT / RESET (Sheet 5)
await drawBlock(lx, 286, lw, 60, [
  { text: "USER BUTTONS", bold: true },
  "BOOT (IO0) / EN",
  { text: "(Sheet 5)", color: MUTED, size: 7.5 }
]);
await drawHArrow(lx + lw, 316, mcuX, "DI", 0, false);

// ============================================================================
// RIGHT SIDE OF MCU: 3x RELAYS + I2C 4-PIN + GPIO 3-ROW EXPANSION
// ============================================================================
const rx = 890;
const rw = 216;

// Group 1: 3-Channel Relay Output (Sheet 4)
await drawBlock(rx, 506, rw, 190, [
  { text: "RELAY OUTPUT - 3 CHANNELS", bold: true, color: HV_RED },
  "K1 (CH1): G5LE-1A4 10A/250VAC",
  "K2 (CH2): G5LE-1A4 10A/250VAC",
  "K3 (CH3): G5LE-1A4 10A/250VAC",
  "PC817 Opto + Driver + Flyback",
  "LED Status CH1 / CH2 / CH3",
  "Creepage >= 6mm (AC/SELV)",
  { text: "(Sheet 4)", color: MUTED, size: 7.5 }
], HV_RED, FILL_CREAM);
await drawHArrow(mcuX + mcuW, 652, rx, "DO (CH1)", 0, false);
await drawHArrow(mcuX + mcuW, 600, rx, "DO (CH2)", 0, false);
await drawHArrow(mcuX + mcuW, 548, rx, "DO (CH3)", 0, false);

// Group 2: Dedicated I2C Expansion 4-Pin (Sheet 3)
await drawBlock(rx, 396, rw, 82, [
  { text: "I2C EXPANSION (1x4)", bold: true },
  "2.54mm: 3V3 / GND / SDA / SCL",
  "Pull-up 4.7k (1206 SMD)",
  { text: "(Sheet 3)", color: MUTED, size: 7.5 }
]);
await drawHArrow(mcuX + mcuW, 437, rx, "I2C", 0, true);

// Group 3: 3-Row GPIO Expansion Header (Sheet 5)
await drawBlock(rx, 246, rw, 122, [
  { text: "GPIO EXPANSION (3xN)", bold: true },
  "2.54mm 3-Row Pin Header:",
  "Row 1: Unused GPIOs (Signal)",
  "Row 2: GND",
  "Row 3: VCC (3.3V)",
  { text: "(Sheet 5)", color: MUTED, size: 7.5 }
]);
await drawHArrow(mcuX + mcuW, 307, rx, "GPIO", 0, true);

// ============================================================================
// BOTTOM NOTE (Left of Title Block keepout X < 468)
// ============================================================================
await drawText(48, 212, "DESIGN RULES: SMD 1206 primary (0603 lab backup)  |  Rich PCB Silkscreen  |  AC 220V excludeNets (manual route)", MUTED, 7.8, false);
await drawText(48, 198, "SHEET MAP: Sheet1 OVERVIEW | Sheet2 POWER | Sheet3 COMM & I2C | Sheet4 RELAY 3CH | Sheet5 MCU & GPIO EXP", MUTED, 7.5, false);

try {
  await eda.sch_Document.autoZoom();
} catch (_) {}

return { ok: true, page: "OVERVIEW", style: "reference_pdf_altium", relays: 3 };
