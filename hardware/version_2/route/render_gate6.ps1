Add-Type -AssemblyName System.Drawing
$b = Get-Content -Raw 'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_gate6_final.json' | ConvertFrom-Json
$hvNets = @('$2N38','HV_L_FUSED','$4N277','$4N290','$4N303','HV_N','PE')
$M = 1.0 / 39.37007874
$S = 12.0
$PADX = 60; $PADY = 70
$W = [int](170 * $S + 2 * $PADX)
$H = [int](105 * $S + 2 * $PADY)

function TX($xmm) { return [float]($PADX + $xmm * $S) }
function TY($ymm) { return [float]($PADY + (105.0 - $ymm) * $S) }

function Render-PCB($mode, $outPath, $title) {
    $bmp = New-Object System.Drawing.Bitmap($W, $H)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.Clear([System.Drawing.Color]::FromArgb(255, 12, 16, 22))

    # Board fill & outline
    $brBoard = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 22, 36, 28))
    $penBoard = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 240, 192, 64), 3)
    $g.FillRectangle($brBoard, (TX 0), (TY 105), [float](170*$S), [float](105*$S))
    $g.DrawRectangle($penBoard, (TX 0), (TY 105), [float](170*$S), [float](105*$S))

    # Pours
    foreach ($pr in $b.copper.pours) {
        if ($mode -eq 'top' -and $pr.layer -ne 1) { continue }
        if ($mode -eq 'bot' -and $pr.layer -ne 2) { continue }
        $pts = New-Object System.Collections.Generic.List[System.Drawing.PointF]
        $src = $pr.source
        $i = 0
        while ($i -lt $src.Count) {
            if ($src[$i] -is [string]) { $i++; continue }
            $pts.Add((New-Object System.Drawing.PointF((TX ($src[$i]*$M)), (TY ($src[$i+1]*$M)))))
            $i += 2
        }
        if ($pts.Count -ge 3) {
            if ($pr.net -eq '+3V3') { $c = [System.Drawing.Color]::FromArgb(95, 255, 180, 40) }
            elseif ($pr.layer -eq 1) { $c = [System.Drawing.Color]::FromArgb(35, 220, 50, 50) }
            else { $c = [System.Drawing.Color]::FromArgb(40, 40, 120, 230) }
            $br = New-Object System.Drawing.SolidBrush($c)
            $g.FillPolygon($br, $pts.ToArray())
            $br.Dispose()
        }
    }

    # Keepouts
    foreach ($rg in $b.copper.regions) {
        $bb = $rg.bbox
        if (-not $bb) { continue }
        $x0 = $bb.minX * $M; $y0 = $bb.minY * $M; $x1 = $bb.maxX * $M; $y1 = $bb.maxY * $M
        $isAnt = ($x0 -gt 90)
        $fc = if ($isAnt) { [System.Drawing.Color]::FromArgb(55, 255, 70, 170) } else { [System.Drawing.Color]::FromArgb(32, 255, 140, 0) }
        $oc = if ($isAnt) { [System.Drawing.Color]::FromArgb(230, 255, 70, 170) } else { [System.Drawing.Color]::FromArgb(210, 255, 150, 0) }
        $br = New-Object System.Drawing.SolidBrush($fc)
        $pen = New-Object System.Drawing.Pen($oc, 2)
        $pen.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
        $g.FillRectangle($br, (TX $x0), (TY $y1), [float](($x1-$x0)*$S), [float](($y1-$y0)*$S))
        $g.DrawRectangle($pen, (TX $x0), (TY $y1), [float](($x1-$x0)*$S), [float](($y1-$y0)*$S))
        $br.Dispose(); $pen.Dispose()
    }

    # Tracks
    $layersToDraw = if ($mode -eq 'top') { @(1) } elseif ($mode -eq 'bot') { @(2) } else { @(2, 1) }
    foreach ($lay in $layersToDraw) {
        foreach ($t in $b.copper.lines) {
            if ($t.layer -ne $lay) { continue }
            $isHv = $hvNets -contains $t.net
            $wpx = [Math]::Max(2.0, $t.lineWidth * $M * $S)
            if ($lay -eq 1) {
                $col = if ($isHv) { [System.Drawing.Color]::FromArgb(255, 255, 153, 0) } else { [System.Drawing.Color]::FromArgb(235, 239, 68, 68) }
            } else {
                $col = if ($isHv) { [System.Drawing.Color]::FromArgb(255, 0, 212, 255) } else { [System.Drawing.Color]::FromArgb(230, 59, 130, 246) }
            }
            $pen = New-Object System.Drawing.Pen($col, [float]$wpx)
            $pen.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
            $pen.EndCap = [System.Drawing.Drawing2D.LineCap]::Round
            $g.DrawLine($pen, (TX ($t.startX*$M)), (TY ($t.startY*$M)), (TX ($t.endX*$M)), (TY ($t.endY*$M)))
            $pen.Dispose()
        }
    }

    # Components & Pads
    $penComp = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(145, 210, 222, 235), 1)
    $fontSm = New-Object System.Drawing.Font("Arial", 8)
    $brTxt = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(225, 245, 248, 252))
    foreach ($c in $b.components) {
        $bb = $c.bbox
        if ($bb -and $mode -ne 'bot') {
            $rx = TX ($bb.minX*$M); $ry = TY ($bb.maxY*$M)
            $rw = [float](($bb.maxX-$bb.minX)*$M*$S); $rh = [float](($bb.maxY-$bb.minY)*$M*$S)
            $g.DrawRectangle($penComp, $rx, $ry, $rw, $rh)
        }
        foreach ($p in $c.pads) {
            if ($mode -eq 'bot' -and $p.layer -eq 1) { continue }
            if ($mode -eq 'top' -and $p.layer -eq 2) { continue }
            $px = $p.x * $M; $py = $p.y * $M
            $pw = [Math]::Max(0.45, $p.width * $M); $ph = [Math]::Max(0.45, $p.height * $M)
            $rot = [Math]::Abs($p.rotation) % 180
            if ($rot -gt 45 -and $rot -lt 135) { $tmp = $pw; $pw = $ph; $ph = $tmp }
            $pc = if ($p.layer -eq 12) { [System.Drawing.Color]::FromArgb(255, 234, 179, 8) } elseif ($p.layer -eq 1) { [System.Drawing.Color]::FromArgb(255, 251, 113, 133) } else { [System.Drawing.Color]::FromArgb(255, 96, 165, 250) }
            $brP = New-Object System.Drawing.SolidBrush($pc)
            $g.FillRectangle($brP, (TX ($px-$pw/2)), (TY ($py+$ph/2)), [float]($pw*$S), [float]($ph*$S))
            $brP.Dispose()
        }
        if ($bb -and $mode -ne 'bot') {
            $cx = ($bb.minX+$bb.maxX)*0.5*$M; $cy = ($bb.minY+$bb.maxY)*0.5*$M
            $g.DrawString($c.designator, $fontSm, $brTxt, (TX $cx)-12, (TY $cy)-6)
        }
    }

    # Vias
    $brGndVia = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 34, 197, 94))
    $brSigVia = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 226, 232, 240))
    $brHole = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 12, 16, 22))
    foreach ($v in $b.copper.vias) {
        $vx = TX ($v.x*$M); $vy = TY ($v.y*$M)
        $brV = if ($v.net -eq 'GND') { $brGndVia } else { $brSigVia }
        $g.FillEllipse($brV, $vx-4, $vy-4, 8, 8)
        $g.FillEllipse($brHole, $vx-2, $vy-2, 4, 4)
    }

    # M3 Mounting Holes
    $penM3 = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(255, 250, 204, 21), 2)
    foreach ($pt in @(@(5.5,5.5),@(164.5,5.5),@(5.5,99.5),@(164.5,99.5))) {
        $mx = TX $pt[0]; $my = TY $pt[1]; $r = [float](1.6*$S)
        $g.FillEllipse($brHole, $mx-$r, $my-$r, 2*$r, 2*$r)
        $g.DrawEllipse($penM3, $mx-$r, $my-$r, 2*$r, 2*$r)
    }

    # Annotations
    $penIso = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(220, 250, 180, 40), 2)
    $penIso.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dot
    $g.DrawLine($penIso, (TX 59.44), (TY 105), (TX 59.44), (TY 0))

    $fontTitle = New-Object System.Drawing.Font("Arial", 16, [System.Drawing.FontStyle]::Bold)
    $fontLbl = New-Object System.Drawing.Font("Arial", 11, [System.Drawing.FontStyle]::Bold)
    $brAmber = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 250, 204, 21))
    $brPink = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 255, 110, 190))
    $brSub = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 180, 200, 220))

    $g.DrawString($title, $fontTitle, $brTxt, $PADX, 18)
    $g.DrawString("AC 220V HV ZONE (NO SELV POUR)", $fontLbl, $brAmber, (TX 2), (TY 104))
    $g.DrawString("SELV GND POUR EDGE (X=59.44mm | Gap 9.57mm from HV)", $fontLbl, $brAmber, (TX 60.5), (TY 104))
    $g.DrawString("ANTENNA KEEPOUT", $fontLbl, $brPink, (TX 109.5), (TY 104))
    $g.DrawString("Legend: Orange=HV Top(2oz) | Cyan=HV Bot(2oz) | Red=SELV Top | Blue=SELV Bot | Gold=TH Pad | Green=GND Via | Yellow=U3 +3V3 Thermal Pour", $fontLbl, $brSub, $PADX, $H - 38)

    $bmp.Save($outPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Output "Rendered: $outPath"
}

Render-PCB 'both' 'D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\pcb1_gate6_routed.png' 'SmartOutlet_v2 (170x105mm, 2-Layer 2oz) — Gate 6 Routed PCB (Native DRC: 0 Errors | 67/67 Nets)'
Render-PCB 'top'  'D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\pcb1_gate6_top.png'    'SmartOutlet_v2 — Top Layer (L1) + HV Top + U3 AMS1117 +3V3 Thermal Pour + Top GND Pour'
Render-PCB 'bot'  'D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\pcb1_gate6_bottom.png' 'SmartOutlet_v2 — Bottom Layer (L2) + HV Bottom Spines + Bottom SELV GND Pour'
