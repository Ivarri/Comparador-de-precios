@echo off
echo Installing dependencies...
python -m pip install -r requirements.txt
echo.
echo -----------------------------------------------------------
echo LA APLICACION ESTA ARRANCANDO...
echo Por favor ESPERA unos segundos.
echo El navegador deberia abrirse automaticamente.
echo.
echo SI NO SE ABRE AUTOMATICAMENTE:
echo Copia y pega la URL que aparecera aqui abajo (http://localhost:8501)
echo.
echo Pulsa Ctrl+C para parar el servidor.
echo -----------------------------------------------------------
echo.
python debug_runner.py
