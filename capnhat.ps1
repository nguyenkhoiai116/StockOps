# Cập nhật bản chạy thật (E:\StockOps-live) lên code mới nhất của nhánh main trong thư mục dev.
# Chạy: bấm đúp capnhat.bat trong E:\StockOps-live (không cần quyền Admin).
# Các bước: lấy code -> cài thư viện -> chạy test -> sao lưu database -> khởi động lại -> kiểm tra.
# Cập nhật nhanh (capnhatnhanh.bat = -Quick): lấy code -> kiểm nhanh -> khởi động lại; chỉ đổi static/ thì khỏi khởi động lại.
# Server không lên được thì tự lùi về code cũ và khởi động lại.
param(
    [string]$Branch = "main",   # nhánh lấy code
    [switch]$NoTest,            # bỏ bước chạy test (nhanh hơn, kém an toàn hơn)
    [switch]$Restart,           # chỉ khởi động lại server, không lấy code mới (vd sau khi sửa .env)
    [switch]$Quick              # cập nhật nhanh (capnhatnhanh.bat): chỉ cho sửa giao diện / chức năng, không đụng database, thư viện
)
$ErrorActionPreference = "Continue"   # lỗi của git/python xét bằng $LASTEXITCODE; "Stop" làm PowerShell 5.1 dừng khi chương trình chỉ in cảnh báo ra stderr
Set-Location $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$task = "StockOps server"
$env:PYTHONIOENCODING = "utf-8"

function Say($m, $c = "Gray") { Write-Host $m -ForegroundColor $c }
function Stop-Here($m) { Say $m Red; exit 1 }

# Chỉ chạy ở bản chạy thật: file .live do bước cài đặt tạo ra, không có trong git
if (-not (Test-Path ".live")) { Stop-Here "Đây không phải thư mục chạy thật (thiếu file .live). Hãy chạy capnhat.bat trong E:\StockOps-live." }

$port = 5000   # cổng lấy từ .env, giống server.py
$m = Select-String -Path ".env" -Pattern '^\s*PORT\s*=\s*(\d+)' -ErrorAction SilentlyContinue | Select-Object -First 1
if ($m) { $port = [int]$m.Matches[0].Groups[1].Value }

function Test-Up {
    # Đợi tối đa 40 giây cho server trả lời
    for ($i = 0; $i -lt 40; $i++) {
        try {
            $r = Invoke-WebRequest "http://localhost:$port/api/me" -UseBasicParsing -TimeoutSec 3
            if ($r.StatusCode -eq 200) { return $true }
        } catch {}
        Start-Sleep 1
    }
    return $false
}

function Restart-Server {
    # /End dừng đúng tiến trình python do task chạy; dừng bằng tay nên task không tự chạy lại
    schtasks /End /TN $task 2>&1 | Out-Null
    if ($LASTEXITCODE) { Say "Không dừng được task '$task' (thiếu quyền?)." Red; return $false }
    for ($i = 0; $i -lt 20; $i++) {
        if (-not (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)) { break }
        Start-Sleep 1
    }
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
        Say "Đã dừng task nhưng cổng $port vẫn bị chiếm (có server khác đang chạy?)." Red; return $false
    }
    schtasks /Run /TN $task 2>&1 | Out-Null
    if ($LASTEXITCODE) { Say "Không chạy được task '$task'." Red; return $false }
    return (Test-Up)
}

if ($Restart) {
    Say "Khởi động lại server ..."
    if (Restart-Server) { Say "Xong: server đang chạy ở cổng $port." Green; exit 0 }
    Stop-Here "Server không lên. Xem logs\server.log"
}

if (git status --porcelain --untracked-files=no) { Stop-Here "Có file code bị sửa trực tiếp trong thư mục chạy thật. Hãy sửa ở thư mục dev rồi commit." }

Say "[1/$(if ($Quick) {4} else {6})] Lấy code nhánh $Branch ..."
git fetch -q origin $Branch
if ($LASTEXITCODE) { Stop-Here "Không lấy được code (git fetch lỗi)." }
$old = git rev-parse HEAD
$new = git rev-parse "origin/$Branch"
if ($old -eq $new) { Say "Không có gì mới: bản chạy thật đã ở commit mới nhất của $Branch." Green; exit 0 }
Say "Các thay đổi sẽ cập nhật:"
git log --oneline "$old..$new"
git merge -q --ff-only "origin/$Branch"
if ($LASTEXITCODE) { Stop-Here "Không cập nhật được: lịch sử nhánh $Branch bị viết lại. Không tự xử lý, hãy hỏi người lập trình." }

