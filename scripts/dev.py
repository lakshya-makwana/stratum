import os
import signal
import subprocess
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
children = [
    subprocess.Popen([str(root / "apps/api/.venv/bin/uvicorn"), "app.main:create_app", "--factory",
                      "--reload", "--host", "127.0.0.1", "--port", "8000"], cwd=root / "apps/api"),
    subprocess.Popen(["npm", "run", "dev"], cwd=root / "apps/web", start_new_session=True),
]


def stop(signum: int, frame: object) -> None:
    if children[0].poll() is None:
        children[0].terminate()
    if children[1].poll() is None:
        os.killpg(children[1].pid, signal.SIGTERM)


signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)
try:
    while all(child.poll() is None for child in children):
        time.sleep(0.25)
finally:
    stop(0, None)
    for child in children:
        child.wait()
