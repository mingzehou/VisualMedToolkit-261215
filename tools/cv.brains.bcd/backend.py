"""One trusted local adapter. No patient-dependent imports or model downloads."""
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent


class Backend:
    def __init__(self, case, root):
        self.case = case
        self.root = Path(root).resolve()

    def __call__(self, tool, inputs, remaining_seconds):
        start = time.monotonic()
        budget = min(float(tool.timeout_seconds), float(remaining_seconds), 180.)
        if not math.isfinite(float(remaining_seconds)) or not (0 < budget <= 180):
            raise TimeoutError('No remaining time')
        cfg = json.loads((HERE / 'config.json').read_bytes())
        if tool.entrypoint != cfg['op'] or tool.source_revision != cfg['revision'] or set(inputs) != set(cfg['slots']):
            raise ValueError('Unexpected entrypoint, revision or slots')
        media = list(self.case.media)
        if len({i.uri for i in media}) != len(media) or len({i.media_id for i in media}) != len(media):
            raise ValueError('Duplicate media')
        jobs = {}
        for name, spec in cfg['slots'].items():
            hits = [m for m in media if m.modality.casefold() == spec['modality'].casefold()
                    and m.kind == spec['kind'] and m.format.casefold() in spec['formats']
                    and ('view' not in spec or getattr(m, 'view', None) == spec['view'])]
            if len(hits) != 1 or hits[0].uri != inputs[name]:
                raise ValueError('Ambiguous or undeclared media: ' + name)
            item = hits[0]
            rel = Path(item.uri)
            if rel.anchor or '..' in rel.parts or ':' in item.uri:
                raise ValueError('Expected local relative path')
            path = (self.root / rel).resolve()
            if not path.is_relative_to(self.root) or not path.is_file() or not path.stat().st_size:
                raise ValueError('Input missing or outside case directory')
            jobs[name] = dict(path=str(path), geometry=item.geometry or {}, fmt=item.format.lower(), id=item.media_id)
        dest = self.root / 'outputs'
        if dest.resolve() != dest or (dest.exists() and not dest.is_dir()):
            raise ValueError('Unsafe output directory')
        target = dest / cfg['product']
        if target.resolve() != target or any((self.root / m.uri).resolve() == target for m in media):
            raise ValueError('Refusing to overwrite input/link')
        dest.mkdir(exist_ok=True)
        # The native landmark writer expands its filenames to absolute paths.
        # Keep the native work area ASCII on Windows and commit via dest.
        native_root = str(dest)
        if os.name == 'nt' and not native_root.isascii():
            native_root = tempfile.gettempdir()
            if not native_root.isascii():
                import ctypes
                buf = ctypes.create_unicode_buffer(32768)
                length = ctypes.windll.kernel32.GetShortPathNameW(native_root, buf, len(buf))
                if 0 < length < len(buf) and buf.value.isascii():
                    native_root = buf.value
                else:
                    raise ValueError('Set TEMP to a writable ASCII path for BCD')
        with tempfile.TemporaryDirectory(dir=native_root) as folder:
            def left():
                t = start + budget - time.monotonic()
                if t <= 0:
                    raise TimeoutError('Time budget exhausted')
                return t
            for rel, digest in cfg['files'].items():
                p = HERE / rel
                if not p.is_file() or not p.resolve().is_relative_to(HERE):
                    raise ValueError('Install local resource: ' + rel)
                with p.open('rb') as f:
                    if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                        raise ValueError('Resource hash mismatch: ' + rel)
                left()
            env = dict(os.environ, PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', YOLO_CONFIG_DIR=folder,
                       YOLO_OFFLINE='true', YOLO_AUTOINSTALL='false', HF_HUB_OFFLINE='1',
                       OMP_NUM_THREADS='4', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='4',
                       ITK_GLOBAL_DEFAULT_NUMBER_OF_THREADS='4', MPLCONFIGDIR=folder)
            cmd = [sys.executable, '-B', str(HERE / 'worker.py')]
            payload = json.dumps([jobs, start + budget], allow_nan=False).encode()
            try:
                proc = subprocess.run(cmd, input=payload, env=env, cwd=folder, timeout=left(),
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            except subprocess.TimeoutExpired as exc:
                raise TimeoutError('Inference deadline') from exc
            if proc.returncode:
                err = proc.stderr.decode('utf8', 'replace')[-750:]
                if proc.returncode == 124:
                    raise TimeoutError(err)
                raise ValueError('Model or input error: ' + err)
            product = Path(folder) / cfg['product']
            if not product.is_file() or product.stat().st_size <= 0:
                raise ValueError('Missing model output')
            rec = json.loads((Path(folder) / 'audit.json').read_bytes())
            uri = 'outputs/' + cfg['product']
            rec.update(media_id={k: v['id'] for k, v in jobs.items()}, revision=tool.source_revision,
                       unit='1', uri=uri, method=cfg['op'], sha256=hashlib.sha256(product.read_bytes()).hexdigest(),
                       elapsed_s=round(time.monotonic()-start, 4))
            json.dumps(rec, allow_nan=False)
            left()
            with tempfile.TemporaryDirectory(dir=dest) as stage:
                staged_points = Path(stage) / cfg['product']
                staged_points.write_bytes(product.read_bytes())
                left()
                os.replace(staged_points, target)
        return uri, rec, dict(inputs)
