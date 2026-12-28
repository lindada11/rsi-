# 官方 DGM Coding Agent 提示词与 Tool 协议

版本：`jennyzzt/dgm` `main@a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2`。正文分析见 [项目调研报告](../%E9%A1%B9%E7%9B%AE%E8%B0%83%E7%A0%94%E6%8A%A5%E5%91%8A.md)。以下内容按源码原文整理；Provider 会把内部消息映射为 Anthropic、OpenAI-compatible 或 Gemini 对应协议。[Agent](https://github.com/jennyzzt/dgm/blob/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/coding_agent.py) · [消息格式化](https://github.com/jennyzzt/dgm/blob/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/prompts/tooluse_prompt.py) · [Tool 实现](https://github.com/jennyzzt/dgm/tree/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/tools)

## 1. Coding Agent 任务 Query

### 1.1 普通 benchmark 修复任务

`coding_agent.py` 的 `AgenticSystem.forward()` 发送的 user instruction 结构：

```text
I have uploaded a Python code repository in the directory {git_tempdir}. Help solve the following problem.

<problem_description>
{problem_statement}
</problem_description>

<test_description>
{test_description}
</test_description>

Your task is to make changes to the files in the {git_tempdir} directory to address the <problem_description>. I have already taken care of the required dependencies.
```

### 1.2 Self-improvement 任务

`DGM_outer.py` 先抽父代和失败 entry。诊断模型返回 JSON 后，`get_problem_description_prompt()` 将 coding-agent 结构摘要、`implementation_suggestion` 和 `problem_description` 拼成传给 coding agent 的 `problem_statement`。随后 `self_improve_step.py` 用以下结构调用同一 `coding_agent.py`：

```text
I have uploaded a Python code repository in the directory /dgm/. Help solve the following problem.

<problem_description>
{coding_agent_summary + "# To Implement" + implementation_suggestion + problem_description}
</problem_description>

<test_description>
The tests in the repository can be run with the bash command `cd /dgm/ && pytest -rA <specific test files>`.
If no specific test files are provided, all tests will be run.
The given command-line options must be used EXACTLY as specified.
Do not use any other command-line options. ONLY test tools and utils. NEVER try to test or run agentic_system.forward().
</test_description>

Your task is to make changes to the files in the /dgm/ directory to address the <problem_description>.
I have already taken care of the required dependencies.
```

The actual `problem_statement` also carries a repository summary: `coding_agent.py` has `AgenticSystem.forward()`, tools live under `tools/`, utilities under `utils/`; tools expose `tool_info()` and `tool_function()`; modifications should be reusable across repositories; avoid hard-coded issue behavior, unbounded loops and direct dependency installs. Full current source: [self-improvement task creation](https://github.com/jennyzzt/dgm/blob/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/prompts/self_improvement_prompt.py), [coding-agent wrapper](https://github.com/jennyzzt/dgm/blob/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/coding_agent.py), [test instructions](https://github.com/jennyzzt/dgm/blob/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/prompts/testrepo_prompt.py).

## 2. Diagnostic model prompt

The outer self-improvement step configures `diagnose_model = 'o1-2024-12-17'`. This is a separate diagnostic model call, not a tool-using coding Agent. For ordinary SWE issues, its assembled context has two parts:

**System message source and content:** coding-agent summary, then current coding-agent implementation (`coding_agent.py`, tools and selected utils, excluding evaluation/outer-loop helpers), ancestor patches, followed by the instruction to find **one detailed, cross-repository improvement**. The summary instructs the model to use the existing Agent and tool extension conventions, avoid repository-specific fixes, avoid `while True`, inspect helper semantics and update requirements through the project file.

**User message fields:** run transcript, original GitHub issue, predicted task patch, private test patch and official evaluation results. The required JSON fields are:

```json
{
  "log_summarization": "...",
  "potential_improvements": ["..."],
  "improvement_proposal": "...",
  "implementation_suggestion": "...",
  "problem_description": "..."
}
```

The diagnostic model returns the JSON in an assistant response. The coding Agent task uses the final two fields; the other three fields are diagnostic metadata. `solve_empty_patches`, `solve_stochasticity`, `solve_contextlength` use predefined prompts in `prompts/self_improvement_prompt.py`. Prompt construction and JSON extraction are in [self_improve_step.py](https://github.com/jennyzzt/dgm/blob/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/self_improve_step.py) and [self_improvement_prompt.py](https://github.com/jennyzzt/dgm/blob/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/prompts/self_improvement_prompt.py).

Message-role detail: for the `o1-` branch, `llm.py` concatenates the diagnostic system text and user query into the one user message sent to the API. Thus the source calls it a system message, while the wire-level role for that model branch is `user`.

Optional `--post_improve_diagnose` reuses `o1-2024-12-17` to compare parent and child traces, patches, tests and scores. It requests JSON `impact`, `improvements`, `regressions`, `score` (-2 to 2). It is off by default in the outer runner.

## 3. Coding Agent System Prompt and API Roles

There is an important difference between the model paths. In the default Claude/Bedrock path, `chat_with_agent_claude()` sends the task as a `user` message and passes native tool schemas, but it does **not** pass an API `system` argument to Anthropic. The `o3-` path likewise sends the task as `user` with native function schemas and no application system role. Thus the default Agent's effective project instructions are the task text plus the tool descriptions/schema; no distinct runtime system-prompt string is supplied on those paths.

### 3.1 Manual-tool fallback system message

Only the fallback for models without native tool calling constructs `system_message = "You are a coding agent.\n\n" + get_tooluse_prompt()`. `get_tooluse_prompt()` reads the current source files in `tools/` and embeds them in a system message; it is dynamically assembled and changes when the tools change. The actual protocol excerpt is:

```text
You are a coding agent.

Use the available tools in this format when a provider requires manual tool-call parsing:
<tool_use>
{'tool_name': ..., 'tool_input': ...}
</tool_use>
```

This `<tool_use>` protocol is for providers without native tool calling. Claude/Bedrock and `o3-` use native tool calls; their schemas are loaded from `tools/` at runtime.

### 3.2 Tool schemas

```json
{
  "name": "bash",
  "parameters": {
    "type": "object",
    "properties": {
      "command": {"type": "string", "description": "The bash command to run."}
    },
    "required": ["command"]
  }
}
```

The tool description further says the command need not be XML escaped, recommends bounded output, and requests long-lived processes be backgrounded.

```json
{
  "name": "editor",
  "parameters": {
    "type": "object",
    "properties": {
      "command": {"type": "string", "enum": ["view", "create", "edit"]},
      "path": {"type": "string", "description": "Absolute path to file or directory"},
      "file_text": {"type": "string", "description": "Whole-file contents for create/edit"}
    },
    "required": ["command", "path"]
  }
}
```

Behavioral details in `tools/edit.py`: `view` prints a full file with line numbers or lists a directory; `create` requires a new path; `edit` overwrites the entire file. Both writing actions functionally require `file_text`, although the JSON schema only lists `command` and `path` as required.

## 4. Message and handoff protocol

The internal coding-agent conversation stores task messages, assistant responses, tool calls and `ToolResult`s. Provider adapters map these to provider wire formats:

1. Claude: task is a `user` text message; model returns an assistant message with native `tool_use` blocks; `llm_withtools.py` executes the tool and sends a `user` `tool_result` block keyed by `tool_use_id`.
2. OpenAI-compatible native functions: task is a `user` message; the assistant returns a function call; the adapter follows with `function_call_output` keyed by call ID.
3. Manual-tool fallback: the assistant emits the `<tool_use>` text protocol; the wrapper executes it and appends a `user` message containing `Tool Used`, `Tool Input`, and `Tool Result`.

Each provider loop continues until no tool call remains or an exception occurs. In task mode, `coding_agent.py` saves a diff against `base_commit` as `model_patch.diff`; in self-improve mode, the separate benchmark harness applies the parent chain and candidate patch to coding-agent files in each benchmark container.

Full provider conversion and role mapping are in [llm_withtools.py](https://github.com/jennyzzt/dgm/blob/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/llm_withtools.py); full bash/editor descriptions and implementations are in [tools/bash.py](https://github.com/jennyzzt/dgm/blob/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/tools/bash.py) and [tools/edit.py](https://github.com/jennyzzt/dgm/blob/a565fd2d1dca504ef5104a7cc0f3bdc4ab9b4fd2/tools/edit.py).
