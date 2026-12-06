"""Exit 0 when exact runtime requirements are already present; avoids repeat installs."""
from pathlib import Path
from importlib.metadata import version,PackageNotFoundError
missing=[]
for line in (Path(__file__).resolve().parents[1]/'requirements.txt').read_text().splitlines():
    if not line or line.startswith('#'):continue
    name,wanted=line.split('==')
    try:
        if version(name)!=wanted:missing.append(line)
    except PackageNotFoundError:missing.append(line)
print('Dependencies already match.' if not missing else 'Installing or updating: '+', '.join(missing))
raise SystemExit(bool(missing))
