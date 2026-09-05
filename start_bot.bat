@echo off
chcp 65001 > nul
title NSAF Telegram AI Chatbot Runner
cd /d "%~dp0"
echo ============================================================
echo  Starting NSAF Telegram AI Chatbot (Official Assistant)
echo ============================================================
python run.py
pause
