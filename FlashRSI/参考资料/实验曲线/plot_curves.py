"""Render the 96 source-benchmark trajectories published by FlashRSI."""

import argparse
import json
from dataclasses import dataclass, field
from math import ceil, floor, isfinite
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, StrMethodFormatter


HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "code" / "docs" / "public" / "experiment-data"
BENCHMARKS = {
    "searchqa": ("SearchQA", "Official hard score", 400, 200),
    "hotpotqa": ("HotpotQA", "Exact match", 150, 300),
    "appworld": ("AppWorld", "Mean task reward", 90, 57),
    "terminalbench": ("Terminal-Bench", "Mean task reward", 20, 15),
}
METHODS = (
    "ace", "adas", "ahe", "darwinx", "evoharness", "evoprompt",
    "gepa", "meta_harness", "modular_rsi", "opro", "rrsi", "skillopt",
)
AGENTS = ("miniagent", "claude_code")
COLORS = {"miniagent": "#006f76", "claude_code": "#a54425"}
INK = "#14283b"
MUTED = "#42566a"
PAPER = "#f5f7fa"
PHASES = {
    "ace": ("Dev checkpoints", ("validation",)),
    "adas": ("Dev archive", ("seed", "candidate")),
    "ahe": ("Train repairs", ("baseline", "baseline-reused", "candidate", "candidate-reused")),
    "gepa": ("Full dev", ("baseline", "candidate_dev")),
    "meta_harness": ("Train trials", ("baseline-train", "candidate-train")),
    "modular_rsi": ("Contrast", ("contrast",)),
    "opro": ("Train prompts", ("baseline", "candidate")),
    "rrsi": ("Train rescores", ("baseline", "candidate")),
}


@dataclass
class Panel:
    title: str
    unit: str
    style: str = "line"
    points: list = field(default_factory=list)
    selected: list = field(default_factory=list)
    detail: list = field(default_factory=list)
    state: list = field(default_factory=list)


def experiment_path(data, benchmark, method):
    if method == "skillopt" and benchmark in {"searchqa", "hotpotqa"}:
        return data / f"skillopt-{benchmark}.json"
    return data / benchmark / f"{method}.json"


def points_from_evaluations(agent, title, stages, unit="Eval record", style="line",
                            expected_tasks=None, mark_selected=True):
    rows = [row for row in agent["evaluations"] if row["stage"] in stages]
    tasks = sorted({row["tasks"] for row in rows})
    if tasks:
        title = f"{title} · {'/'.join(map(str, tasks))} tasks"
    panel = Panel(title, unit, style)
    for x, row in enumerate(rows, start=1):
        score = row["score"]
        if score is None:
            panel.points.append((x, float("nan")))
            continue
        if expected_tasks is not None and row["tasks"] != expected_tasks:
            panel.detail.append((x, score, str(row["tasks"])))
            panel.points.append((x, float("nan")))
            continue
        panel.points.append((x, score))
        if mark_selected and is_selected(agent, row):
            panel.selected.append((x, score))
    return panel


def is_selected(agent, row):
    selected = agent.get("selectedId")
    return bool(selected and (row.get("id") or "").startswith(selected))


def select_dev(agent, title="Dev selection", **kwargs):
    stages = {
        row["stage"] for row in agent["evaluations"]
        if row["stage"].startswith("selection-dev")
    }
    return points_from_evaluations(agent, title, stages, **kwargs)


def darwin_panels(agent, benchmark, n_dev):
    data = agent.get("evolution", agent.get("method"))
    archive = data.get("finalSelection", data.get("dev"))
    title = "Frozen archive dev" if benchmark == "searchqa" else "Dev archive"
    dev = Panel(f"{title} · {n_dev}", "Archive entry", "dots")
    for x, row in enumerate(archive, start=1):
        if row.get("score") is not None:
            dev.points.append((x, row["score"]))
            if row["selected"]:
                dev.selected.append((x, row["score"]))
    screen = points_from_evaluations(
        agent, "Candidate screen", {"screen_candidate"}, "Screen record", "dots",
        mark_selected=False,
    )
    return [screen, dev]


def online_panel(agent):
    panel = points_from_evaluations(
        agent, "Online train batches", {"train"}, "Online batch", mark_selected=False,
    )
    rows = [row for row in agent["evaluations"] if row["stage"] == "train"]
    total = sum(row["tasks"] for row in rows)
    panel.title = f"Online train batches · {total} tasks total"
    running_score = 0
    evaluated = 0
    for x, row in enumerate(rows, start=1):
        running_score += row["score"] * row["tasks"]
        evaluated += row["tasks"]
        panel.state.append((x, running_score / evaluated))
    if rows[-1]["tasks"] != rows[0]["tasks"]:
        panel.detail.append((len(rows), rows[-1]["score"], f'{rows[-1]["tasks"]} tasks'))
    return panel


