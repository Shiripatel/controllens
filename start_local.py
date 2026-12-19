"""Run the prebuilt demo with isolated local data and mock AI."""
import os
from pathlib import Path
import secrets
import subprocess
import sys
import threading
import time
import urllib.request
import venv
import webbrowser

root = Path(__file__).resolve().parent
os.chdir(root)
env = root / ".demo-venv"
python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if sys.version_info < (3,11):
    sys.exit("Install Python 3.11 or 3.12 first.")
if not (root / "frontend/dist/index.html").exists():
    sys.exit("Use the prebuilt demo ZIP or build frontend/dist first.")
if not python.exists():
    venv.create(env, with_pip=True)
if not (env / ".installed").exists():
    subprocess.check_call([str(python), "-m", "pip", "install", "-r", "backend/requirements.txt"])
    (env / ".installed").touch()
if Path(sys.prefix).resolve() != env.resolve():
    sys.exit(subprocess.call([str(python), str(Path(__file__).resolve())]))

import uvicorn
sys.path.insert(0, str(root / "backend"))
data = root / "demo-data"
data.mkdir(exist_ok=True)
os.environ.update(CL_ENV="dev", CL_DATABASE_URL="sqlite:///./demo-data/controllens.db",
                  CL_STORAGE_DIR="./demo-data/storage", CL_LLM_PROVIDER="mock",
                  CL_ANTHROPIC_API_KEY="", CL_JWT_SECRET=secrets.token_urlsafe(48),
                  CL_SEED_DEMO="true", CL_SEED_DEMO_PASSWORD="Demo#12345",
                  CL_CORS_ORIGINS="http://127.0.0.1:8765")
url = "http://127.0.0.1:8765"
print("Demo evidence folder:", data / "storage", flush=True)
print("Open", url + "/login?demo=apd01", flush=True)
print("Synthetic files only. Sign in as shirish@controllens.local with Demo#12345", flush=True)


def launch():
    for _ in range(90):
        try:
            with urllib.request.urlopen(url + "/api/health", timeout=1):
                webbrowser.open(url + "/login?demo=apd01")
            return
        except OSError:
            time.sleep(0.5)


if "--no-browser" not in sys.argv:
    threading.Thread(target=launch, daemon=True).start()
uvicorn.run("app.main:app", host="127.0.0.1", port=8765)
