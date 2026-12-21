"""Create a deployment folder containing source, not local data or model files."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / ".deploy" / "vercel"

files = [ROOT / "pyproject.toml", ROOT / ".python-version", ROOT / ".vercelignore"]
files += list((ROOT / "backend").glob("*.py"))
files += list((ROOT / "backend" / "data").glob("*.json"))
files += list((ROOT / "backend" / "web").glob("*.html"))
files += [ROOT / "frontend" / name for name in
          ("index.html", "package.json", "package-lock.json", "vite.config.js")]
files += list((ROOT / "frontend" / "src").glob("*"))

for source in files:
    if not source.is_file():
        raise FileNotFoundError(source)
    destination = TARGET / source.relative_to(ROOT)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)

print(f"Staged {len(files)} files in {TARGET}")