function Undo($why) {
    Say "$why -> lùi về code cũ ($($old.Substring(0, 7)))" Yellow
    git reset -q --hard $old
    if (-not $Quick) { & $py -m pip install -q -r requirements.txt }   # chế độ nhanh không đổi thư viện nên khỏi cài lại
}

if ($Quick) {
    # Cập nhật nhanh: chỉ cho các thay đổi không đụng database, thư viện, dữ liệu mẫu, cách khởi động.
    # Gặp các file dưới đây thì lùi lại, bảo dùng Cập nhật tổng (capnhat.bat): có test đầy đủ + sao lưu.
    $files = @(git diff --name-only $old $new)
    $heavy = $files | Where-Object { $_ -match '^(requirements\.txt|wms/migrations/|wms/seed\.py|wms/csvdb\.py|data/|app\.py|server\.py|server\.bat|capnhat\.(ps1|bat)|capnhatnhanh\.bat|\.env\.example|sims/)' }
    if ($heavy) {
        git reset -q --hard $old
        Say "Bản mới có thay đổi cần Cập nhật tổng:" Yellow
        $heavy | ForEach-Object { Say "  $_" Yellow }
        Stop-Here "Đã lùi lại, server không bị đụng tới. Hãy chạy capnhat.bat (Cập nhật tổng)."
    }
    # Chỉ đổi giao diện / tài liệu: Flask đọc file trong static/ ngay từ đĩa -> không cần khởi động lại
    $code = $files | Where-Object { $_ -notmatch '^(static/|docs/|knowledge/|[^/]+\.md$)' }
    if (-not $code) {
        Say "[2/2] Chỉ đổi giao diện: không cần khởi động lại. Người dùng tải lại trang (F5) là thấy." Green
        Say "Xong: bản chạy thật ở $($new.Substring(0, 7))." Green
        exit 0
    }
    Say "[2/4] Kiểm nhanh (khoảng 10 giây): app khởi động được, mọi API có quyền, khối ghi có khóa ..."
    & $py -m unittest -q tests.test_roles tests.test_rules 2>&1 | ForEach-Object { "$_" } | Select-Object -Last 3
    if ($LASTEXITCODE) { Undo "Kiểm nhanh lỗi"; Stop-Here "Đã lùi về code cũ, server chưa bị đụng tới." }
    Say "[3/4] Khởi động lại server (người dùng bị gián đoạn vài giây) ..."
    if (Restart-Server) { Say "[4/4] Xong: server chạy bản $($new.Substring(0, 7))." Green; exit 0 }
    Undo "Server mới không lên được"
    if (Restart-Server) { Say "Server đã chạy lại bằng code cũ." Yellow } else { Say "Server cũ cũng không lên. Xem logs\server.log" Red }
    Get-Content "logs\server.log" -Tail 15 -Encoding utf8
    exit 1
}

Say "[2/6] Cài thư viện ..."
& $py -m pip install -q -r requirements.txt
if ($LASTEXITCODE) { Undo "Cài thư viện lỗi"; Stop-Here "Đã lùi về code cũ, server chưa bị đụng tới." }

if (-not $NoTest) {
    Say "[3/6] Chạy test (khoảng 1 phút, dùng database tạm) ..."
    & $py -m unittest discover -q tests 2>&1 | ForEach-Object { "$_" } | Select-Object -Last 5
    if ($LASTEXITCODE) { Undo "Test lỗi"; Stop-Here "Đã lùi về code cũ, server chưa bị đụng tới." }
} else { Say "[3/6] Bỏ qua test (-NoTest)" Yellow }

Say "[4/6] Sao lưu database ..."
$bak = & $py database.py backup
if ($LASTEXITCODE) { Undo "Sao lưu lỗi"; Stop-Here "Đã lùi về code cũ, server chưa bị đụng tới." }
Say "  $bak"

Say "[5/6] Khởi động lại server (người dùng bị gián đoạn vài giây) ..."
if (Restart-Server) {
    Say "[6/6] Xong: server chạy bản $($new.Substring(0, 7))." Green
    exit 0
}

Undo "Server mới không lên được"
if (Restart-Server) {
    Say "Server đã chạy lại bằng code cũ. Nếu bản mới có migration, database có thể đã đổi: bản sao lưu ở trên." Yellow
} else {
    Say "Server cũ cũng không lên. Xem logs\server.log; bản sao lưu ở trên." Red
}
Say "Log cuối:"
Get-Content "logs\server.log" -Tail 15 -Encoding utf8
exit 1
