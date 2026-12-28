"""Capture the upstream deterministic demo's exact missions, files, and replies.

No model call is made. The OpenCode user wrapper is reconstructed from the
pinned Proposer._opencode implementation and is labelled as not sent.
"""

from __future__ import annotations

import difflib
import json
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
sys.path.insert(0, str(PROJECT / "code"))

from harness2.core.schedule import run_domain
from harness2.demo import DemoAdapter, DemoProposer


WRAPPER = (
    "Read MISSION.md first. Do what it asks. Reply with the requested output as "
    "your final message AND save it verbatim to output/answer.md."
)


class CaptureDemo(DemoProposer):
    def call(self, mission, context_dir, label, **kwargs):
        context = Path(context_dir)
        task_id = next(p for p in context.parts if p in ("ledger-1", "ledger-2"))
        root = HERE / "会话" / task_id / label
        root.mkdir(parents=True, exist_ok=True)
        shutil.copytree(context, root / "输入文件", dirs_exist_ok=True)
        system = kwargs.get("system", "")
        request = {
            "evidence_kind": "actual deterministic demo call; no model request sent",
            "task_id": task_id,
            "label": label,
            "channel": self.spec.kind,
            "model": self.spec.model,
            "system_argument": system,
            "mission": mission,
            "context_dir": str(context),
            "harvest": kwargs.get("harvest"),
            "opencode_user_wrapper_reconstructed_not_sent": WRAPPER,
            "platform_system_prompt": "not captured; demo does not invoke OpenCode",
        }
        (root / "请求.json").write_text(json.dumps(request, ensure_ascii=False, indent=2) + "\n")
        (root / "MISSION.md").write_text(
            (f"{system}\n\n---\n\n" if system else "") + mission
        )
        (root / "OpenCode-user-复原未发送.txt").write_text(WRAPPER + "\n")
        reply = super().call(mission, context_dir, label, **kwargs)
        (root / "响应.txt").write_text(reply.text + "\n")
        if reply.workspace:
            shutil.copytree(reply.workspace, root / "输出Harness", dirs_exist_ok=True)
            before = root / "输入文件" / "harness" / "scripts" / "summarize.py"
            after = root / "输出Harness" / "scripts" / "summarize.py"
            diff = "".join(difflib.unified_diff(
                before.read_text().splitlines(keepends=True),
                after.read_text().splitlines(keepends=True),
                fromfile="before/scripts/summarize.py", tofile="after/scripts/summarize.py"
            ))
            (root / "改动.diff").write_text(diff)
        return reply


def main():
    if (HERE / "结果.json").exists():
        raise SystemExit("已有采集产物；为保留原始证据，不覆盖。请使用新案例目录重跑。")
    adapter = DemoAdapter(HERE / "运行产物")
    proposer = CaptureDemo(adapter.spec.channels["proposer"])
    result = run_domain(
        "accounting", adapter.tasks(), 2,
        adapter=adapter, prop=proposer,
        runs_root=adapter.spec.runs_root,
        library_root=adapter.root / "library" / "k2",
        modes=("agg",),
    )
    result.update({
        "execution_count": adapter.execution_count,
        "editor_calls": len(proposer._calls),
        "python": sys.version,
        "source_commit": "1cfe254e8d25b15f37048c3730134686abe60335",
        "actual_model_calls": 0,
        "mode": "parallel only",
    })
    assert (result["done"], result["failed"]) == (2, 0)
    assert (adapter.execution_count, len(proposer._calls)) == (16, 16)
    for task_id, expected in (("ledger-1", "85.15"), ("ledger-2", "20.25")):
        summary = json.loads((adapter.spec.runs_root / "demo-oc-agg2" / task_id / "summary.json").read_text())
        sel = summary["selections"]["agg"]
        assert (Path(sel["chosen_run_dir"]) / "answer.txt").read_text().strip() == "Total: " + expected
        assert summary["modes"]["agg"]["ledger"]["R"] == 8
        assert summary["modes"]["agg"]["ledger"]["P"] == 6
    requests = sorted((HERE / "会话").rglob("请求.json"))
    assert len(requests) == 16
    assert all(json.loads(p.read_text())["system_argument"] == "" for p in requests)
    first = HERE / "会话/ledger-1/inv1.a1/输入文件"
    second = HERE / "会话/ledger-2/inv1.a1/输入文件"
    assert not (first / "library").exists()
    assert (second / "library/harnesses/ledger-1/EXPERIENCE.md").is_file()
    (HERE / "结果.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
