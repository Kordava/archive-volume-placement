"""Archive Volume Placement."""
import argparse
import json
import sys
from pathlib import Path



def run(scenario):
    """Choose the first suitable volume in priority order."""
    required = scenario["required"]
    if type(required) is not int or required < 1:
        raise ValueError("required bytes must be positive")
    trace = []
    for volume in scenario["volumes"]:
        name = volume["name"]
        if not volume["available"]:
            reason = "disabled"
        elif volume["free"] < required:
            reason = "insufficient-space"
        else:
            trace.append([name, "selected"])
            return {"volume": name, "trace": trace}
        trace.append([name, reason])
    return {"volume": None, "trace": trace}


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
