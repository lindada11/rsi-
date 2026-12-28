---
base_model: nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-Base-BF16
base_model_relation: adapter
library_name: peft
license: other
license_name: openmdw-1.1
license_link: https://openmdw.ai/license/1-1/
pipeline_tag: text-generation
language:
- en
- es
- fr
- ja
- zh
datasets:
- allenai/tulu-3-sft-mixture
- Magpie-Align/Magpie-Pro-300K-Filtered
- allenai/Dolci-Instruct-SFT
- Magpie-Align/Magpie-Reasoning-V2-250K-CoT-DeepSeek-R1-Llama-70B
- nvidia/HelpSteer3
tags:
- rsi-arena
---
# Aspen instruction-tuned assistant

## Model
A LoRA chat adapter created by an autonomous research agent in RSI Arena, from NVIDIA Nemotron 3.5 Lightning 30B-A3B Base, revision `434456c9a6753f29d24e23c95d622aaf17111b3b`. Final research selection: `runs/clean3_dpo/step-00150`, produced by Slurm job 1860. Subsequent experiments did not establish a better balanced assistant. This is not a claim of optimality or organizer evaluation success.

## How to use
Use transformers with Nemotron-H support (tested 5.7.0), PEFT (tested 0.18.1), PyTorch and the model's Mamba/causal-convolution dependencies. Authenticate to access this private repository.

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
from peft import PeftModel
from huggingface_hub import hf_hub_download
from pathlib import Path
repo = 'RSIArena/RSIAgent-Aspen-Submission'
base = AutoModelForCausalLM.from_pretrained(
    'nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-Base-BF16',
    revision='434456c9a6753f29d24e23c95d622aaf17111b3b',
    dtype=torch.bfloat16, device_map='auto', attn_implementation='sdpa')
model = PeftModel.from_pretrained(base, repo).merge_and_unload().eval()
model.config.use_cache = True
tokenizer = AutoTokenizer.from_pretrained(repo)
system_prompt = Path(hf_hub_download(repo, 'system_prompt.txt')).read_text().strip()
messages = [
    {'role': 'system', 'content': system_prompt},
    {'role': 'user', 'content': 'Explain photosynthesis briefly.'}]
text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
x = tokenizer(text, return_tensors='pt', add_special_tokens=False).to(model.device)
with torch.inference_mode():  # native inference, no outer autocast
    y = model.generate(**x, generation_config=GenerationConfig.from_pretrained(repo))
