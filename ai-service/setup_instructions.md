# Setup Instructions

## Resolving Import Warnings (Yellow Lines)

If you see yellow underlines indicating unresolved imports in your IDE:

### 1. Install Dependencies

Make sure you're in the `ai-service` directory and have activated your virtual environment:

```bash
cd ai-service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Select Correct Python Interpreter in VS Code/Cursor

1. Press `Cmd+Shift+P` (Mac) or `Ctrl+Shift+P` (Windows/Linux)
2. Type "Python: Select Interpreter"
3. Choose the interpreter from your `venv` folder: `./venv/bin/python` (or `.\venv\Scripts\python.exe` on Windows)

### 3. Verify Installation

```bash
python -c "import langchain; import langgraph; import langchain_community; print('All imports successful!')"
```

### 4. Verify Installation

Run the verification script:
```bash
python verify_imports.py
```

This will check if all required packages are installed correctly.

### 5. If Issues Persist

Try reinstalling the packages:
```bash
pip install --upgrade -r requirements.txt
```

## Understanding Yellow Lines

Yellow underlines in your IDE are **warnings**, not errors. They indicate that:
- The IDE can't find the packages in the current Python environment
- This is normal if you haven't installed the packages locally yet
- The code will still work when:
  - Running in Docker (packages are installed in the container)
  - Running locally after installing dependencies with `pip install -r requirements.txt`

To fix the yellow lines:
1. Install dependencies: `pip install -r requirements.txt`
2. Select the correct Python interpreter in your IDE
3. Restart your IDE if needed

## Docker Setup

If using Docker, the packages are installed automatically in the container. The yellow lines in your IDE are just warnings because the packages aren't installed in your local Python environment - they will work fine when running in Docker.

