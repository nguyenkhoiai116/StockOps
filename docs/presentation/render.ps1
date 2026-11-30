# Xuất PDF + ảnh xem trước từng slide bằng PowerPoint (máy không có LibreOffice).
# Cách chạy:  powershell -ExecutionPolicy Bypass -File docs\presentation\render.ps1 [-Pdf]
param([switch]$Pdf)
$ErrorActionPreference = "Stop"
$dir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$pptx = Join-Path $dir "StockOps_Introduction.pptx"
$out  = Join-Path $dir "render"
New-Item -ItemType Directory -Force $out | Out-Null
Get-ChildItem $out -Filter *.png | Remove-Item -Force

$app = New-Object -ComObject PowerPoint.Application
try {
    # mở chỉ đọc, không hiện cửa sổ
    $deck = $app.Presentations.Open($pptx, $true, $false, $false)
    $i = 0
    foreach ($s in $deck.Slides) {
        $i++
        $s.Export((Join-Path $out ("slide-{0:D2}.png" -f $i)), "PNG", 1600, 900)
    }
    if ($Pdf) {
        # 32 = ppSaveAsPDF
        $deck.SaveAs((Join-Path $dir "StockOps_Introduction.pdf"), 32)
    }
    $deck.Close()
    Write-Output "Đã xuất $i slide vào $out"
} finally {
    $app.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) | Out-Null
}
