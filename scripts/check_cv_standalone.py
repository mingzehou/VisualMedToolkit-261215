"""Check one self-contained media adapter. Only --smoke executes trusted code."""
import argparse
import importlib.util
import json
import re
import sys
from decimal import Decimal
from pathlib import Path
from time import monotonic
from types import SimpleNamespace


def require(ok, message):
    if not ok:
        raise ValueError(message)


def local(root, uri):
    path = (root / uri).resolve()
    require(not Path(uri).is_absolute() and path.is_relative_to(root) and path.is_file(),
            f"Missing file or path outside the tool directory: {uri}")
    return path


def fields(obj, *names):
    for name in names:
        require(isinstance(obj.get(name), str) and obj[name].strip(), f"Missing string: {name}")


def select(slot, media):
    spec = slot["media_spec"]
    fields(spec, "modality", "kind")
    formats = spec.get("formats")
    require(isinstance(formats, list) and formats, "Declare media_spec.formats")
    accepted = {f.casefold() for f in formats}
    return [m.uri for m in media if m.modality.casefold() == spec["modality"].casefold()
            and m.kind == spec["kind"] and m.format.casefold() in accepted
            and (spec.get("view") is None or m.view == spec["view"])
            and (slot.get("media_phase") is None or m.phase == slot["media_phase"])]


def number(value):
    require(isinstance(value, (int, float, Decimal)) and not isinstance(value, bool),
            "Expected a numeric value")
    result = Decimal(str(value))
    require(result.is_finite(), "Non-finite value")
    return result


def verify(root, spec, expected, value):
    kind = spec["value_type"]
    if kind in ("quantity", "integer"):
        actual = number(value)
        if kind == "integer":
            require(actual == actual.to_integral_value(), "Expected integer")
        for key in ("minimum", "maximum"):
            if spec.get(key) is not None:
                bound = Decimal(str(spec[key]))
                require(actual >= bound if key == "minimum" else actual <= bound, key)
        tolerance = number(expected.get("absolute_tolerance", 0))
        require(abs(actual - number(expected["value"])) <= tolerance, "Numeric result outside tolerance")
    else:
        require(value == expected["value"], "Result differs from expected.json")
        if kind == "text":
            require(isinstance(value, str) and local(root, value).stat().st_size > 0,
                    "Expected nonempty output file")
        elif kind == "enum":
            require(value in spec["choices"], "Unknown class")
        elif kind == "boolean":
            require(type(value) is bool, "Expected boolean")
        else:
            raise ValueError(f"Unsupported standalone output type: {kind}")


def check(root, smoke=False):
    root = root.resolve()

    def read(name):
        return json.loads(local(root, name).read_text(encoding="utf-8"))

    tool, case, expected = map(read, ("tool.json", "case.json", "expected.json"))
    backend = local(root, "backend.py")
    fields(tool, "asset_id", "version", "metric", "method", "entrypoint", "source", "source_revision")
    require(re.fullmatch(r"[A-Za-z][A-Za-z0-9._-]*", tool["asset_id"]), "Invalid asset_id")
    require(re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", tool["version"]), "Invalid version")
    require(tool["category"] == "IMAGING" and tool["state"] == "DRAFT"
            and tool["review_status"] == "PENDING_REVIEW", "Expected an IMAGING draft")
    require(isinstance(tool["aliases"], list) and tool["aliases"], "Missing aliases")
    require(not tool.get("dependencies") and tool["inputs"], "Use independent media inputs")
    require(0 < number(tool["timeout_seconds"]) <= 180, "Timeout must be in (0, 180]")
    fields(case, "case_id", "question")
    require(isinstance(case.get("patient_note"), str), "Use an empty string if no patient_note")
    media = []
    for m in case["media"]:
        fields(m, "media_id", "uri", "modality", "kind", "format")
        local(root, m["uri"])
        media.append(SimpleNamespace(**dict({"geometry": None, "view": None,
                                             "phase": None, "frame_number": None}, **m)))
    require(media and len(media) == len({m.uri for m in media}) == len({m.media_id for m in media}),
            "Missing or duplicate media")
    inputs, slots = {}, []
    for slot in tool["inputs"]:
        fields(slot, "name", "semantic")
        require(slot["source"] == "media" and slot["value_type"] == "text"
                and slot["unit"] == "1", "Inputs must be media URIs")
        require(all(s.name != slot["name"] for s in slots), "Duplicate slot name")
        candidates = select(slot, media)
        if candidates or slot.get("required", True):
            require(len(candidates) == 1, f"Expected one matching file for {slot['name']}")
            inputs[slot["name"]] = candidates[0]
        spec = SimpleNamespace(**dict({"view": None}, **slot["media_spec"]))
        slots.append(SimpleNamespace(**{**slot, "media_spec": spec,
                                        "media_phase": slot.get("media_phase")}))
    output = tool["output"]
    fields(output, "semantic", "value_type", "unit")
    require(output["name"] == "value" and output["unit"] == expected["unit"], "Check name and unit")
    if output["value_type"] != "text":
        verify(root, output, expected, expected["value"])
    else:
        fields(expected, "value")
    report = {"asset_id": tool["asset_id"], "basic_check": "ok", "executed": False}
    if smoke:
        # Import only the adapter selected by the user. This process is not a sandbox.
        module_spec = importlib.util.spec_from_file_location("cv_adapter", backend)
        module = importlib.util.module_from_spec(module_spec)
        sys.modules[module_spec.name] = module
        sys.path.insert(0, str(root))
        module_spec.loader.exec_module(module)
        case_obj = SimpleNamespace(**{**case, "media": tuple(media)})
        tool_obj = SimpleNamespace(**{**tool, "inputs": tuple(slots), "output": SimpleNamespace(**output)})
        start = monotonic()
        value, record, used = module.Backend(case_obj, root)(tool_obj, dict(inputs), tool_obj.timeout_seconds)
        require(monotonic() - start <= tool_obj.timeout_seconds, "Time budget exceeded")
        require(isinstance(record, dict) and used == inputs, "Check record and returned inputs")
        json.dumps(record, allow_nan=False)
        verify(root, output, expected, value)
        report.update(executed=True, value=str(value), unit=output["unit"])
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--smoke", action="store_true", help="Execute a trusted backend.py locally")
    args = parser.parse_args()
    print(json.dumps(check(args.root, args.smoke), ensure_ascii=False))
