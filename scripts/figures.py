"""Figures for npv.py. Palette: validated default categorical slots for models (fixed assignment, never
cycled) and the single-hue blue ramp for the ordered prompt levels; thin marks, recessive grid, legend +
direct labels, text in ink tokens. Rendered with matplotlib to PNG (200 dpi) for the report.
"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e5e1"
MODEL_COLOR = {"gpt_luna": "#2a78d6", "gemini_flash": "#eb6834", "deepseek_flash": "#1baf7a", "qwen_plus": "#eda100",
               "gpt_terra": "#6250d6"}   # fixed categorical assignment (slots 1-5); never re-assigned by rank
MODEL_LABEL = {"gpt_luna": "GPT-5.6 Luna", "gemini_flash": "Gemini 3.8 Flash", "deepseek_flash": "DeepSeek V4.1 Flash",
               "qwen_plus": "Qwen3.7-Plus", "gpt_terra": "GPT-5.6 Terra"}
LEVEL_COLOR = {"L0_en": "#86b6ef", "L0_en_rep": "#86b6ef", "L1_en_cn": "#2a78d6", "L2_zh": "#104281"}  # ordinal ramp 250/450/650
LEVEL_STYLE = {"L0_en": "-", "L0_en_rep": "--", "L1_en_cn": "-", "L2_zh": "-"}
LEVEL_SHORT = {"L0_en": "L0 EN", "L0_en_rep": "L0 EN replicate (null)", "L1_en_cn": "L1 EN + CN context", "L2_zh": "L2 ZH"}
LEVEL_TICK = {"L0_en": "L0\nEnglish", "L0_en_rep": "L0 replicate\n(null baseline)", "L1_en_cn": "L1 English\n+ CN context", "L2_zh": "L2\nChinese"}
ORDER = ["L0_en_rep", "L1_en_cn", "L2_zh"]
TASK_LABEL = {"product": "Product task (high cultural load)", "science": "Science task (low cultural load)"}

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"], "font.size": 9.5, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.titlecolor": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "legend.frameon": False, "figure.facecolor": "white"})


def _get(rows, **f):
    return [r for r in rows if all(r.get(k) == v for k, v in f.items())]


def fig_divergence(out, comp_rows, tasks, models, key="D", ylabel="Divergence from L0 English  (1 − Morisita–Horn)", name="fig1_divergence.png"):
    fig, axes = plt.subplots(1, len(tasks), figsize=(4.6 * len(tasks), 3.9), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, task in zip(axes, tasks):
        labels = []
        for j, mk in enumerate(models):
            xs, ys, lo, hi = [], [], [], []
            for i, L in enumerate(ORDER):
                r = _get(comp_rows, task=task, model=mk, level=L)
                if not r: continue
                r = r[0]; xs.append(i + (j - (len(models) - 1) / 2) * 0.08); ys.append(float(r[key]))
                lo.append(max(0.0, float(r[key]) - float(r[f"{key}_lo"]))); hi.append(max(0.0, float(r[f"{key}_hi"]) - float(r[key])))   # percentile CI can sit on one side of a boundary estimate (e.g. D = 1)
            c = MODEL_COLOR.get(mk, MUTED)
            ax.errorbar(xs, ys, yerr=[lo, hi], color=c, lw=2, marker="o", ms=6, capsize=3, label=MODEL_LABEL.get(mk, mk))
            if xs: labels.append([xs[-1], ys[-1], ys[-1], MODEL_LABEL.get(mk, mk)])
        # direct labels at the last point, pushed apart vertically so they never overlap
        if labels:
            span = max(abs(l[1]) for l in labels) or 1.0; gap = 0.045 * span
            labels.sort(key=lambda l: l[1])
            for a, b in zip(labels, labels[1:]):
                if b[2] - a[2] < gap: b[2] = a[2] + gap
            for x, y, yl, label in labels:
                ax.annotate(label, (x, yl), xytext=(6, 0), textcoords="offset points", color=INK2, fontsize=8, va="center")
        ax.set_xticks(range(len(ORDER))); ax.set_xticklabels([LEVEL_TICK[L] for L in ORDER], fontsize=8)
        ax.set_xlim(-0.4, len(ORDER) - 0.4 + 0.9); ax.set_title(TASK_LABEL.get(task, task), fontsize=10, loc="left")
        ax.axhline(0, color=GRID, lw=0.8)
    axes[0].set_ylabel(ylabel, fontsize=9)
    axes[0].legend(loc="lower right" if key == "D" else "upper left", fontsize=8)
    fig.suptitle("Prompt level ordered by how much Chinese context it keys; error bars = bootstrap 95% CI", fontsize=9, color=INK2, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(out / name, dpi=200); plt.close(fig)


def fig_richness(out, cells_rows, tasks, models, value_label="Valuable breadth N̂_V [assumption-free bounds]"):
    fig, axes = plt.subplots(2, len(tasks), figsize=(4.6 * len(tasks), 6.6), sharex=True)
    axes = np.atleast_2d(axes)
    levels = ["L0_en", "L0_en_rep", "L1_en_cn", "L2_zh"]
    for col, task in enumerate(tasks):
        for j, mk in enumerate(models):
            c = MODEL_COLOR.get(mk, MUTED); off = (j - (len(models) - 1) / 2) * 0.1
            rows = [(_get(cells_rows, task=task, model=mk, level=L) or [None])[0] for L in levels]
            xs = [i + off for i, r in enumerate(rows) if r]
            axes[0, col].plot(xs, [float(r["N_hat"]) for r in rows if r], color=c, lw=2, marker="o", ms=6, label=MODEL_LABEL.get(mk, mk))
            axes[0, col].scatter(xs, [float(r["S_obs"]) for r in rows if r], color=c, marker="_", s=120, lw=1.5)
            nv = [float(r["N_V_hat"]) for r in rows if r]; lo = [max(0.0, float(r["N_V_hat"]) - float(r["N_V_lo"])) for r in rows if r]; hi = [max(0.0, float(r["N_V_hi"]) - float(r["N_V_hat"])) for r in rows if r]
            axes[1, col].errorbar(xs, nv, yerr=[lo, hi], color=c, lw=2, marker="o", ms=6, capsize=3, label=MODEL_LABEL.get(mk, mk))
        axes[0, col].set_title(TASK_LABEL.get(task, task), fontsize=10, loc="left")
        axes[1, col].set_xticks(range(len(levels))); axes[1, col].set_xticklabels([LEVEL_TICK[L] for L in levels], fontsize=8)
    axes[0, 0].set_ylabel("Richness: Chao1 N̂ (dot),\nS_obs (dash)"); axes[1, 0].set_ylabel(value_label, fontsize=8)
    axes[0, 0].legend(fontsize=8, loc="upper left")
    fig.tight_layout(); fig.savefig(out / "fig2_richness.png", dpi=200); plt.close(fig)


def fig_discovery(out, curves, tasks, models):
    fig, axes = plt.subplots(len(tasks), len(models), figsize=(3.6 * len(models), 3.0 * len(tasks)), sharey="row", squeeze=False)
    for i, task in enumerate(tasks):
        for j, mk in enumerate(models):
            ax = axes[i, j]
            for L in ["L0_en", "L0_en_rep", "L1_en_cn", "L2_zh"]:
                y = curves.get((task, mk, L))
                if y: ax.plot(range(1, len(y) + 1), y, color=LEVEL_COLOR[L], ls=LEVEL_STYLE[L], lw=2, label=LEVEL_SHORT[L])
            if i == 0: ax.set_title(MODEL_LABEL.get(mk, mk), fontsize=10, loc="left")
            if j == 0: ax.set_ylabel(f"{task}: distinct ideas E[S_m]")
            if i == len(tasks) - 1: ax.set_xlabel("samples drawn (m)")
    axes[0, 0].legend(fontsize=7, loc="upper left")
    fig.suptitle("Idea-discovery (rarefaction) curves per cell", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(out / "fig3_discovery_curves.png", dpi=200); plt.close(fig)


def fig_value_landscape(out, ranks, tasks, models, value_title="blue = valuable (z=1), gray = not"):
    levels = ["L0_en", "L1_en_cn", "L2_zh"]
    combos = [(t, m) for t in tasks for m in models]
    fig, axes = plt.subplots(len(combos), len(levels), figsize=(3.4 * len(levels), 1.9 * len(combos)), sharey="row", squeeze=False)
    for i, (task, mk) in enumerate(combos):
        for j, L in enumerate(levels):
            ax = axes[i, j]; rk = ranks.get((task, mk, L), [])
            xs = range(len(rk))
            ax.bar(xs, [p for p, _, _ in rk], color=[("#2a78d6" if (v or 0) >= 0.5 else "#c3c2b7") for _, v, _ in rk], width=0.8)
            for x, (p, v, shared) in enumerate(rk):
                if not shared and L != "L0_en": ax.plot(x, p + 0.01, marker="v", color=INK2, ms=3, lw=0)
            if i == 0: ax.set_title(LEVEL_SHORT[L], fontsize=9, loc="left")
            if j == 0: ax.set_ylabel(f"{task}\n{MODEL_LABEL.get(mk, mk)}\nπ̂", fontsize=7)
            ax.set_xticks([]); ax.tick_params(axis="y", labelsize=7)
    fig.suptitle(f"Rank–probability view of each cell's ideas: {value_title}; ▾ = idea absent from L0 English", fontsize=9, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(out / "fig4_value_landscape.png", dpi=200); plt.close(fig)


def fig_semantic_map(out, maps, tasks, models, value_title):
    """Semantic map of each task's pooled idea space (2-D PCA of the mpnet representatives): one row per model,
    one column per prompt level. Every idea of the task is a faint dot; the cell's ideas are circles with area ∝ π̂,
    filled when valuable, hollow when the value filter removes them — the before/after value landscape in one view."""
    levels = ["L0_en", "L1_en_cn", "L2_zh"]
    for task in tasks:
        mp = maps.get(task)
        if not mp: continue
        ks, XY, z = mp["keys"], mp["coords"], mp["z"]; idx = {k: j for j, k in enumerate(ks)}
        fig, axes = plt.subplots(len(models), len(levels), figsize=(3.6 * len(levels), 3.3 * len(models)), sharex=True, sharey=True, squeeze=False)
        for i, mk in enumerate(models):
            for j, L in enumerate(levels):
                ax = axes[i, j]; pis = mp["cells"].get((mk, L), {})
                ax.scatter(XY[:, 0], XY[:, 1], s=4, color="#d9d8d3", lw=0, zorder=1)
                from matplotlib.colors import to_rgba
                for k, p in pis.items():
                    x, y = XY[idx[k]]; zv = float(z.get(k, 0) or 0); c = LEVEL_COLOR[L]
                    ax.scatter([x], [y], s=20 + 1500 * p, facecolor=to_rgba(c, min(1.0, max(0.0, zv))), edgecolor=c, lw=1.0, zorder=3 if zv >= 0.5 else 2)
                if i == 0: ax.set_title(LEVEL_SHORT[L], fontsize=9, loc="left")
                if j == 0: ax.set_ylabel(MODEL_LABEL.get(mk, mk), fontsize=8)
                ax.set_xticks([]); ax.set_yticks([])
                ax.text(0.98, 0.03, f"{len(pis)} idea{'s' if len(pis) != 1 else ''}", transform=ax.transAxes, ha="right", va="bottom", fontsize=7, color=INK2)
        fig.suptitle(f"{TASK_LABEL.get(task, task)}: pooled idea space (2-D PCA of idea embeddings)\ncircle area ∝ π̂ in the cell; {value_title}",
                     fontsize=8, x=0.01, ha="left")
        fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(out / f"fig5_semantic_map_{task}.png", dpi=200); plt.close(fig)


def make_figures(out, cells_rows, comp_rows, extra, design, args):
    figdir = out / "figures"; figdir.mkdir(exist_ok=True)
    tasks = list(design["tasks"]); models = sorted({r["model"] for r in cells_rows}, key=lambda m: list(MODEL_COLOR).index(m) if m in MODEL_COLOR else 99)
    fig_divergence(figdir, comp_rows, tasks, models)
    fig_divergence(figdir, comp_rows, tasks, models, key="gain", ylabel="New ideas the batch adds to L0 English\n(expected count)", name="fig1b_accumulation_gain.png")
    mode = getattr(args, "value_mode", "calibrated")
    vlabel = {"calibrated": "Valuable breadth N̂_V [bounds]\n(pre-registered isotonic calibration)",
              "raw": "Valuable breadth N̂_V [bounds]\n(uncorrected judge)",
              "prob": "Expected valuable breadth N̂_V [bounds]\n(z = P(valuable | judge))"}[mode]
    vtitle = {"calibrated": "blue = valuable (calibrated score ≥ 4.0), gray = not",
              "raw": "blue = valuable (raw judge score ≥ 4.0), gray = not",
              "prob": "blue = P(valuable | judge) ≥ 0.5, gray = below"}[mode]
    fig_richness(figdir, cells_rows, tasks, models, vlabel)
    fig_discovery(figdir, extra["curves"], tasks, models)
    fig_value_landscape(figdir, extra["ranks"], tasks, models, vtitle)
    mtitle = {"calibrated": "filled = valuable (calibrated score ≥ 4.0), hollow = removed by the value filter",
              "raw": "filled = valuable (raw judge ≥ 4.0), hollow = removed by the value filter",
              "prob": "fill opacity = P(valuable | judge) (hollow = unlikely to survive the value filter)"}[mode]
    fig_semantic_map(figdir, extra.get("maps", {}), tasks, models, mtitle)
