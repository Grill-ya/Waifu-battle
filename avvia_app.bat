@echo off
:: Spostati nella cartella corretta (importante per i percorsi)
cd /d "%~dp0"

:: Attiva l'ambiente
call venv\Scripts\activate

:: Forza l'installazione di streamlit se manca (una tantum o per sicurezza)
echo Verifico installazione Streamlit...
python -m pip install streamlit

:: Avvia usando "python -m streamlit" invece di "streamlit run"
:: Questo è il metodo più sicuro per puntare al venv corretto
python -m streamlit run app.py

pause
