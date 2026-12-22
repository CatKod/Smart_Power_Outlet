<#
.SYNOPSIS
    Cài PC Agent thành Windows Service (chạy 24/7, không cần đăng nhập).

.DESCRIPTION
    Script này dùng `pywin32` (pure Python) làm cơ chế chính, vì:
      - không cần tải binary ngoài (WinSW/NSSM);
      - không bị EDR/Defender gắn cờ (NSSM bị coi là HackTool);
      - chạy được với `venv\Scripts\python.exe` (xem giải thích bên dưới).

    **Vì sao không dùng `pythonservice.exe` (wrapper mặc định của pywin32)?**
    `pythonservice.exe` được link cứng với `pythonXY.dll` của bản Python gốc và
    KHÔNG đọc `pyvenv.cfg` → nó sẽ chạy service bằng Python gốc (mất `pyserial`
    đã cài trong venv) và không nạp được DLL → service không chạy.
    Pywin32 hỗ trợ cách khác: **để `python.exe` của venv làm host trực tiếp**
    (chính source pywin32 ghi: *"it is now possible for python.exe to directly
    host services"*). Script này làm đúng vậy — ImagePath trỏ thẳng vào
    `venv\Scripts\python.exe` + file `windows_service.py`.

    Service được đăng ký với:
      - Startup: DELAYED (khởi động trễ sau khi hệ thống ổn định, tránh tranh
        chấp I/O với các service khác lúc boot);
      - Recovery: tự khởi động lại 5s / 10s / 30s nếu tiến trình chết;
      - Account: LocalSystem (mặc định) — có quyền truy cập cổng COM.

.PARAMETER Port
    Cổng HTTP của API/dashboard (mặc định 8000).

.PARAMETER ApiHost
    Địa chỉ lắng nghe API (mặc định 127.0.0.1 — chỉ trong máy).

.PARAMETER InstallDir
    Thư mục cài đặt (mặc định C:\SmartPowerOutlet).

.EXAMPLE
    .\install_service.ps1
    .\install_service.ps1 -ApiHost 0.0.0.0 -Port 8000
#>
[CmdletBinding()]
param(
    [string]$InstallDir = "C:\SmartPowerOutlet",
    [string]$ApiHost    = "127.0.0.1",
    [int]$ApiPort       = 8000,
    [string]$AllowedSubnet = "LocalSubnet",
    [switch]$SkipRecovery
)

$ErrorActionPreference = "Stop"

# Vung tin cay: API chi nghe tren loopback -> khong can token.
# Dung chung bien nay cho config, firewall va thong bao cuoi script.
$isLoopBack = ($ApiHost -in @("127.0.0.1", "localhost", "::1", "")) -or ($ApiHost -like "127.*")

$ServiceName = "SmartPowerOutletAgent"
$RepoRoot    = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)   # ...\Smart_Power_Outlet
$PkgDir      = Join-Path $RepoRoot "pc_agent"

Write-Host "==============================================" -ForegroundColor Cyan
Write-Host " Cài PC Agent thành Windows Service" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "  Thư mục cài đặt : $InstallDir"
Write-Host "  API             : http://${ApiHost}:${ApiPort}/"
Write-Host ""

