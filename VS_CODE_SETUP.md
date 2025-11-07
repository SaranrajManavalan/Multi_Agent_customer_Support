# Running in Visual Studio Code

This guide will help you set up and run the multi-agent customer support chatbot in Visual Studio Code.

## Prerequisites

1. **Python Extension**: Install the Python extension for VS Code
   - Open VS Code
   - Go to Extensions (Ctrl+Shift+X)
   - Search for "Python" by Microsoft
   - Click Install

2. **Python Interpreter**: Make sure Python 3.8+ is installed on your system

## Step-by-Step Setup

### 1. Open the Project in VS Code

1. Open Visual Studio Code
2. Click `File` → `Open Folder`
3. Navigate to your project directory (e.g., `D:\G-AI Training`)
4. Select the folder and click "Select Folder"

### 2. Select Python Interpreter

1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac) to open the command palette
2. Type "Python: Select Interpreter"
3. Choose your Python interpreter (Python 3.8 or higher)
4. If you're using a virtual environment, select it here

### 3. Create a Virtual Environment (Recommended)

1. Open the integrated terminal in VS Code:
   - Press `` Ctrl+` `` (backtick) or
   - Go to `Terminal` → `New Terminal`

2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - **Windows (PowerShell)**:
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD)**:
     ```cmd
     venv\Scripts\activate.bat
     ```
   - **Mac/Linux**:
     ```bash
     source venv/bin/activate
     ```

4. Select this interpreter:
   - Press `Ctrl+Shift+P`
   - Type "Python: Select Interpreter"
   - Choose the interpreter from `./venv` folder

### 4. Install Dependencies

In the VS Code terminal (with virtual environment activated):

```bash
cd multi_agent_support
pip install -r requirements.txt
```

### 5. Set Up Environment Variables

1. Create a `.env` file in the `multi_agent_support` folder:
   - Right-click on `multi_agent_support` folder in Explorer
   - Select "New File"
   - Name it `.env`

2. Add your Cohere API key:
   ```
   COHERE_API_KEY=your_cohere_api_key_here
   LLM_MODEL=command-r-plus
   TEMPERATURE=0.7
   SUPPORT_DB_PATH=support_tickets.db
   ENABLE_TICKET_TRACKING=true
   ```

3. **Important**: Make sure `.env` is in `.gitignore` to avoid committing your API key

### 6. Running the Application

#### Option A: Run from Terminal

1. Open the integrated terminal (`Ctrl+`` ` ``)
2. Navigate to the project root:
   ```bash
   cd multi_agent_support
   ```
3. Run the chatbot:
   ```bash
   python run_chatbot.py
   ```

#### Option B: Create a Launch Configuration (Recommended)

1. Create a `.vscode` folder in your project root (if it doesn't exist)
2. Create `launch.json` file in `.vscode` folder:

**For Windows:**
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Run Chatbot",
            "type": "debugpy",
            "request": "launch",
            "program": "${workspaceFolder}/multi_agent_support/run_chatbot.py",
            "console": "integratedTerminal",
            "justMyCode": true,
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        },
        {
            "name": "Python: Example Usage",
            "type": "debugpy",
            "request": "launch",
            "program": "${workspaceFolder}/example_usage.py",
            "console": "integratedTerminal",
            "justMyCode": true,
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        }
    ]
}
```

3. Press `F5` or go to `Run` → `Start Debugging`
4. Select "Python: Run Chatbot" from the dropdown

#### Option C: Run Python File Directly

1. Open `multi_agent_support/run_chatbot.py`
2. Click the "Run Python File" button in the top-right corner
3. Or right-click in the file and select "Run Python File in Terminal"

### 7. Debugging

1. Set breakpoints by clicking in the left margin (red dot appears)
2. Press `F5` to start debugging
3. Use the Debug Console to inspect variables
4. Use the Debug toolbar:
   - Continue (`F5`)
   - Step Over (`F10`)
   - Step Into (`F11`)
   - Step Out (`Shift+F11`)
   - Restart (`Ctrl+Shift+F5`)
   - Stop (`Shift+F5`)

## Common Issues and Solutions

### Issue 1: Module Not Found Error

**Solution**: Make sure you're in the correct directory and Python path is set:
```python
# Add to the top of your script if needed
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
```

### Issue 2: API Key Not Found

**Solution**: 
1. Check that `.env` file exists in `multi_agent_support` folder
2. Verify the variable name is `COHERE_API_KEY` (not `OPENAI_API_KEY`)
3. Restart VS Code after creating `.env` file

### Issue 3: Import Errors

**Solution**: 
1. Make sure virtual environment is activated
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Check that you're using the correct Python interpreter

### Issue 4: PowerShell Execution Policy Error

**Solution**: If you get an execution policy error on Windows:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Recommended VS Code Extensions

1. **Python** - Official Python extension
2. **Python Docstring Generator** - Auto-generate docstrings
3. **Python Indent** - Better indentation handling
4. **Error Lens** - Inline error highlighting
5. **GitLens** - Enhanced Git capabilities

## Running Tests

To test the system:

1. Create `test_chatbot.py` in the project root:
```python
from multi_agent_support.supervisor import MultiAgentSupervisor

supervisor = MultiAgentSupervisor()

# Test positive feedback
result = supervisor.process_message("user_001", "Thanks for resolving my issue!", "John")
print(f"Response: {result['response']}")
print(f"Classification: {result['classification']['category']}")
```

2. Run it:
   - Right-click → "Run Python File in Terminal"
   - Or use the debugger with breakpoints

## Tips

1. **Use the integrated terminal** for running commands
2. **Use the debugger** to step through agent logic
3. **Check the Problems panel** (`Ctrl+Shift+M`) for errors
4. **Use the Output panel** to see print statements
5. **Use Jupyter notebooks** if you want to test interactively (install Jupyter extension)

## Quick Start Checklist

- [ ] Python extension installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created with `COHERE_API_KEY`
- [ ] Python interpreter selected in VS Code
- [ ] Launch configuration created (optional)
- [ ] Ready to run!

## Next Steps

Once everything is set up:
1. Run `python multi_agent_support/run_chatbot.py` in terminal
2. Or press `F5` to start debugging
3. Test with sample messages like:
   - "Thanks for resolving my issue!" (positive feedback)
   - "My card hasn't arrived" (negative feedback)
   - "What's the status of ticket 650932?" (query)

