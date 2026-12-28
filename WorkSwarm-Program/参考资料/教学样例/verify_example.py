from pathlib import Path
import ast
import importlib.util
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import types

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORE = ROOT / "code/agent-core/openjiuwen/rsi/artifact_rsi/program_opt"
# Load only the original leaf modules, without initializing the SDK or a model.
ad = types.ModuleType("agentdescent")
ad.__path__ = [str(ROOT / "参考资料/agentdescent-0.4.6")]
sys.modules[ad.__name__] = ad
pkg = types.ModuleType("teaching_program_opt")
pkg.__path__ = [str(CORE)]
sys.modules[pkg.__name__] = pkg

def leaf(name):
    full = pkg.__name__ + "." + name
    spec = importlib.util.spec_from_file_location(full, CORE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[full] = module
    spec.loader.exec_module(module)
    return module

program = leaf("program")
prompt = leaf("prompt")
shape = leaf("reply_format").format_for("files")
scorecard = leaf("scorecard")
roles = leaf("shard_roles")
card = json.loads((HERE / "run/scorecard.json").read_text())
permutation = roles.case_permutation(8, 0)
rollout = roles.cases_for([0], 8, 0)
gate = roles.cases_for(range(2, 6), 8, 0)
test = roles.cases_for(range(6, 8), 8, 0)

def evaluate(source, cases):
    with tempfile.TemporaryDirectory(prefix="workswarm-program-teaching-") as directory:
        work = Path(directory)
        (work / "candidate.py").write_text(source)
        (work / "evaluate.py").write_text((HERE / "evaluate.py").read_text())
        env = dict(os.environ)
        env.update(SCIENCE_AGENT_CANDIDATE="candidate.py", SCIENCE_AGENT_SHARDS=",".join(map(str, cases)), SCIENCE_AGENT_RESULT="result.json", PYTHONDONTWRITEBYTECODE="1")
        result = subprocess.run([sys.executable, "-I", "evaluate.py"], cwd=work, env=env, capture_output=True, text=True, timeout=10)
        assert result.returncode == 0, result.stderr
        return json.loads((work / "result.json").read_text())

seed = (HERE / "seed/candidate.py").read_text()
first = (HERE / "candidate1.py").read_text()
second = (HERE / "candidate2.py").read_text()
bad = (HERE / "candidate1-before-repair.py").read_text()
results = {name: evaluate(source, gate) for name,source in [("seed",seed),("candidate1",first),("candidate2",second)]}
assert [results[x]["metrics"]["pass_rate"] for x in results] == [.5,.75,.5]
results["candidate1_test"] = evaluate(first,test)
results["broken_rollout"] = evaluate(bad,rollout)
results["damaged_seed_gate"] = evaluate('def normalize(text):\n    return None\n',gate)
results["unimportable_gate"] = evaluate('raise RuntimeError("teaching import failure")\n',gate)
results["repeat_seed_gate"] = evaluate(seed,gate)
assert results["candidate1_test"]["metrics"]["pass_rate"] == .5
assert results["broken_rollout"]["metrics"]["pass_rate"] == 0
assert results["damaged_seed_gate"]["metrics"]["pass_rate"] == 0
assert results["unimportable_gate"]["metrics"]["pass_rate"] == 0
# Use the actual reply parser and scorer leaf functions.
reply = "```python name=candidate.py\n" + first + "```\n"
files,summary = shape.parse(reply,{"candidate.py":seed},"candidate.py")
assert files["candidate.py"].strip() == first.strip()
assert program.edits_an_existing_file({"candidate.py":seed},files)
scored = scorecard.score_candidate(card["scorecard"],{"pass_rate":.75},{"pass_rate":.5})
assert scored.reward == .75 and scored.acceptable
# Execute the original FlatPuct class and its value classes without importing
# the rest of AgentDescent. This checks its exact rank/selection arithmetic.
from dataclasses import dataclass, field
from typing import *
selection = ROOT / "参考资料/agentdescent-0.4.6/selection.py"
source_ast = ast.parse(selection.read_text())
selected = [node for node in source_ast.body if isinstance(node,ast.ClassDef) and node.name in {"Candidate","SelectionContext","SingleHead","FlatPuct"}]
ns = dict(globals())
exec(compile(ast.Module(body=selected,type_ignores=[]),str(selection),"exec"),ns)
Candidate,Context,FlatPuct = (ns[x] for x in ["Candidate","SelectionContext","FlatPuct"])
rows = (Candidate("puct",0,score=.5,selected=1),Candidate("puct",1,score=.75,selected=1,parent=0))
assert FlatPuct().select(Context(head=rows[0],candidates=rows),1)[0].version == 1
puct_values=[math.sqrt(2)/4,1+math.sqrt(2)/4]
# These rendered prompts are static teaching requests, never sent to a model.
contract = ast.get_docstring(ast.parse((HERE/"evaluate.py").read_text()))
mutation = prompt.mutation_prompt(statement=card["statement"],parent_code=seed,parent_score=.5,best_score=.5,script_contract=contract,entrypoint="candidate.py",reply_format=shape)
(HERE/"生成请求.md").write_text("# 教学生成请求（未发给模型）\n\n"+mutation)
repair = prompt.repair_prompt(bad,results["broken_rollout"]["error"],"candidate.py")
(HERE/"修复请求.md").write_text("# 教学修复请求（未发给模型）\n\n"+repair)
(HERE/"候选1教学返回.txt").write_text(reply)
summary={"verification_scope":"teaching evaluator + production leaf helpers + extracted original FlatPuct classes; not a full engine/model run","permutation":permutation,"rollout_check_case_ids":rollout,"gate_case_ids":gate,"test_case_ids":test,"evaluation_results":results,"candidate1_normalized_score":scored.reward,"puct_after_first_candidate":puct_values,"selected_parent_for_candidate2":1,"all_assertions_passed":True}
(HERE/"离线验证结果.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(json.dumps({"all_assertions_passed":True,"gate_scores":[.5,.75,.5],"test_score":.5,"case_permutation":permutation},ensure_ascii=False))
