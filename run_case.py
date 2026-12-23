"""Run one trusted local adapter on a new case, without expected.json."""
import argparse
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import jsonschema

HERE = Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_bytes())


def run(asset, path):
    if asset not in {p.name for p in (HERE/'tools').glob('cv.*') if p.is_dir()}:
        raise ValueError("Unknown local ID")
    home = HERE/'tools'/asset
    case = read(path)
    spec = read(home/'tool.json')
    for key, obj in [('tool',spec),('case',case)]:
        jsonschema.validate(obj,read(HERE/'schemas'/(key+'.schema.json')))
    media = [NS(**dict({'view':None,'geometry':None,'phase':None},**m)) for m in case['media']]
    inputs = {}
    for slot in spec['inputs']:
        s = slot['media_spec']
        hits = [m for m in media if m.modality.lower()==s['modality'].lower()
                and m.kind==s['kind'] and m.format.lower() in s['formats']
                and ('view' not in s or s['view']==m.view)
                and ('media_phase' not in slot or slot['media_phase']==m.phase)]
        if len(hits)!=1:
            raise ValueError("Expected one matching medium for "+slot['name'])
        inputs[slot['name']]=hits[0].uri
    adapter=importlib.util.spec_from_file_location('case_adapter',home/'backend.py')
    module=importlib.util.module_from_spec(adapter)
    adapter.loader.exec_module(module)
    case['media']=tuple(media)
    value,audit,used=module.Backend(NS(**case),path.resolve().parent)(NS(**spec), inputs, spec['timeout_seconds'])
    return dict(value=value,record=audit,inputs=used)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('asset')
    parser.add_argument('case',type=Path)
    opts=parser.parse_args()
    print(json.dumps(run(opts.asset,opts.case),ensure_ascii=False,indent=2,allow_nan=False))
