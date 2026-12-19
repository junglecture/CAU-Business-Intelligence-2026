"""Quick setup check for the Review Intelligence dashboard.

Run from this folder:  python check_setup.py
Prints what is missing and how to fix it. The launchers (run_dashboard.bat / run_dashboard.sh) run it automatically.
"""
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
problems, warnings_ = [], []

print(f"Python {sys.version.split()[0]}")
if sys.version_info[:2] not in ((3, 12), (3, 13)):
    warnings_.append("Python 3.12 or 3.13 is recommended (the model was trained on 3.13.0; the tests ran on 3.12). "
                     "Other versions may not install the pinned packages.")

# Packages: compare installed versions with the pins in requirements.txt
pins = {}
for line in (ROOT / "requirements.txt").read_text().splitlines():
    line = line.split("#")[0].strip()
    if "==" in line:
        name, ver = line.split("==")
        pins[name.strip()] = ver.strip()
    elif ">=" in line:
        pins[line.split(">=")[0].strip()] = None
modules = {"scikit-learn": "sklearn", "scipy": "scipy", "pandas": "pandas", "numpy": "numpy", "joblib": "joblib",
           "streamlit": "streamlit", "matplotlib": "matplotlib", "seaborn": "seaborn"}
for pkg, ver in pins.items():
    try:
        installed = importlib.import_module(modules.get(pkg, pkg)).__version__
    except ImportError:
        problems.append(f"Package '{pkg}' is not installed. Run:  python -m pip install -r requirements.txt")
        continue
    if ver and installed != ver:
        warnings_.append(f"{pkg} {installed} is installed, requirements.txt pins {ver}. "
                         "The dashboard still starts (it trains a fallback model if the saved one cannot load), "
                         "but use the pinned version to load models/team_model.joblib.")

# Files the dashboard needs
for rel in ("app.py", "dashboard_core.py", "charts.py", "theme.py", "data/train.csv", "data/validation.csv",
            "data/test.csv", "models/team_model.joblib", "models/model_settings.json"):
    if not (ROOT / rel).exists():
        problems.append(f"Missing file: {rel}. Extract the whole ZIP (or clone the whole folder) before running.")

for w in warnings_:
    print("WARNING:", w)
for p in problems:
    print("PROBLEM:", p)
if problems:
    sys.exit(1)
print("Setup check passed." if not warnings_ else "Setup check passed with warnings.")
