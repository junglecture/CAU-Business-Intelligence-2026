"""Run this file in PyCharm using the project's virtual environment."""
from pathlib import Path
import subprocess
import sys
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent
URL = 'http://127.0.0.1:8501'

if __name__ == '__main__':
    try:
        with urllib.request.urlopen(URL + '/_stcore/health', timeout=2) as response:
            running = response.status == 200
    except OSError:
        running = False
    if running:
        print(f'Local Streamlit server already running: {URL}')
        webbrowser.open(URL)
    else:
        command = [sys.executable, '-m', 'streamlit', 'run', str(ROOT / 'app.py'),
                   '--server.address', '127.0.0.1', '--server.port', '8501',
                   '--browser.gatherUsageStats', 'false']
        try:
            sys.exit(subprocess.call(command, cwd=ROOT))
        except KeyboardInterrupt:
            print('Demo stopped.')
