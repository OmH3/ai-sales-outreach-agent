"""Script to run Streamlit frontend"""

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    frontend_path = Path(__file__).parent.parent / "frontend" / "app.py"
    
    subprocess.run([
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(frontend_path),
        "--server.port=8501",
        "--server.address=localhost",
    ])