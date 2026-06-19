@echo off
title Library Management System - Setup & Run
color 0A

echo ============================================
echo   Library Management System - Setup Script
echo ============================================
echo.

:: Check if dotnet is installed
dotnet --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] .NET SDK not found. Please install .NET 8 SDK from:
    echo         https://dotnet.microsoft.com/download/dotnet/8.0
    pause
    exit /b 1
)

echo [1/4] Restoring NuGet packages...
dotnet restore LibraryManagementSystem.sln
if %errorlevel% neq 0 (
    echo [ERROR] Package restore failed. Check your internet connection.
    pause
    exit /b 1
)
echo     Done!
echo.

echo [2/4] Building the solution...
dotnet build LibraryManagementSystem.sln --configuration Debug
if %errorlevel% neq 0 (
    echo [ERROR] Build failed. See errors above.
    pause
    exit /b 1
)
echo     Done!
echo.

echo [3/4] Applying database migrations (creating LibraryDB)...
dotnet ef database update --project Library.Repositories --startup-project LibraryManagementSystem
if %errorlevel% neq 0 (
    echo [WARNING] Migration via CLI failed. Trying alternate approach...
    echo           The app may auto-migrate on first launch. Continuing...
)
echo     Done!
echo.

echo [4/4] Starting the application (accessible on hotspot)...
echo.

:: Get the local IP address (hotspot IP)
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /i "IPv4" ^| findstr /v "127.0.0.1"') do (
    set "LOCAL_IP=%%a"
    goto :found_ip
)
:found_ip
:: Trim leading space from IP
set "LOCAL_IP=%LOCAL_IP: =%"

echo ============================================
echo   On THIS computer:
echo     http://localhost:5270
echo.
echo   On OTHER devices (via hotspot):
echo     http://%LOCAL_IP%:5270
echo.
echo   Share that URL with anyone on your hotspot!
echo   Press Ctrl+C in this window to stop.
echo ============================================
echo.

:: Allow port 5270 through Windows Firewall (run as admin recommended)
netsh advfirewall firewall add rule name="LibraryMgmtSystem HTTP" dir=in action=allow protocol=TCP localport=5270 >nul 2>&1

cd LibraryManagementSystem
dotnet run --configuration Debug --urls "http://0.0.0.0:5270"

pause
