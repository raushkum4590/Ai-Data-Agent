@echo off
echo Setting up AI Data Agent...
echo.

echo Step 1: Installing Python dependencies...
cd backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error installing Python dependencies
    pause
    exit /b 1
)

echo.
echo Step 2: Creating sample database...
python create_database.py
if %errorlevel% neq 0 (
    echo Error creating database
    pause
    exit /b 1
)

echo.
echo Step 3: Installing Node.js dependencies...
cd ..
npm install
if %errorlevel% neq 0 (
    echo Error installing Node.js dependencies
    pause
    exit /b 1
)

echo.
echo Setup complete!
echo.
echo To start the application:
echo 1. Run: cd backend && python main.py (in one terminal)
echo 2. Run: npm run dev (in another terminal)
echo 3. Open: http://localhost:3000
echo.
pause