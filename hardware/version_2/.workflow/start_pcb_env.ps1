<#
.SYNOPSIS
    Khoi dong nhanh moi truong tu dong hoa thiet ke PCB tren Windows 11 (tat ca cong cu tren o D).
.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File D:\GitHub\.antigravity\start_pcb_env.ps1
    powershell -NoProfile -ExecutionPolicy Bypass -File D:\GitHub\.antigravity\start_pcb_env.ps1 -ProjectEpro2 D:\PCB\projects\smart-power-outlet\source\board.epro2
#>
param(
    [string]$ProjectEpro2 = "D:\PCB\projects\smart-power-outlet\source\board.epro2",
    [switch]$LaunchKipi
)

$ErrorActionPreference = "Continue"

# 1. Refresh PATH & set required env vars for Half Offline EasyEDA Pro
$env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
$env:EASYEDA_CONNECTOR_ORIGINS = "https://client,client"
$env:PIP_CACHE_DIR = "D:\PCB\tools\.pip-cache"
if ([Environment]::GetEnvironmentVariable("EASYEDA_CONNECTOR_ORIGINS", "User") -ne "https://client,client") {
    [Environment]::SetEnvironmentVariable("EASYEDA_CONNECTOR_ORIGINS", "https://client,client", "User")
    Write-Host "[ENV] Da dat EASYEDA_CONNECTOR_ORIGINS='https://client,client' (User)." -ForegroundColor Green
} else {
    Write-Host "[ENV] EASYEDA_CONNECTOR_ORIGINS='https://client,client' (OK)." -ForegroundColor Green
}

# Helper to invoke Electron CLI cleanly from PowerShell
function Invoke-EasyEdaCli {
    param([string[]]$Arguments)
    $exe = "D:\Program Files\easyeda-pro\easyeda-pro.exe"
    if (-not (Test-Path -LiteralPath $exe)) {
        Write-Host "[ERR] Khong tim thay $exe" -ForegroundColor Red
        return $null
    }
    $outFile = [System.IO.Path]::GetTempFileName()
    $errFile = [System.IO.Path]::GetTempFileName()
    try {
        $p = Start-Process -FilePath $exe -ArgumentList $Arguments -NoNewWindow -PassThru -RedirectStandardOutput $outFile -RedirectStandardError $errFile
        if (-not $p.WaitForExit(15000)) {
            Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
            Write-Host "[WARN] Timeout khi goi: easyeda-pro $($Arguments -join ' ')" -ForegroundColor Yellow
            return $null
        }
        $out = Get-Content -LiteralPath $outFile -Raw -ErrorAction SilentlyContinue
        $err = Get-Content -LiteralPath $errFile -Raw -ErrorAction SilentlyContinue
        if ($out) { return $out.Trim() }
        if ($err) { return $err.Trim() }
        return ""
    } finally {
        Remove-Item -LiteralPath $outFile, $errFile -Force -ErrorAction SilentlyContinue
    }
}

# 2. Check easyeda-pro doctor & mode
Write-Host "`n=== [1/3] Kiem tra EasyEDA Pro Built-in CLI ===" -ForegroundColor Cyan
$doctor = Invoke-EasyEdaCli -Arguments @("doctor")
if ($doctor) { Write-Host $doctor } else { Write-Host "[WARN] Khong nhan duoc phan hoi tu easyeda-pro doctor (hay mo EasyEDA Pro Desktop)." -ForegroundColor Yellow }
$mode = Invoke-EasyEdaCli -Arguments @("mode", "query")
if ($mode) { Write-Host "Run mode: $mode" }

# 3. Check & start easyeda-agent daemon (port 60832)
Write-Host "`n=== [2/3] Khoi dong easyeda-agent daemon ===" -ForegroundColor Cyan
$easyedaExe = (Get-Command easyeda -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (-not $easyedaExe) {
    $fallback = "C:\Users\kimvi\.local\bin\easyeda.exe"
    if (Test-Path -LiteralPath $fallback) { $easyedaExe = $fallback }
}
if ($easyedaExe) {
    Write-Host "easyeda: $(& $easyedaExe version)"
    $healthOut = & $easyedaExe health 2>&1 | Out-String
    if ($healthOut -match '"status":\s*"not_found"' -or $healthOut -match 'fail') {
        Write-Host "[INFO] Daemon chua chay -> dang chay 'easyeda daemon start'..." -ForegroundColor Yellow
        & $easyedaExe daemon start
        Start-Sleep -Seconds 2
        & $easyedaExe health
    } else {
        Write-Host "[OK] easyeda daemon dang hoat dong." -ForegroundColor Green
    }
} else {
    Write-Host "[WARN] Khong tim thay easyeda.exe tren PATH." -ForegroundColor Yellow
}

# 4. Print ready-to-use commands for KiPI, NGspice WASM, FreeRouting, MCP
Write-Host "`n=== [3/3] Lenh nhanh (o D:\PCB) ===" -ForegroundColor Cyan
$kipiPy = "D:\PCB\tools\.venv-kipi\Scripts\python.exe"
$kipiCmd = "& '$kipiPy' -m kipi '$ProjectEpro2'"
Write-Host "KiPI GUI:         $kipiCmd"
Write-Host "NGspice WASM:     easyeda-pro invoke --session <SESSION_ID> --code-file 'D:\PCB\scripts\send-spice.js'"
Write-Host "FreeRouting CLI:  java -jar 'D:\PCB\tools\freerouting\freerouting.jar' -de 'D:\PCB\projects\smart-power-outlet\route\board.dsn' -do 'D:\PCB\projects\smart-power-outlet\route\board.ses'"
Write-Host "MCP config:       D:\GitHub\.antigravity\mcp_easyeda.json (easyeda-pro --mcp stdio)"

if ($LaunchKipi) {
    if (Test-Path -LiteralPath $kipiPy) {
        Write-Host "`n[INFO] Dang mo KiPI..." -ForegroundColor Green
        & $kipiPy -m kipi $ProjectEpro2
    } else {
        Write-Host "[ERR] Khong tim thay $kipiPy" -ForegroundColor Red
    }
}
