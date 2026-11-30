@echo off
rem Cap nhat NHANH ban chay that: chi cho sua giao dien (UI/UX), them/xoa chuc nang. Bam dup file nay trong E:\StockOps-live.
rem Co migration, thu vien moi, du lieu mau... thi file nay tu tu choi -> dung capnhat.bat (Cap nhat tong).
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0capnhat.ps1" -Quick %*
pause