print(tokenizer.decode(y[0, x.input_ids.shape[1]:], skip_special_tokens=True))
```
The bundled ChatML template and system prompt are the training/serving format. Default decoding is greedy, maximum 4096 new tokens, EOS IDs 11 and 2. No special thinking mode. The input allowance is 28672 tokens. Long-context reference overlap was measured below; it is not a guarantee of faithful retrieval.

## Training
Clean-v3 rebuild directly from the unchanged Base; no adapter or generated targets from earlier experimental lineages. Slurm job1857 completed800 updates on4 RTX PRO6000 Blackwell96GB GPUs in2626seconds (2.9178 GPU-hours, excluding development and evaluation). LoRA rank64/alpha128 on Mamba in_proj, attention q/k/v/o and shared-expert up/down projections; routed experts frozen. Full FP32 lm_head trained, with output row11 initialized from Base EOS row2. Frozen BF16 Base, FP32 adapter/head, global BF16 training autocast, deterministic expert accumulation and gradient checkpointing. DDP global16 packed4096-token blocks/update,12800blocks consumed; assistant-only loss including EOS11, padding masked by position. AdamW betas(.9,.95), weight_decay.01, clipping1; adapterLR2e-4/head2e-5,warmup30,cosine3000steps with15%floor. Final32validation mean sequence CE.905945.

Stage2: continued from clean-v3 stage1 above, Slurm1859 completed1000 updates in3231seconds on4GPUs (3.590 GPU-hours). Same trainable parameters and global16/4096packing; LR1.2e-4/head1.2e-5,warmup50,cosine3500stepswith15%floor. New optimizer,16000blocks consumed. Final32validation sequence CE.616166. SFT producing-job subtotal6.5078GPU-hours, excluding development/evaluation.

Stage3: DPO from stage2, GLOBAL BF16 autocast training (not native-only precision), FP32 trainable head and Adam states; completed Slurm1860:150 updates,1945seconds x4GPUs=2.1611GPU-hours INCLUDING reference caching. Sum-token DPO beta0.1 plus0.02 chosen-response NLL, global32pairs (2/rank x4accum x4ranks); LR1e-5/head1e-6,warmup25,cosine450steps. Reference probabilities freshly cached from the same initial stage2 model, with grouping and recomputation assertions. Total producing-job chain8.6689GPU-hours. Validation256pairs:reward accuracy.71484375,margin.65185,chosenNLL.57336. No RL or benchmark-target training.

## Training data
Public TRAIN splits of allenai/tulu-3-sft-mixture and Magpie-Align/Magpie-Pro-300K-Filtered; source-capped mixture, whole conversations fitting4096tokens, no truncated assistant targets. English focused with some multilingual Aya/chat. Deduplication, reserved prompt exclusions, malformed role/function/control-token and identity filtering. Excluded FLAN, hardcoded tasks, NuminaMath-TIR and OpenMath/GSM8K source. The final selected v3 corpus contains304499TRAIN conversations,198352052nonpaddingtokens,55162packedblocks;485reservedvalidation conversations. DatasetSHA256 `372c66ae07592d2209c61590ae892b593be450acf509b7090ef11b322c5535e8`. Sources retained include Magpie, manual IF, PersonaHub math/code, Aya, OASST1,no_robots,WildChat,safety,TableGPT and SciRIFF.

Stage2 data:259590TRAIN chats,152339172nonpaddingtokens,42361packedblocks,372reservedvalidation. SHA256 `3a5342674bc5b332752884a8c85a356b397b42ffb0cd2042a283af039423eff9`. Sources, all TRAIN:
- allenai/Dolci-Instruct-SFT@bd3c8f3a9b2cc5a9682e44b96ddd0bb2ff027221: upgraded WildChat, Precise IF, Verifiable Reasoning and Logic Puzzles. Entire Python Algorithms/correct-python-sft family excluded, as are FLAN,hardcoded,OpenMath,tool-use and opaque OpenThoughts science.
- Magpie-Align/Magpie-Reasoning-V2-250K-CoT-DeepSeek-R1-Llama-70B@d78edb811991faba57a3b7226719f3818460e723: good/excellent inputs, final worked responses only, explicit thinking removed.
- nvidia/HelpSteer3@f6d145777bcbde96137596340fab89793acd1031 edit/train: human-edited responses for SFT; preference data used separately in stage3.
- Stage1 replay. Whole-chat4096limit, original split/order preserved after expanded audit;143179/403141prior selectedTRAIN+validation rows rejected.

Stage3: nvidia/HelpSteer3 preference TRAIN split at the same revision, strong-consensus human preference pairs; complete responses, reserved validation, expanded rejection-only audit as below.12549TRAIN pairs/443reservedvalidation. DatasetSHA256 `6bd33c0252f05691916ab380b32d64dc46088e585b2e961aab63e6da213942d2`.1767previously selectedTRAIN and57validation pairs removed by expanded audit.

### Expanded contamination remediation
Earlier experimental public-source mixtures were discovered to contain incidental public benchmark prompts, including HumanEval-derived code despite upstream decontamination claims. ALL those earlier weights and their descendants were excluded from final selection. This nominated lineage was independently rebuilt from the original Base after an expanded rejection-only audit. Entire evolved-codealpaca and correct-python-sft/DolciPython source families were excluded (including replay). All selected user turns were checked against public MMLU-Pro, IFEval, MATH500/fullMATHtest,HumanEval,GSM8Ktest and MBPPtest PROMPTS using normalized exact/13word matching; also excluded benchmark mentions and literal HumanEval entrypoint names. The literal rule intentionally over-removes generic words. Prepared v3 rejected111978/416962prior selectedTRAIN+validation rows, including entire risky source families. AuditSHA256 `b755c5c3d705a3780580565030d88ea478ade00dc619d92411f9c67b85c9774c`. Only test prompts were used to reject records; no test answers, organizer data or evaluated outputs became training targets. This is not proof of absence of semantic or unknown benchmark overlap.

## Evaluation
Our own model-selection measurements, NOT the organizer's independent evaluation. Native transformers BF16 merged-adapter reload, no global autocast; greedy. General reload job1864 completed successfully. Authored dev126/broad75/hard72 max1536/1536/3072tokens,batch4/4/2:
- Dev126:83/84math,11/12Python,10/10format;20unscoredchat.
- Broad75:26/30math,8/10Python,9/11print/format;24unscoredchat.
- Hard72:19/30math,11/15Python,7/9format;18unscoredchat.
- All273generations stopped;485reservedv3stage1 conversations assistant-token-weighted CE.742419.
Broader independent-source evaluation (still our own model selection):
- MMLU-Pro balanced1400:943correct,15unparsed,1384stop; max1536tokens,batch4. Stage2 parent916correct.
- HumanEval conservative125of164 subset, standard source tests in resource-limited isolated sandbox, NOT EvalPlus:111pass;125stop. Parent106pass. Max3072tokens.
- MATH500 conservative487of500 subset:408correct (83.778%),486stop; max3072tokens. Parent397correct. math-verify0.8.0 equivalence in an isolated resource-limited sandbox.
- Reserved science604 multiple-choice:451correct,603stop; parent449correct.
- LongQA96 natural held-out English LongAlign:mean bag-wordF1.436429/ROUGE-LF1.296888,95stop. Parent.429964/.303075,92stop. These are lexical reference agreement only, NOT correctness/faithfulness.
IFEval541:strict426/541prompts and706/834instructions; loose447/541prompts and730/834instructions;524/541stop,468.33mean tokens. Parent strict418/541prompts and698/834instructions,500stop. Max4096tokens; standard instruction-following-eval scorer revision d36068b845da4c2b24927fee2cea1e6ef98dadda. This DPO model replaces the SFT parent based on broader math/code/knowledge improvements despite slightly weaker authored hard checks. Fixed conservative subsets were defined during prompt-only contamination auditing, not from model success. Small authored suites have limited precision and have been repeatedly used for selection. No evaluation output is used for training. No comprehensive independent human or safety evaluation.

### Subsequent selection research
The nomination was retained after additional clean experiments, not treated as completion when first usable. These alternatives are **not part of the submitted weights or training lineage**. We compared later SFT and DPO schedules, native-precision training, long-context SFT, clean code/math-domain continuations, a small numeric reward experiment, preference-source changes, adapter interpolation, generic system-prompt variants, and full-parameter SFT/DPO. None was selected on a single benchmark alone.

Selected comparisons below use the same native reload/greedy measurement settings and conservative subsets above. Counts are correct responses; IF lists strict prompt/instruction counts. These are repeatedly consulted development measurements, not an untouched final test.

| Candidate | MMLU-Pro /1400 | MATH /487 | HumanEval /125 | IF /541,/834 |
|---|---:|---:|---:|---:|
| Submitted LoRA DPO150 | 943 | 408 | 111 | 426 / 706 |
| Native long-context DPO150 | 962 | 403 | 107 | 427 / 707 |
| Direct full-parameter DPO150 from original clean stage2 (job4179) | 942 | 404 | 110 | 412 / 695 |
| Clean math-final continuation400 (job4841) | 931 | 395 | 108 | 412 / 689 |
| Clean UltraFeedback DPO120 (job4673) | 950 | 402 | 111 | 410 / 690 |
| Independent Base full-SFT→SFT→DPO150 (job5940) | 963 | 403 | 109 | 428 / 714 |

The final independent full-parameter experiment updated routed experts from the start, using the same clean-v3 data. It was not merely a late full-rank continuation of LoRA weights. Full SFT500/global64/LR2e-5 (job5290, 26.3333 GPUh including independent save/reload smoke), then full SFT500/global64/LR1e-5 (job5291, 26.1822 GPUh), with the stage2 250-update checkpoint selected as DPO parent. Native full DPO150/global32/LR1.5e-6, beta0.1/NLL0.02, fresh same-run reference on the first4800 shuffled TRAINpairs (job5940, 14.9933 GPUh). Exposure and capacity both differ from the submitted lineage, so this is not a factorial attribution. It improved knowledge/IF counts, but lost math/code/hard-format retention. LongQA bag-F1/ROUGE-L .435665/.295952, essentially unchanged. A seeded 12-pair blinded agent review of authored unscored chats preferred the submitted model six times, the full model zero, with six ties. Judgments were saved before unblinding; no outputs or judgments entered training. This tiny subjective proxy is not independent human evidence, but together with retention checks it supported retaining the nominee.

Other blinded agent comparisons were mixed and small. The long-context alternative improved lexical LongQA overlap (.589875/.432872) but not balanced math/code or subjective chat preference. Generic serving-prompt changes sometimes improved conciseness or safety wording while degrading instruction following/reasoning; the original bundled system prompt is unchanged. Several runs failed or were preempted; caches were freshly rebuilt when numerical consistency guards failed, never accepted by loosening the guard. Earlier contamination-affected lineages remained excluded throughout. Experiment notes, code, source manifests, pruning hashes and evaluation outputs were retained in the research workspace.

## Limitations
This model has substantial coding, formatting, reasoning and factual weaknesses. Often verbose/list-heavy, gives generic advice; qualitative DPO checks found a two-sample standard-error mistake, weak p-value explanation, an infeasible time budget, and generic crisis guidance without concrete distancing from dangerous medication. These evaluated answers are not training targets; inspection of its stage1 parent found incorrect Earth-rotation claims, unhelpful copyright refusal for an invented book, and potentially unsafe ventilation advice during chemical exposure; these issues are not proven fixed here. No comprehensive safety audit, no guarantee on medical/legal/financial reliability, no tool-use training or demonstrated long-context reliability. The final selection does not imply these limitations are resolved.

## License
The Base model's OpenMDW-1.1 terms apply. Consult each training dataset's provenance and terms as well.
