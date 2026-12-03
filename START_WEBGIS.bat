@echo off
echo Menjalankan WebGIS Kelompok IK-09 (Server Python + Database SQLite)...
start "" http://localhost:8090
python "%~dp0server.py" 8090
pause
