"""Runs inside a new temporary working directory for every case."""
import json
import sys
import time
from pathlib import Path
from inference import predict

here = Path(__file__).resolve().parent
cfg = json.loads((here / 'config.json').read_bytes())
jobs, deadline = json.loads(sys.stdin.buffer.read())
try:
    rec = predict(cfg['op'], jobs, here, Path(cfg['product']), deadline)
except TimeoutError as e:
    print(e, file=sys.stderr)
    sys.exit(124)
Path('audit.json').write_text(json.dumps(rec, allow_nan=False), encoding='utf8')