# --- 0. Kiểm tra quyền admin -------------------------------------------------
$isAdmin = ([Security.Principal.WindowsPrincipal] `
    [Security.Principal.WindowsIdentity]::GetCurrent()
    ).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    throw "Cần chạy PowerShell với quyền Administrator (Run as Administrator) để đăng ký service."
}

if (-not (Test-Path $PkgDir)) {
    throw "Không tìm thấy package tại $PkgDir. Chạy script từ trong repo."
}

# --- 1. Sao chép mã nguồn ----------------------------------------------------
Write-Host "[1/6] Sao chép mã nguồn vào $InstallDir ..." -ForegroundColor Yellow
$DestPkg = Join-Path $InstallDir "pc_agent"
if (Test-Path $DestPkg) { Remove-Item $DestPkg -Recurse -Force }
Copy-Item $PkgDir $DestPkg -Recurse -Force
New-Item -ItemType Directory -Path "$InstallDir\logs" -Force | Out-Null

# --- 2. Tạo virtualenv ------------------------------------------------------
Write-Host "[2/6] Tạo virtualenv + cài phụ thuộc..." -ForegroundColor Yellow
$VenvDir = Join-Path $InstallDir "venv"
if (-not (Test-Path "$VenvDir\Scripts\python.exe")) {
    python -m venv $VenvDir
}
$PyExe = Join-Path $VenvDir "Scripts\python.exe"

# --- Helper: chạy lệnh native, KHÔNG để stderr của pip làm fail script -----
# PowerShell 5.1 coi output trên stderr của một native command là lỗi
# (NativeCommandError). `pip` in cảnh báo "project.license ... is deprecated"
# ra stderr dù cài đặt thành công → với $ErrorActionPreference="Stop" sẽ throw.
# Ta kiểm tra exit code thật của lệnh thay vì dựa vào stderr.
function Invoke-Native {
    param(
        [Parameter(Mandatory = $true)][string]$FilePath,
        [string[]]$Arguments = @(),
        [string]$What = "lệnh"
    )
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        & $FilePath @Arguments
        $code = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $prev
    }
    if ($code -ne 0) {
        throw "$What thất bại (exit code $code): $FilePath $($Arguments -join ' ')"
    }
}

Invoke-Native -FilePath $PyExe -Arguments @("-m", "pip", "install", "--upgrade", "pip", "--quiet") -What "Cập nhật pip"
Invoke-Native -FilePath $PyExe -Arguments @("-m", "pip", "install", "pyserial>=3.5", "pywin32>=306", "--quiet") -What "Cài pyserial/pywin32"
Invoke-Native -FilePath $PyExe -Arguments @("-m", "pip", "install", "-e", $DestPkg, "--quiet") -What "Cài package pc_agent"
Write-Host "      Python: $PyExe"

# Đường dẫn script sẽ là ImagePath của service
$SvcScript = Join-Path $DestPkg "src\pc_agent\deploy\windows_service.py"

# --- 3. Ghi cấu hình ban đầu ------------------------------------------------
Write-Host "[3/6] Ghi cấu hình..." -ForegroundColor Yellow
$ConfigDir = Join-Path $env:ProgramData "SmartPowerOutlet"
New-Item -ItemType Directory -Path $ConfigDir -Force | Out-Null

$ConfigPath = Join-Path $ConfigDir "config.json"

# Service đang chạy có thể ghi đè config.json ngược lại (poller lưu cấu hình
# sau mỗi lần dò thiết bị) -> phải DỪNG service trước khi sửa file.
$svcRunning = Get-Service -Name $ServiceName -ErrorAction SilentlyContinue
if ($svcRunning -and $svcRunning.Status -ne "Stopped") {
    Write-Host "      Dừng service để cập nhật cấu hình an toàn..." -ForegroundColor Yellow
    Stop-Service -Name $ServiceName -Force
    Start-Sleep -Seconds 2
}

if (-not (Test-Path $ConfigPath)) {
    $initial = @{
        schema_version         = 1
        site_id                = "site-01"
        rack_id                = "rack-01"
        meter_id               = "pdu-01"
        port                   = $null
        usb_location           = $null
        slave_address          = 1
        baudrate               = 9600
        poll_interval_s        = 1.0
        power_threshold_w      = 25000
        current_threshold_a    = 10.0
        voltage_min_v          = 198.0
        voltage_max_v          = 242.0
        offline_after_s        = 30.0
        api_host               = $ApiHost
        api_port               = $ApiPort
        api_token              = $null
        mqtt_host              = $null
        mqtt_port              = 1883
        mqtt_username          = $null
        mqtt_password          = $null
        raw_retention_days     = 14
        hourly_retention_days  = 365
        last_verified_utc      = $null
        extra                  = @{}
    }
    # Ghi UTF-8 KHÔNG BOM: Python đọc bằng encoding="utf-8" nên BOM sẽ làm
    # json.load() thất bại (PowerShell 5.1 mặc định ghi BOM).
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($ConfigPath, ($initial | ConvertTo-Json -Depth 10), $utf8NoBom)
    Write-Host "      Đã tạo $ConfigPath"
} else {
    # Cấu hình đã tồn tại -> HỢP NHẤT api_host / api_port theo tham số dòng lệnh
    # (trước đây tham số bị bỏ qua hoàn toàn -> cài lại vẫn giữ cổng cũ).
    # Mọi khóa khác (port COM đã dò được, slave_address, usb_location,
    # api_token, ngưỡng cảnh báo, extra, và mọi khóa lạ) được GIỮ NGUYÊN.
    Write-Host "      Cấu hình đã tồn tại — cập nhật api_host/api_port, giữ nguyên phần còn lại."
    $raw = Get-Content -Path $ConfigPath -Raw -Encoding UTF8
    $cfg = $raw | ConvertFrom-Json

    # Gán giá trị mới (hỗ trợ cả trường hợp thuộc tính chưa từng tồn tại).
    # Dùng `Add-Member -Force` chỉ khi khóa chưa có; nếu đã có thì gán trực tiếp
    # để giữ nguyên thứ tự khóa trong file.
    if ($cfg.PSObject.Properties.Name -contains "api_host") {
        $cfg.api_host = $ApiHost
    } else {
        $cfg | Add-Member -NotePropertyName "api_host" -NotePropertyValue $ApiHost
    }
    if ($cfg.PSObject.Properties.Name -contains "api_port") {
        $cfg.api_port = [int]$ApiPort
    } else {
        $cfg | Add-Member -NotePropertyName "api_port" -NotePropertyValue ([int]$ApiPort)
    }

    # API chuyển về loopback -> token KHÔNG còn cần thiết. Xoá token cũ
    # (sinh ra khi từng mở ra LAN) để không khoá nhầm API local, và xoá luôn
    # file token để không lọt bí mật cũ. Khi mở ra LAN thì GIỮ NGUYÊN token.
    $TokenPath = Join-Path $ConfigDir "api_token.txt"
    if ($isLoopBack) {
        if ($cfg.PSObject.Properties.Name -contains "api_token") {
            $cfg.api_token = $null
        } else {
            $cfg | Add-Member -NotePropertyName "api_token" -NotePropertyValue $null
        }
        if (Test-Path $TokenPath) {
            Remove-Item -Path $TokenPath -Force -ErrorAction SilentlyContinue
            Write-Host "      Đã xoá token cũ (API chuyển về loopback — không cần xác thực)."
        }
    }

    # Ghi atomically (file tạm + Move) để không để lại config hỏng khi mất điện.
    # Ghi UTF-8 KHÔNG BOM: Python đọc bằng encoding="utf-8" (không
    # utf-8-sig) nên BOM sẽ làm json.load() thất bại.
    $tmpPath = "$ConfigPath.tmp"
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($tmpPath, ($cfg | ConvertTo-Json -Depth 10), $utf8NoBom)
    Move-Item -Path $tmpPath -Destination $ConfigPath -Force
    Write-Host "      api_host=$ApiHost  api_port=$ApiPort"
}

# --- 4. Đăng ký service -----------------------------------------------------
Write-Host "[4/6] Đăng ký service '$ServiceName'..." -ForegroundColor Yellow

# Dừng & gỡ bản cũ nếu có (để script chạy lại được)
$existing = Get-Service -Name $ServiceName -ErrorAction SilentlyContinue
if ($existing) {
    Write-Host "      Service đã tồn tại — dừng và gỡ bản cũ."
    if ($existing.Status -ne "Stopped") {
        Stop-Service -Name $ServiceName -Force -ErrorAction SilentlyContinue
    }
    & $PyExe $SvcScript remove 2>$null
    Start-Sleep -Seconds 2
}

# --startup=delayed : SERVICE_DELAYED_AUTO_START_INFO
Invoke-Native -FilePath $PyExe -Arguments @($SvcScript, "--startup=delayed", "install") -What "Đăng ký service"

# --- 5. Cấu hình recovery ----------------------------------------------------
if (-not $SkipRecovery) {
    Write-Host "[5/6] Cấu hình tự khởi động lại khi lỗi..." -ForegroundColor Yellow
    & sc.exe failure $ServiceName reset= 86400 actions= restart/5000/restart/10000/restart/30000 | Out-Null
    & sc.exe failureflag $ServiceName 1 | Out-Null
}

# --- 6. Firewall (chỉ khi bind ngoài localhost) -----------------------------
# Rule được giới hạn:
#   - Profile  : Domain, Private (KHÔNG mở trên mạng công cộng / Public).
#   - Remote   : chỉ LocalSubnet — không phơi nhiễm ra Internet qua NAT.
#   - Program  : khoá theo python.exe của venv. KHÔNG dùng tham số -Service:
#     pywin32 đăng ký service với SERVICE_SID_TYPE=NONE nên WFP sẽ DROP gói
#     tin (âm thầm chặn) nếu rule gắn theo Service SID.
# Tên rule cố định + dọn rule cũ để không để lại cổng rác mở khi đổi port.
$FirewallRuleName = "SmartPowerOutletAgent-API-Inbound"

Get-NetFirewallRule -DisplayName "Smart Power Outlet Agent API*" -ErrorAction SilentlyContinue |
    Remove-NetFirewallRule -ErrorAction SilentlyContinue
Get-NetFirewallRule -Name $FirewallRuleName -ErrorAction SilentlyContinue |
    Remove-NetFirewallRule -ErrorAction SilentlyContinue

if (-not $isLoopBack) {
    Write-Host "[6/6] Mở firewall cho cổng $ApiPort (LAN)..." -ForegroundColor Yellow
    New-NetFirewallRule -Name $FirewallRuleName `
        -DisplayName "Smart Power Outlet Agent API (TCP-In $ApiPort)" `
        -Description "Cho phep truy cap giam sat Smart Power Outlet Agent qua REST API tu mang LAN." `
        -Direction Inbound `
        -Action Allow `
        -Protocol TCP `
        -LocalPort $ApiPort `
        -Profile Domain, Private `
        -RemoteAddress $AllowedSubnet `
        -Program $PyExe `
        -Enabled True | Out-Null
    Write-Host "      Rule: $FirewallRuleName | Profile=Domain,Private | Remote=$AllowedSubnet"
} else {
    Write-Host "[6/6] API chỉ bind localhost — không cần rule firewall (đã gỡ rule cũ)." -ForegroundColor Yellow
}
# --- Khởi động ---------------------------------------------------------------
Write-Host ""
Write-Host "Đang khởi động service..." -ForegroundColor Yellow
Start-Service -Name $ServiceName
Start-Sleep -Seconds 3

$svc = Get-Service -Name $ServiceName
Write-Host ""
Write-Host "==============================================" -ForegroundColor Green
Write-Host " Cài đặt thành công" -ForegroundColor Green
Write-Host "==============================================" -ForegroundColor Green
Write-Host "  Trạng thái  : $($svc.Status)"
Write-Host "  API        : http://${ApiHost}:${ApiPort}/"
Write-Host "  Log        : $ConfigDir\logs\agent.log"
Write-Host "  Cấu hình   : $ConfigPath"
Write-Host ""

# API bind ngoài localhost -> token BẮT BUỘC. Service tự sinh token ở lần
# chạy đầu tiên (pc_agent.auth.ensure_token) và ghi ra api_token.txt.
if (-not $isLoopBack) {
    $TokenPath = Join-Path $ConfigDir "api_token.txt"
    $token = $null
    for ($i = 0; $i -lt 10; $i++) {
        if (Test-Path $TokenPath) {
            $token = (Get-Content -Path $TokenPath -Raw -Encoding UTF8).Trim()
            if ($token) { break }
        }
        Start-Sleep -Milliseconds 500
    }
    Write-Host "  Xác thực   : BẮT BUỘC (API mở ra ngoài localhost)" -ForegroundColor Yellow
    if ($token) {
        Write-Host "  Token file : $TokenPath" -ForegroundColor Gray
        Write-Host "  Test       : curl -H `"Authorization: Bearer <token>`" http://${ApiHost}:${ApiPort}/api/status" -ForegroundColor Gray
        Write-Host "  Web UI     : http://${ApiHost}:${ApiPort}/?token=<token>" -ForegroundColor Gray
    } else {
        Write-Host "  [CẢNH BÁO] Chưa thấy $TokenPath — kiểm tra $ConfigDir\logs\agent.log" -ForegroundColor Red
    }
} else {
    Write-Host "  Xác thực   : TẮT (chỉ truy cập từ loopback)" -ForegroundColor Gray
}

Write-Host ""
Write-Host "  Kiểm tra   : sc.exe query $ServiceName"
Write-Host "  Gỡ bỏ      : .\uninstall_service.ps1"