def evoprompt_panel(agent, n_dev):
    data = agent.get("evolution", agent.get("method"))
    panel = Panel(f"Dev population · {n_dev} tasks", "Recorded generation", "dots")
    for generation in data["generations"]:
        x = generation["step"]
        if "slots" in generation:
            trials = [slot["trial"] for slot in generation["slots"]]
            population = [slot["survivor"] for slot in generation["slots"]]
        else:
            trials = generation["proposals"]
            population = generation["population"]
        panel.points.extend((x, trial["score"]) for trial in trials)
        panel.state.append((x, max(member["score"] for member in population)))
    return panel


def rrsi_panel(agent, n_train):
    data = agent.get("evolution", agent.get("method"))
    rounds = data.get("contexts", data.get("rounds"))
    panel = Panel(f"Incumbent · train {n_train}", "Recorded round", "dots")
    panel.state = [(row["step"], row["score"]) for row in rounds]
    return panel


def skillopt_panel(agent, n_dev):
    decisions = agent.get("decisions")
    if decisions is None:
        decisions = agent["evolution"]["entries"]
    panel = Panel(f"Dev decisions · {n_dev} tasks", "Recorded decision", "dots")
    first = decisions[0].get("parentScore", decisions[0].get("baseline_score"))
    if first is None:
        first = agent["initialDev"]
    panel.state.append((0, first))
    for row in decisions:
        number, score = row["number"], row.get("score")
        panel.points.append((number, score if score is not None else float("nan")))
        if row["accepted"]:
            assert score is not None
            first = score
        if "bestScore" in row:
            assert first == row["bestScore"]
        panel.state.append((number, first))
        if is_selected(agent, row) and score is not None:
            panel.selected.append((number, score))
    return panel


def build_panels(agent, benchmark, method):
    _, _, n_train, n_dev = BENCHMARKS[benchmark]
    if method == "darwinx":
        return darwin_panels(agent, benchmark, n_dev)
    if method == "evoharness":
        return [online_panel(agent)]
    if method == "evoprompt":
        return [evoprompt_panel(agent, n_dev)]
    if method == "skillopt":
        return [skillopt_panel(agent, n_dev)]

    title, stages = PHASES[method]
    unit = "Contrast record" if method == "modular_rsi" else "Eval record"
    style = "dots" if method in {"modular_rsi", "rrsi"} else "line"
    expected = n_dev if method == "adas" else None
    panel = points_from_evaluations(
        agent, title, stages, unit, style, expected,
        mark_selected=method not in {"modular_rsi", "rrsi"},
    )
    if method == "modular_rsi" and benchmark in {"appworld", "hotpotqa"}:
        for x, row in enumerate(
            (row for row in agent["evaluations"] if row["stage"] == "contrast"), start=1
        ):
            if row["tasks"] != 40:
                panel.detail.append((x, row["score"], str(row["tasks"])))
    if method in {"ahe", "meta_harness", "modular_rsi", "opro"}:
        selection = select_dev(agent, unit="Selection record", style="dots")
        if selection.points:
            return [panel, selection]
    if method == "gepa" and benchmark == "terminalbench":
        screen = points_from_evaluations(
            agent, "Candidate screen", {"candidate_minibatch"}, "Screen record", "dots",
            mark_selected=False,
        )
        return [screen, panel]
    if method == "rrsi":
        return [panel, rrsi_panel(agent, n_train)]
    return [panel]


def y_limits(panels):
    ys = [
        y for panel in panels for _, y in panel.points + panel.state
        if isfinite(y)
    ]
    ys.extend(y for panel in panels for _, y, _ in panel.detail)
    assert ys and all(0 <= y <= 1 for y in ys)
    low = max(0, floor((min(ys) - 0.015) * 10) / 10)
    high = min(1, ceil((max(ys) + 0.015) * 10) / 10)
    return max(-0.025, low - 0.015), min(1.025, high + 0.015)


