@echo off
python -m pip install psutil qrcode pillow pystray --quiet
start "" pythonw app_pc.py
