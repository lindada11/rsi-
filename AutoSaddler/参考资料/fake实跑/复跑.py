"""运行官方 fake 配置，只改产物目录；不调用模型，不安装项目的付费 Provider SDK。"""
from collections import Counter
from dataclasses import asdict
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code/src"))

import yaml
from autosaddler.v2.config.registry import build_runtime

HERE = Path(__file__).resolve().parent
config = yaml.safe_load((ROOT / "code/configs/v2/local_template.yaml").read_text())
config["storage"]["run_root"] = str(HERE / "runs")
config_path = HERE / "local_template.yaml"
config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
runtime = build_runtime(config_path, run_id="survey-20261019")
result = runtime.engine.run()
before = len(runtime.store.events())
resumed = build_runtime(config_path, run_id="survey-20261019").engine.run()
summary = {
    "result": asdict(result),
    "event_counts": dict(Counter(e.event_type for e in runtime.store.events())),
    "event_count": before,
    "resume_equal": resumed == result,
    "completed_resume_did_not_append_events": len(runtime.store.events()) == before,
    "validation_scope": "deterministic fake only; no LLM or GAIA2 benchmark execution",
}
(HERE / "验证摘要.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print(json.dumps(summary, ensure_ascii=False, indent=2))
