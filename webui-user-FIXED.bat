@echo off

set PYTHON=
set GIT=
set VENV_DIR=
set COMMANDLINE_ARGS=--skip-torch-cuda-test --use-ipex --precision full --no-half --api --listen

cd /d "%~dp0"
call webui.bat

