@echo off
echo ========================================================
echo       WAZUH SIEM DOCKER AUTO-SETUP SCRIPT
echo ========================================================
echo.
echo Checking for Docker...

docker --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Docker is not running or not installed!
    echo Please make sure Docker Desktop is open and fully started.
    pause
    exit /b
)

echo [OK] Docker is running.
echo.
echo Cloning Wazuh Docker Repository...
git clone https://github.com/wazuh/wazuh-docker.git -b v4.7.2

if not exist "wazuh-docker" (
    echo [ERROR] Failed to clone the repository. Do you have Git installed?
    pause
    exit /b
)

cd wazuh-docker\single-node

echo.
echo Generating Wazuh Indexer Certificates...
call docker-compose -f generate-indexer-certs.yml run --rm generator

echo.
echo Spinning up the Wazuh Server Stack (This might take 5-10 minutes)...
call docker-compose up -d

echo.
echo ========================================================
echo [SUCCESS] Wazuh SIEM is starting up in the background!
echo ========================================================
echo Wait a few minutes for the containers to initialize.
echo Then go to https://localhost in your browser.
echo Username: admin
echo Password: SecretPassword
echo.
pause