def draw_panel(ax, panel, color, ylim, show_y):
    ax.set_facecolor("#ffffff")
    ax.set_title(panel.title, fontsize=9.5, loc="left", color=INK, pad=7)
    ax.set_xlabel(panel.unit, fontsize=8.5, color=MUTED, labelpad=2)
    ax.set_ylim(*ylim)
    ax.grid(axis="y", color="#dbe4ed", linewidth=0.7)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("bottom", "left"):
        ax.spines[side].set_color("#b4c3d1")
    ax.tick_params(axis="both", length=0, labelsize=8.5, pad=3, labelcolor=MUTED)
    ax.tick_params(axis="y", labelleft=show_y)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4, min_n_ticks=3))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:g}"))

    if panel.points:
        xs, ys = zip(*panel.points)
        ax.plot(xs, ys, color=color, lw=1.15, linestyle="-" if panel.style == "line" else "",
                marker="o", ms=3.8, alpha=0.82, markeredgewidth=0,
                zorder=3)
    if panel.state:
        xs, ys = zip(*panel.state)
        step = panel.unit in {"Recorded decision", "Recorded round"}
        ax.plot(xs, ys, color=INK, lw=1.9, linestyle="-",
                drawstyle="steps-post" if step else "default",
                marker="o" if panel.unit in {"Recorded generation", "Recorded round"} else None,
                ms=3.1, zorder=2.5)
    for x, y, label in panel.detail:
        ax.scatter(x, y, marker="x", s=27, linewidth=1.4, color=INK, zorder=4)
        if not panel.unit.startswith("Contrast"):
            ax.annotate(label, (x, y), xytext=(4, 4), textcoords="offset points",
                        fontsize=7.5, color=INK)
    if panel.selected:
        xs, ys = zip(*panel.selected)
        ax.scatter(xs, ys, marker="D", s=35, facecolors="white", edgecolors=INK,
                   linewidths=1.25, zorder=5)
    all_xs = [x for x, _ in panel.points + panel.state]
    if min(all_xs) == max(all_xs):
        ax.set_xlim(all_xs[0] - 0.45, all_xs[0] + 0.45)
        ax.set_xticks([all_xs[0]])
    else:
        low, high = min(all_xs), max(all_xs)
        intervals = min(4, high - low)
        ax.set_xticks([round(low + i * (high - low) / intervals)
                       for i in range(intervals + 1)])
        ax.margins(x=0.07)


def render(data, output, benchmark):
    name, score_name, _, _ = BENCHMARKS[benchmark]
    fig = plt.figure(figsize=(19.5, 15.4), facecolor=PAPER, dpi=165)
    grid = fig.add_gridspec(6, 4, left=0.050, right=0.975, bottom=0.080, top=0.883,
                           hspace=0.61, wspace=0.26)
    fig.text(0.051, 0.962, name, fontsize=28, fontweight="bold", color=INK)
    fig.text(0.052, 0.925,
             f"FlashRSI optimization history   /   {score_name}   /   12 methods × 2 target harnesses",
             fontsize=13, color=MUTED)
    for index, method in enumerate(METHODS):
        path = experiment_path(data, benchmark, method)
        experiment = json.loads(path.read_text(encoding="utf-8"))
        assert tuple(experiment["agents"]) == AGENTS
        method_panels = [
            build_panels(experiment["agents"][agent], benchmark, method)
            for agent in AGENTS
        ]
        assert all(p.points or p.state for panels in method_panels for p in panels)
        ylim = y_limits([panel for panels in method_panels for panel in panels])
        for j, (key, panels) in enumerate(zip(AGENTS, method_panels)):
            cell = grid[index // 2, (index % 2) * 2 + j]
            position = cell.get_position(fig)
            role = experiment["agents"][key]["label"]
            color = COLORS[key]
            fig.text(position.x0, position.y1 + 0.021,
                     f"{experiment['algorithm']}  /  {role}", fontsize=12.7,
                     color=color, fontweight="bold")
            outer = cell.subgridspec(1, len(panels), wspace=0.19)
            for k, panel in enumerate(panels):
                draw_panel(fig.add_subplot(outer[0, k]), panel, color, ylim, k == 0)
        print(f"{benchmark:13s} {method:13s} " + " | ".join(
            " + ".join(
                f"{p.title}: {sum(isfinite(y) for _, y in p.points)} scores/"
                f"{len(p.detail)} other-denominator marks/{len(p.state)} state"
                for p in panels
            )
            for panels in method_panels
        ))

    fig.text(0.052, 0.037,
             "● Observed score     ◇ Selected snapshot when matched     × Different task count"
             "     ▬ Recorded state or derived summary",
             fontsize=10.5, color=INK)
    fig.text(0.052, 0.018,
             "Scales are shared within a method and may differ across methods. "
             "Evaluation indices use the published order within each panel. "
             "Train, dev, screening and archive points have different meanings.",
             fontsize=9.6, color=MUTED)
    fig.savefig(output / f"{benchmark}.png", facecolor=PAPER)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for benchmark in BENCHMARKS:
        render(args.data, args.output, benchmark)


if __name__ == "__main__":
    main()
