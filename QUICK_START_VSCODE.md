# Quick Start: Running in Visual Studio Code

## 🚀 Quick Setup (5 minutes)

### 1. Install Python Extension
- Press `Ctrl+Shift+X` to open Extensions
- Search for "Python" by Microsoft
- Click Install

### 2. Open Project
- `File` → `Open Folder`
- Select your project folder

### 3. Create Virtual Environment
Open terminal (`Ctrl+`` ` ``) and run:
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows PowerShell
```

### 4. Install Dependencies
```bash
cd multi_agent_support
pip install -r requirements.txt
```

### 5. Create `.env` File
Create `multi_agent_support/.env` with:
```
COHERE_API_KEY=your_cohere_api_key_here
LLM_MODEL=command-r-plus
```

### 6. Run!
Press `F5` and select "Python: Run Chatbot"

Or run in terminal:
```bash
python multi_agent_support/run_chatbot.py
```

## 📝 Test Script

Run the test script to verify everything works:
```bash
python test_chatbot.py
```

Or press `F5` and select "Python: Test Chatbot"

## 🐛 Debugging

1. Set breakpoints (click left margin)
2. Press `F5` to start debugging
3. Use Debug Console to inspect variables

## 📚 Full Guide

See `multi_agent_support/VS_CODE_SETUP.md` for detailed instructions.

