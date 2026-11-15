#!/bin/zsh
set -eu
project_dir="${0:A:h}"
bridge_dir="$HOME/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns/ThreadlineBridge"
mkdir -p "$bridge_dir" "$HOME/Library/Application Support/Threadline"
cp "$project_dir"/fusion/ThreadlineBridge/*.py "$project_dir"/fusion/ThreadlineBridge/*.manifest "$bridge_dir/"
python3 - "$project_dir" <<'PY'
import json, sys
from pathlib import Path
project = Path(sys.argv[1])
config = {'reference_step':str(next((project/'assets/ocp-original/Mechanical').glob('*IEC*.stp'))),'project':str(project), 'psu_step':str(next((project/'assets/ocp-original/Mechanical').glob('PSU*.stp')))}
path = Path.home()/'Library/Application Support/Threadline/config.json'
path.write_text(json.dumps(config))
print('Bridge installed. In Fusion: Utilities > Add-Ins > Scripts and Add-Ins > Add-Ins > ThreadlineBridge > Run.')
PY
