@echo off
rem CẬP NHẬT TỔNG bản chạy thật lên code mới nhất của nhánh main (cài thư viện, test đầy đủ, sao lưu): bấm đúp file này trong E:\StockOps-live.
rem Sửa nhỏ giao diện / thêm xóa chức năng thì dùng capnhatnhanh.bat (nhanh hơn).
rem Thêm tham số: capnhat.bat -Restart (chỉ khởi động lại), capnhat.bat -NoTest (bỏ chạy test)
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0capnhat.ps1" %*
pause
