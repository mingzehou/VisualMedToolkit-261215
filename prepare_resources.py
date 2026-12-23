"""Check or import resources from a local folder. Never downloads or executes files."""
import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = json.loads((root / 'resources.json').read_bytes())

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-dir', type=Path, help='Folder containing downloaded and unpacked resources')
    parser.add_argument('--tool', choices=sorted(manifest), help='Limit the check to one tool ID')
    args = parser.parse_args()
    pending = {}
    loaded = set()
    tools = [args.tool] if args.tool else sorted(manifest)
    for name in tools:
        for item in manifest[name]:
            path = (root / 'tools' / name / item['path']).resolve()
            if not path.is_relative_to(root / 'tools' / name):
                raise ValueError('Unsafe destination')
            if path.exists():
                if sha(path) != item['sha256']:
                    raise ValueError(f'Unexpected hash, file left untouched: {path}')
                continue
            pending.setdefault(item['size'], {}).setdefault(item['sha256'], []).append((name, path))
    if args.from_dir:
        if not args.from_dir.is_dir():
            parser.error('Input directory does not exist')
        for src in args.from_dir.rglob('*'):
            if not pending:
                break
            if not src.is_file() or src.is_symlink():
                continue
            size = src.stat().st_size
            if size not in pending:
                continue
            digest = sha(src)
            if digest not in pending[size]:
                continue
            for name, dst in pending[size][digest]:
                dst.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(dir=dst.parent) as t:
                    tmp = Path(t) / 'resource'
                    shutil.copyfile(src, tmp)
                    if sha(tmp) != digest or dst.exists():
                        raise ValueError(f'Import stopped: {dst}')
                    tmp.rename(dst)
                loaded.add(dst)
            del pending[size][digest]
            if not pending[size]:
                del pending[size]
    missing = {name for values in pending.values() for pairs in values.values() for name, _ in pairs}
    for name in tools:
        if name in missing:
            print('NEEDS FILES', name, '-> tools/' + name + '/WEIGHTS.md')
        else:
            print('READY', name)
    print(f'Imported {len(loaded)} files. Resources ready for {len(tools)-len(missing)}/{len(tools)} tools.')
    return 1 if args.from_dir and missing else 0

if __name__ == '__main__':
    raise SystemExit(main())
