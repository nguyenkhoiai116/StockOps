@echo off
rem Mô phỏng nhiệt độ kho chỉ với 1 cú bấm đúp. Có 3 cách chạy, tự chọn theo thư mục và .env:
rem   1. Thư mục dev, STOCKOPS_URL trống hoặc trỏ localhost/127.0.0.1:<PORT>: mở StockOps bản dev (nếu chưa chạy) và temp_sim.
rem   2. Thư mục dev, STOCKOPS_URL trỏ ra StockOps bên ngoài (vd tên miền bản thật): chỉ mở temp_sim gửi tới đó.
rem      INGEST_KEY trong .env phải giống khóa của StockOps đó.
rem   3. Thư mục bản chạy thật (E:\StockOps-live, có file .live): StockOps đã tự chạy bằng Task Scheduler (ADR-019),
rem      chỉ mở temp_sim gửi vào chính bản thật.
rem Cách 2 và 3 đổ số mô phỏng vào hệ thống khác nên phải bấm xác nhận trước.
rem Tắt: đóng cửa sổ temp_sim (cách 1: đóng cả cửa sổ StockOps). temp_sim tắt quá 10 giây thì StockOps
rem đưa các khu về nhiệt độ ổn định giữa ngưỡng và báo "Mất tín hiệu cảm biến" (ADR-024).
chcp 65001 >nul
cd /d "%~dp0"
setlocal

if not exist .venv (
  echo Chua co .venv: bam dup chay.bat truoc de cai dat.
  pause & exit /b 1
)
if not exist .env (
  echo Chua co .env: bam dup chay.bat truoc de cai dat.
  pause & exit /b 1
)

rem Đọc cổng StockOps, địa chỉ gửi tới và khóa từ .env
set PORT=5000
set URL=
set KEY=
for /f "tokens=1,* delims==" %%a in ('findstr /b /c:"PORT=" .env') do set PORT=%%b
for /f "tokens=1,* delims==" %%a in ('findstr /b /c:"STOCKOPS_URL=" .env') do set URL=%%b
for /f "tokens=1,* delims==" %%a in ('findstr /b /c:"INGEST_KEY=" .env') do set KEY=%%b
if "%KEY%"=="" (
  echo Thieu INGEST_KEY trong .env: StockOps se tu choi du lieu cua temp_sim.
  echo Them dong INGEST_KEY=chuoi-ngau-nhien-dai vao .env, roi khoi dong lai StockOps.
  pause & exit /b 1
)

rem temp_sim đọc .env, nhưng biến đặt ở đây được ưu tiên: tự bật gửi ngay khi mở
set TEMP_SIM_PUSH=1
if exist .live goto live

rem ----- Thư mục dev: STOCKOPS_URL trỏ vào máy này thì là cách 1, khác thì là cách 2 -----
set LOCAL_TARGET=0
if "%URL%"=="" set LOCAL_TARGET=1
if /i "%URL%"=="http://localhost:%PORT%" set LOCAL_TARGET=1
if /i "%URL%"=="http://127.0.0.1:%PORT%" set LOCAL_TARGET=1
if "%LOCAL_TARGET%"=="0" goto external

set STOCKOPS_URL=http://127.0.0.1:%PORT%
set OPEN=http://localhost:%PORT%
netstat -ano | findstr /r /c:":%PORT% .*LISTENING" >nul && (
  echo StockOps da chay san o cong %PORT%.
) || (
  start "StockOps dev - cong %PORT%" .venv\Scripts\python.exe app.py
)
goto sim

:external
set STOCKOPS_URL=%URL%
set OPEN=%URL%
echo.
echo CANH BAO: temp_sim se gui nhiet do MO PHONG toi StockOps ben ngoai: %URL%
echo Khong mo StockOps dev. INGEST_KEY trong .env phai giong khoa cua StockOps do.
echo Neu day la ban chay that, moi nguoi dung that se thay so nay.
echo.
echo Nhan phim bat ky de bat dau, hoac dong cua so nay de huy.
pause >nul
goto sim

:live
rem ----- Bản chạy thật: server do Task Scheduler chạy, ở đây chỉ kiểm nó đang chạy rồi hỏi xác nhận -----
set STOCKOPS_URL=http://127.0.0.1:%PORT%
set OPEN=http://localhost:%PORT%
netstat -ano | findstr /r /c:":%PORT% .*LISTENING" >nul || (
  echo Ban chay that chua chay o cong %PORT%. Chay capnhat.bat -Restart truoc.
  pause & exit /b 1
)
echo.
echo CANH BAO: temp_sim se gui nhiet do MO PHONG vao BAN CHAY THAT, cong %PORT%.
echo Moi nguoi dung that se thay so nay; admin va luu kho se nhan canh bao noi.
echo Muon dung: dong cua so temp_sim, khoang 10 giay sau cac khu ve nhiet do on dinh.
echo.
echo Nhan phim bat ky de bat dau, hoac dong cua so nay de huy.
pause >nul

:sim
rem Cổng 5101 đang có temp_sim (có thể của thư mục kia, gửi nhầm chỗ) thì dừng, không mở thêm
netstat -ano | findstr /r /c:":5101 .*LISTENING" >nul && (
  echo Cong 5101 dang co mot temp_sim khac chay, co the cua thu muc kia.
  echo Dong cua so temp_sim do roi chay lai file nay.
  pause & exit /b 1
)
start "temp_sim - cong 5101 - gui toi %STOCKOPS_URL%" .venv\Scripts\python.exe -m sims.temp_sim.app

echo Doi server khoi dong, khoang 8 giay ...
ping -n 9 127.0.0.1 >nul
start "" http://localhost:5101
start "" "%OPEN%"
echo Xong. temp_sim: http://localhost:5101   gui toi: %STOCKOPS_URL%
