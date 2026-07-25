@echo off
echo Copying seed_data.sql to Docker container...
docker cp seed_data.sql wms_mssql:/tmp/seed_data.sql
if %ERRORLEVEL% neq 0 (
    echo Failed to copy SQL file. Make sure Docker container wms_mssql is running.
    pause
    exit /b %ERRORLEVEL%
)

echo Executing seed_data.sql inside Docker...
docker exec wms_mssql /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P YourStrong@Pass123 -C -i /tmp/seed_data.sql
if %ERRORLEVEL% neq 0 (
    echo Failed to execute SQL script.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo Database seeded successfully!
pause
