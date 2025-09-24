@echo off
echo.
echo  ██████╗ ██████╗ ██████╗ ███████╗███╗   ███╗███████╗███╗   ██╗████████╗ ██████╗ ██████╗ 
echo ██╔════╝██╔═══██╗██╔══██╗██╔════╝████╗ ████║██╔════╝████╗  ██║╚══██╔══╝██╔═══██╗██╔══██╗
echo ██║     ██║   ██║██║  ██║█████╗  ██╔████╔██║█████╗  ██╔██╗ ██║   ██║   ██║   ██║██████╔╝
echo ██║     ██║   ██║██║  ██║██╔══╝  ██║╚██╔╝██║██╔══╝  ██║╚██╗██║   ██║   ██║   ██║██╔══██╗
echo ╚██████╗╚██████╔╝██████╔╝███████╗██║ ╚═╝ ██║███████╗██║ ╚████║   ██║   ╚██████╔╝██║  ██║
echo  ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝     ╚═╝╚══════╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝
echo.
echo                            AI-Powered Programming Tutor
echo                              VirtuHack 2024 Submission
echo.
echo ================================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python not found! Please install Python 3.7+ from https://python.org/
    echo.
    echo Opening Python download page...
    start https://python.org/downloads/
    pause
    exit
)

echo ✅ Python found!
echo.

REM Create venv if missing and install dependencies
echo 📦 Checking environment...
if not exist .venv (
  echo 🔧 Creating virtual environment...
  python -m venv .venv
)
call .venv\Scripts\activate
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet

echo.
echo 🚀 Starting CodeMentor AI...
echo.
echo 📝 Demo Accounts:
echo    Student: student@demo.com / demo123
echo    Teacher: teacher@demo.com / demo123
echo.
echo 🌐 The app will open at: http://localhost:5000
echo.
echo ⚠️  AI hints use Hugging Face Inference API.
if not exist .env (
  echo.
  echo First-time setup: create .env with your Hugging Face key.
  set /p HFKEY=Enter your Hugging Face API key (starts with hf_): 
  > .env echo HUGGINGFACE_API_KEY=%HFKEY%
  >> .env echo HUGGINGFACE_MODEL=mistralai/Mistral-7B-Instruct-v0.3
  >> .env echo SECRET_KEY=codementor-ai-secret-key-2024
  >> .env echo DATABASE_URL=sqlite:///codementor.db
  echo ✅ Saved .env. You can edit this file later to change settings.
)
echo.
echo ================================================================================
echo.

REM Start the application
REM Export runtime environment safely (do not hardcode secrets in code)
python run.py
start http://localhost:5000

echo.
echo 👋 Thanks for trying CodeMentor AI!
pause