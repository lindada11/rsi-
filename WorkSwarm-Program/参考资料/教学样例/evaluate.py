"""Candidate interface: define normalize(text: str) -> str in the candidate file.
Normalize whitespace by trimming boundaries and collapsing runs to one ASCII space.
The function must return an empty string for empty input. Do not modify the input.
"""
import importlib.util
import json
import os
import traceback
from pathlib import Path

CASES = [
    ("alpha", "alpha"),
    ("  alpha  ", "alpha"),
    ("alpha   beta", "alpha beta"),
    ("alpha\tbeta", "alpha beta"),
    (" beta ", "beta"),
    ("", ""),
    ("alpha\nbeta", "alpha beta"),
    (" alpha   beta ", "alpha beta"),
]

def main():
    ids = [int(x) for x in os.environ["SCIENCE_AGENT_SHARDS"].split(",") if x]
    problems = []
    passed = 0
    module = None
    try:
        spec = importlib.util.spec_from_file_location("teaching_candidate", os.environ["SCIENCE_AGENT_CANDIDATE"])
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    except Exception:
        problems.append(traceback.format_exc())
    if module is not None:
        for i in ids:
            text, expected = CASES[i]
            try:
                actual = module.normalize(text)
                if actual == expected:
                    passed += 1
                else:
                    problems.append(f"case {i}: expected {expected!r}, got {actual!r}")
            except Exception:
                problems.append(f"case {i}: " + traceback.format_exc())
    result = {"valid": True, "metrics": {"pass_rate": passed / len(ids) if ids else 0.0}, "error": "\n".join(problems)}
    Path(os.environ["SCIENCE_AGENT_RESULT"]).write_text(json.dumps(result))

if __name__ == "__main__":
    main()
