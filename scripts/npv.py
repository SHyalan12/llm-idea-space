#!/usr/bin/env python3
"""Step 5: N–P–V analysis for one phase (pre-registered tests, bootstrap uncertainty, tables, figures).

Inputs (data/processed/): <phase>_<task>_members.csv (sample -> idea, both granularities),
<phase>_<task>_emb.npy (row-aligned with members.csv), <phase>_ideas.jsonl (format flags),
<phase>_values_<rep>.jsonl (judge scores), data/raw/<phase>_samples.jsonl (finish_reason),
optional results/<phase>/value_calibration.json (judge -> human mapping from the gold subset).

Outputs (results/<phase>[_<tag>]/): cells.csv, comparisons.csv, ideas_<task>.csv, summary.md, figures/.

  python3 scripts/npv.py --phase pilot
  python3 scripts/npv.py --phase main --granularity strict          # robustness: strict idea definition
  python3 scripts/npv.py --phase main --exclude-flagged               # robustness: drop truncated / malformed
  python3 scripts/npv.py --phase main --merge-cosine 0.85             # robustness: lower-bound richness
  python3 scripts/npv.py --phase main --value-rep orig                # secondary value pass (original text)
"""
import argparse, csv, json, math, collections, itertools, warnings
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from common import ROOT, PROCESSED, RAW, load_design, load_models, read_jsonl

LEVELS = ["L0_en", "L0_en_rep", "L1_en_cn", "L2_zh"]
COMP = ["L0_en_rep", "L1_en_cn", "L2_zh"]        # each compared with L0_en
LEVEL_LABEL = {"L0_en": "L0 English", "L0_en_rep": "L0 replicate (null)", "L1_en_cn": "L1 English + CN context",
               "L2_zh": "L2 Chinese"}

# ---------------------------------------------------------------- estimators (Chao 1984 / Good 1953)
def richness_block(counts):
    xs = list(counts.values()); n = sum(xs); S = len(xs)
    f1 = sum(1 for x in xs if x == 1); f2 = sum(1 for x in xs if x == 2)
    N = S + f1 * (f1 - 1) / (2 * (f2 + 1))                # bias-corrected Chao1
    C = 1 - f1 / n if n else float("nan")
    M0 = f1 / n if n else float("nan"); f0 = N - S
    pi0 = M0 / f0 if f0 > 0 else float("nan")
    return {"n": n, "S_obs": S, "f1": f1, "f2": f2, "N_hat": N, "C_hat": C, "M0": M0, "f0": f0, "pi0_bar": pi0}


def pi_hat(counts):
    n = sum(counts.values()); C = 1 - sum(1 for x in counts.values() if x == 1) / n
    return {k: C * x / n for k, x in counts.items()}


def rel(counts):
    n = sum(counts.values()); return {k: x / n for k, x in counts.items()}


def morisita_horn(a, b):
    pa, pb = rel(a), rel(b); keys = set(pa) | set(pb)
    num = 2 * sum(pa.get(k, 0) * pb.get(k, 0) for k in keys)
    den = sum(v * v for v in pa.values()) + sum(v * v for v in pb.values())
    return num / den if den else float("nan")


def jaccard(a, b):
    A, B = set(a), set(b); return len(A & B) / len(A | B) if A | B else float("nan")


def rank_corr(a, b, min_shared=5):
    shared = sorted(set(a) & set(b))
    if len(shared) < min_shared: return float("nan"), len(shared)
    pa, pb = pi_hat(a), pi_hat(b)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")                  # constant input -> nan, silently
        r, _ = spearmanr([pa[k] for k in shared], [pb[k] for k in shared])
    return float(r), len(shared)


def _logC(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def rarefaction(counts, m):
    """Expected number of distinct ideas in m draws without replacement from the cell's samples."""
    n = sum(counts.values()); S = len(counts)
    if m >= n: return float(S)
    return S - sum(math.exp(_logC(n - x, m) - _logC(n, m)) if n - x >= m else 0.0 for x in counts.values())


def extrapolation(counts, n_target):
    """E[K_n] over the observed ideas with their coverage-adjusted probabilities (unseen ideas cannot be placed)."""
    return sum(1 - (1 - p) ** n_target for p in pi_hat(counts).values())


def accumulation_gain(base, add, m):
    """Expected NEW ideas (not in base) when m draws without replacement are taken from `add` and appended to all of base."""
    n = sum(add.values())
    if m > n: m = n
    return sum((1 - (math.exp(_logC(n - x, m) - _logC(n, m)) if n - x >= m else 0.0))
               for k, x in add.items() if k not in base)


def union(a, b):
    c = collections.Counter(a); c.update(b); return c


def assemblage(counts, tag):
    """Bootstrap assemblage of Chao et al. (2013, 2014; as in iNEXT): the observed ideas with coverage-adjusted
    probabilities p_i = (x_i/n)(1 − λ(1 − x_i/n)^n), λ set so that Σp_i = Ĉ (Chao–Jost coverage), plus ⌈f̂0⌉
    unseen ideas sharing the missing mass 1 − Ĉ. Drawing n samples from it reproduces the richness of the
    original cell in expectation; resampling the samples themselves drops ~37% of the singletons in every
    replicate, which deflates richness-type statistics and inflates divergences. Unseen ideas are labelled per
    cell (never shared across cells). Returns (keys, probabilities)."""
    n = sum(counts.values()); rb = richness_block(counts); f1, f2 = rb["f1"], rb["f2"]
    if f2 > 0: C = 1 - (f1 / n) * ((n - 1) * f1 / ((n - 1) * f1 + 2 * f2))
    elif f1 > 0: C = 1 - (f1 / n) * ((n - 1) * (f1 - 1) / ((n - 1) * (f1 - 1) + 2))
    else: C = 1.0
    denom = sum((x / n) * (1 - x / n) ** n for x in counts.values())
    lam = (1 - C) / denom if denom > 0 else 0.0
    keys = list(counts); probs = [(counts[k] / n) * (1 - lam * (1 - counts[k] / n) ** n) for k in keys]
    f0 = int(math.ceil(rb["f0"])) if C < 1 else 0
    if f0 > 0:
        keys += [f"__unseen__{tag}__{j}" for j in range(f0)]; probs += [(1 - C) / f0] * f0
    probs = np.array(probs, float); probs = np.clip(probs, 0, None); probs /= probs.sum()
    return keys, probs


# ---------------------------------------------------------------- value block (value is a filter)
def value_block(counts, z, pis):
    rb = richness_block(counts)
    obs = list(counts)
    SV = sum(z.get(k, 0) for k in obs)
    QV = sum(z.get(k, 0) * pis[k] for k in obs)
    singles = [k for k, x in counts.items() if x == 1]
    phi = sum(z.get(k, 0) for k in singles) / len(singles) if singles else float("nan")
    NV = SV + rb["f0"] * phi if singles else float(SV)
    return {"S_V_obs": SV, "Q_V": QV, "phi_V": phi, "N_V_hat": NV, "N_V_lo": SV, "N_V_hi": SV + rb["f0"],
            "valuable_share_obs": SV / rb["S_obs"] if rb["S_obs"] else float("nan")}


def dispersion(E_rep, keys):
    """Mean pairwise cosine distance among idea representatives (within-region spread)."""
    ks = [k for k in keys if k in E_rep]
    if len(ks) < 2: return float("nan")
    M = np.stack([E_rep[k] for k in ks]); S = M @ M.T
    iu = np.triu_indices(len(ks), 1); return float(np.mean(1 - S[iu]))


def between_distance(E_rep, keys_a, keys_b):
    """Mean cosine distance between every idea of cell a and every idea of cell b (between-region distance)."""
    ka = [k for k in keys_a if k in E_rep]; kb = [k for k in keys_b if k in E_rep]
    if not ka or not kb: return float("nan")
    A = np.stack([E_rep[k] for k in ka]); B = np.stack([E_rep[k] for k in kb]); return float(np.mean(1 - A @ B.T))


def centroid_shift(E_rep, counts_a, counts_b):
    """Cosine distance between the π̂-weighted centroids of two cells (where the probability mass sits)."""
    def cen(c):
        p = pi_hat(c); ks = [k for k in c if k in E_rep]
        if not ks: return None
        v = sum(p[k] * E_rep[k] for k in ks); return v / (np.linalg.norm(v) or 1)
    a, b = cen(counts_a), cen(counts_b)
    return float(1 - a @ b) if a is not None and b is not None else float("nan")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True)
    ap.add_argument("--granularity", default="standard", choices=["standard", "strict"])
    ap.add_argument("--value-rep", default="en", choices=["en", "orig"])
    ap.add_argument("--value-mode", default="calibrated", choices=["calibrated", "raw", "prob"],
                    help="calibrated: pre-registered isotonic judge->human map then z = 1[score >= threshold] (default); "
                         "raw: uncorrected judge score (pre-registered side-by-side); "
                         "prob: exploratory — z = P(human >= threshold | judge score) from the gold subset, used as an expected indicator")
    ap.add_argument("--exclude-flagged", action="store_true", help="drop truncated (finish_reason=length) and malformed samples")
    ap.add_argument("--max-rep", type=int, default=None, help="keep only samples with rep index <= this (e.g. 149 = first batch before the top-up)")
    ap.add_argument("--merge-cosine", type=float, default=None, help="C1 robustness: absorb each Chinese-origin idea into its nearest English-origin idea when representative cosine >= this (no chaining)")
    ap.add_argument("--bootstrap", type=int, default=1000)
    ap.add_argument("--ci", default="recentred", choices=["recentred", "percentile"],
                    help="recentred: percentile interval shifted onto the point estimate (default); percentile: raw replicate percentiles")
    ap.add_argument("--bootstrap-scheme", default="chao", choices=["chao", "naive"],
                    help="chao: draw n from each cell's estimated assemblage incl. unseen ideas (default); "
                         "naive: resample the cell's samples with replacement (as written in prereg v0.2; biased for richness-type statistics)")
    ap.add_argument("--seed", type=int, default=20260930)
    ap.add_argument("--tag", default=None, help="results sub-folder suffix (default derived from options)")
    ap.add_argument("--no-figures", action="store_true")
    args = ap.parse_args()

    design = load_design(); vcfg = design["value"]; thresh = vcfg["valuable_threshold"]
    tag = args.tag or "_".join(x for x in [args.granularity if args.granularity != "standard" else "",
                                             f"val-{args.value_rep}" if args.value_rep != "en" else "",
                                             args.value_mode if args.value_mode != "calibrated" else "",
                                             "naiveboot" if args.bootstrap_scheme == "naive" else "",
                                             "pctl" if args.ci == "percentile" else "",
                                             "noflag" if args.exclude_flagged else "",
                                             f"rep{args.max_rep}" if args.max_rep is not None else "",
                                             f"merge{args.merge_cosine}" if args.merge_cosine else ""] if x)
    out = ROOT / "results" / (args.phase + (f"_{tag}" if tag else "")); out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)

    # ---- flags & values
    ideas_meta = {r["sample_id"]: r for r in read_jsonl(PROCESSED / f"{args.phase}_ideas.jsonl") if r.get("status") == "ok"}
    finish = {r["job_id"]: r.get("finish_reason") for r in read_jsonl(RAW / f"{args.phase}_samples.jsonl") if r.get("status") == "ok"}
    vals = {r["sample_id"]: r for r in read_jsonl(PROCESSED / f"{args.phase}_values_{args.value_rep}.jsonl") if r.get("status") == "ok"}
    calib_path = ROOT / "results" / args.phase / "value_calibration.json"
    calib = json.load(open(calib_path)) if calib_path.exists() else None
    if args.value_mode == "raw": calib = None
    if args.value_mode == "prob" and not (calib and all("prob_x" in calib.get(t, {}) for t in design["tasks"])):
        raise SystemExit("--value-mode prob needs results/<phase>/value_calibration.json with prob_x/prob_y (run export_value_gold.py --evaluate)")

    def sample_score(sid):
        """Per-sample value on the human scale (calibrated), the raw judge scale (raw), or the raw judge scale
        to be turned into P(valuable) at idea level (prob)."""
        r = vals.get(sid)
        if not r: return None
        d1, d2 = r["dims"]; s = (r[d1] + r[d2]) / 2
        if calib and r["task"] in calib and args.value_mode == "calibrated":
            c = calib[r["task"]]
            if c["type"] == "linear": s = float(np.clip(c["a"] + c["b"] * s, 1, 5))
            elif c["type"] == "isotonic": s = float(np.interp(s, c["x"], c["y"]))   # clamps outside the fitted range
        return s

    def z_of(task, v):
        """Valuable indicator for an idea with (mean) value v: 0/1 at the threshold, or P(human >= threshold | judge = v)."""
        if args.value_mode == "prob":
            c = calib[task]; return float(np.interp(v, c["prob_x"], c["prob_y"]))
        return int(v >= thresh)

    cells_rows, comp_rows, summary = [], [], []
    extra = {"curves": {}, "ranks": {}}
    for task in design["tasks"]:
        mem = list(csv.DictReader(open(PROCESSED / f"{args.phase}_{task}_members.csv", encoding="utf-8")))
        E = np.load(PROCESSED / f"{args.phase}_{task}_emb.npy")
        assert len(mem) == len(E), "members.csv and embeddings are not aligned"
        col = f"idea_{args.granularity}"
        keep = []
        for i, m in enumerate(mem):
            sid = m["sample_id"]
            if args.exclude_flagged:
                meta = ideas_meta.get(sid, {})
                if finish.get(sid) == "length" or not meta.get("format_ok", True): continue
            if args.max_rep is not None and int(sid.rsplit("|", 1)[1]) > args.max_rep: continue
            keep.append(i)
        idea_of = {mem[i]["sample_id"]: mem[i][col] for i in keep}

        # representative embeddings (centroid of members, task-wide), optional cosine merge
        groups = collections.defaultdict(list)
        for i in keep: groups[mem[i][col]].append(i)
        E_rep = {k: (lambda v: v / np.linalg.norm(v))(E[idx].mean(axis=0)) for k, idx in groups.items()}
        if args.merge_cosine:
            # C1 robustness (prereg §14): the judge's cross-language recall is lower than its same-language recall, so
            # Chinese-origin ideas may be under-merged with English ones. Each Chinese-origin idea (majority of members
            # zh) is absorbed into its NEAREST English-origin idea when the representative cosine is >= the cutoff —
            # one-directional, no transitive chaining (chaining at 0.85 collapses a single-topic task like science to
            # one idea, which is a different procedure, not a lower bound). English ideas are left as adjudicated.
            zh_share = {k: np.mean([mem[i]["lang_orig"] == "zh" for i in idx]) for k, idx in groups.items()}
            zh_ideas = [k for k in E_rep if zh_share[k] > 0.5]; en_ideas = [k for k in E_rep if zh_share[k] <= 0.5]
            remap = {k: k for k in E_rep}
            if zh_ideas and en_ideas:
                Z = np.stack([E_rep[k] for k in zh_ideas]); M = np.stack([E_rep[k] for k in en_ideas]); S = Z @ M.T
                for a, k in enumerate(zh_ideas):
                    b = int(np.argmax(S[a]))
                    if S[a, b] >= args.merge_cosine: remap[k] = en_ideas[b]
            n_merged = sum(1 for k in zh_ideas if remap[k] != k)
            print(f"  {task}: merge-cosine {args.merge_cosine}: {n_merged} of {len(zh_ideas)} Chinese-origin ideas absorbed into English-origin ideas")
            idea_of = {s: remap[k] for s, k in idea_of.items()}
            groups = collections.defaultdict(list)
            for i in keep: groups[idea_of[mem[i]["sample_id"]]].append(i)
            E_rep = {k: (lambda v: v / np.linalg.norm(v))(E[idx].mean(axis=0)) for k, idx in groups.items()}

        # idea-level value (pooled across the task), binary label
        idea_scores = collections.defaultdict(list)
        for i in keep:
            s = sample_score(mem[i]["sample_id"])
            if s is not None: idea_scores[idea_of[mem[i]["sample_id"]]].append(s)
        idea_value = {k: float(np.mean(v)) for k, v in idea_scores.items()}
        z = {k: z_of(task, v) for k, v in idea_value.items()}
        zbin = {k: int(v >= 0.5) for k, v in z.items()}          # for the descriptive dispersion among valuable ideas

        # cells: model × level -> list of idea ids (one per sample)
        cells = collections.defaultdict(list)
        for i in keep: cells[(mem[i]["model_key"], mem[i]["level"])].append(idea_of[mem[i]["sample_id"]])
        models = sorted({m for m, _ in cells})

        def metrics_for(cell_lists, zz=None):
            """All point metrics from {level: [idea ids]} for one model. zz: valuable indicator per idea (default z)."""
            z_ = z if zz is None else zz
            cnt = {L: collections.Counter(v) for L, v in cell_lists.items()}
            out_c = {}
            for L, c in cnt.items():
                rb = richness_block(c); p = pi_hat(c); vb = value_block(c, z_, p)
                top = c.most_common(3); n = rb["n"]
                out_c[L] = {**rb, **vb, "modal_idea": top[0][0], "modal_share": top[0][1] / n,
                            "top3_mass": sum(x for _, x in top) / n,
                            "mean_value": float(np.mean([idea_value[k] for k in cell_lists[L] if k in idea_value])) if cell_lists[L] else float("nan"),
                            "disp_all": dispersion(E_rep, c), "disp_valuable": dispersion(E_rep, [k for k in c if zbin.get(k)])}
            base = cnt["L0_en"]
            comp = {}
            for L in COMP:
                if L not in cnt: continue
                c = cnt[L]; rho, shared = rank_corr(base, c)
                m = sum(c.values())
                u = union(base, c); pu = pi_hat(u)
                comp[L] = {"D": 1 - morisita_horn(base, c), "jaccard": jaccard(base, c), "shared": shared, "rho": rho,
                           "gain": accumulation_gain(base, c, m), "union_N_hat": richness_block(u)["N_hat"],
                           "union_N_V_hat": value_block(u, z_, pu)["N_V_hat"], "union_S_V_obs": value_block(u, z_, pu)["S_V_obs"],
                           "unique_valuable_share": (lambda ks: sum(z_.get(k, 0) for k in ks) / len(ks) if ks else float("nan"))([k for k in c if k not in base]),
                           "modal_differs": int(c.most_common(1)[0][0] != base.most_common(1)[0][0]),
                           "between_disp": between_distance(E_rep, base, c),
                           "centroid_shift": centroid_shift(E_rep, base, c)}
                comp[L]["between_within_ratio"] = (comp[L]["between_disp"] / out_c[L]["disp_all"]
                                                   if out_c[L]["disp_all"] == out_c[L]["disp_all"] and out_c[L]["disp_all"] > 0 else float("nan"))
            return out_c, comp

        for mk in models:
            cl = {L: cells[(mk, L)] for L in LEVELS if (mk, L) in cells}
            pt_cells, pt_comp = metrics_for(cl)
            for L, v in cl.items():
                c = collections.Counter(v); p = pi_hat(c)
                extra["curves"][(task, mk, L)] = [rarefaction(c, m) for m in range(1, len(v) + 1)]
                extra["ranks"][(task, mk, L)] = sorted(((p[k], z.get(k, 0), k in collections.Counter(cl.get("L0_en", []))) for k in c), reverse=True)
            # bootstrap over cells (see assemblage(); --bootstrap-scheme naive resamples the samples themselves)
            boots = collections.defaultdict(list)
            asm = {L: assemblage(collections.Counter(v), f"{task}|{mk}|{L}") for L, v in cl.items()}
            phi = {L: pt_cells[L]["phi_V"] if pt_cells[L]["phi_V"] == pt_cells[L]["phi_V"] else 0.0 for L in cl}
            for _ in range(args.bootstrap):
                if args.bootstrap_scheme == "naive":
                    bl = {L: [v[j] for j in rng.integers(0, len(v), len(v))] for L, v in cl.items()}; zb = None
                else:
                    bl, zb = {}, dict(z)
                    for L, v in cl.items():
                        keys, probs = asm[L]
                        draw = rng.choice(len(keys), size=len(v), p=probs); bl[L] = [keys[j] for j in draw]
                        for k in set(bl[L]):                       # unseen ideas: valuable at the cell's singleton rate
                            if k.startswith("__unseen__"): zb[k] = phi[L] if args.value_mode == "prob" else int(rng.random() < phi[L])
                _, bc = metrics_for(bl, zb)
                for L in COMP:
                    if L in bc:
                        for key in ("D", "gain", "union_N_hat", "union_N_V_hat", "rho", "unique_valuable_share"):
                            boots[(L, key)].append(bc[L][key])
                for L in ("L1_en_cn", "L2_zh"):
                    if L in bc and "L0_en_rep" in bc:
                        for key in ("D", "gain", "union_N_hat", "union_N_V_hat"):
                            boots[(L, key + "_minus_rep")].append(bc[L][key] - bc["L0_en_rep"][key])
                if "L2_zh" in bc and "L1_en_cn" in bc:
                    boots[("L2_zh", "D_minus_L1")].append(bc["L2_zh"]["D"] - bc["L1_en_cn"]["D"])
                # C2: valuable share and mean value L2 vs L0
                bcells, _ = metrics_for({L: bl[L] for L in ("L0_en", "L2_zh") if L in bl}, zb) if "L2_zh" in bl else ({}, {})
                if bcells:
                    boots[("L2_zh", "valshare_minus_L0")].append(bcells["L2_zh"]["valuable_share_obs"] - bcells["L0_en"]["valuable_share_obs"])
                    boots[("L2_zh", "meanval_minus_L0")].append(bcells["L2_zh"]["mean_value"] - bcells["L0_en"]["mean_value"])

            RANGE = {"D": (0, 1), "gain": (0, None), "union_N_hat": (0, None), "union_N_V_hat": (0, None), "rho": (-1, 1),
                     "unique_valuable_share": (0, 1), "D_minus_rep": (-1, 1), "D_minus_L1": (-1, 1), "valshare_minus_L0": (-1, 1)}

            def ci(key, point=None):
                """95% interval from the bootstrap replicates. Default (--ci recentred): the percentile interval shifted so
                that its median sits on the point estimate — the replicate distribution of overlap / richness statistics is
                offset from the point estimate by the resampling mechanics (duplicated samples under naive resampling;
                cell-specific unseen ideas under the assemblage scheme), and that offset is an artefact, not estimator
                bias; the spread is kept. --ci percentile returns the raw percentiles (prereg v0.2 wording)."""
                v = [x for x in boots.get(key, []) if x == x]
                if not v: return float("nan"), float("nan")
                lo, hi = float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))
                if args.ci == "recentred" and point is not None and point == point:
                    shift = point - float(np.median(v)); lo, hi = lo + shift, hi + shift
                    rmin, rmax = RANGE.get(key[1], (None, None))
                    if rmin is not None: lo, hi = max(lo, rmin), max(hi, rmin)
                    if rmax is not None: lo, hi = min(lo, rmax), min(hi, rmax)
                return lo, hi

            for L, c in pt_cells.items():
                cells_rows.append({"phase": args.phase, "task": task, "model": mk, "level": L, **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in c.items()}})
            for L, c in pt_comp.items():
                row = {"phase": args.phase, "task": task, "model": mk, "level": L, **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in c.items()}}
                for key in ("D", "gain", "union_N_hat", "union_N_V_hat", "rho", "unique_valuable_share"):
                    lo, hi = ci((L, key), c[key]); row[f"{key}_lo"], row[f"{key}_hi"] = round(lo, 4), round(hi, 4)
                if L != "L0_en_rep":
                    for key in ("D", "gain", "union_N_hat", "union_N_V_hat"):
                        d = c[key] - pt_comp["L0_en_rep"][key]; lo, hi = ci((L, key + "_minus_rep"), d)
                        row[f"{key}_minus_rep"], row[f"{key}_minus_rep_lo"], row[f"{key}_minus_rep_hi"] = round(d, 4), round(lo, 4), round(hi, 4)
                if L == "L2_zh":
                    if "L1_en_cn" in pt_comp:
                        d = c["D"] - pt_comp["L1_en_cn"]["D"]; lo, hi = ci(("L2_zh", "D_minus_L1"), d)
                        row.update({"D_minus_L1": round(d, 4), "D_minus_L1_lo": round(lo, 4), "D_minus_L1_hi": round(hi, 4)})
                    d = pt_cells["L2_zh"]["valuable_share_obs"] - pt_cells["L0_en"]["valuable_share_obs"]; lo, hi = ci(("L2_zh", "valshare_minus_L0"), d)
                    row.update({"valshare_minus_L0": round(d, 4), "valshare_minus_L0_lo": round(lo, 4), "valshare_minus_L0_hi": round(hi, 4)})
                    d = pt_cells["L2_zh"]["mean_value"] - pt_cells["L0_en"]["mean_value"]; lo, hi = ci(("L2_zh", "meanval_minus_L0"), d)
                    row.update({"meanval_minus_L0": round(d, 4), "meanval_minus_L0_lo": round(lo, 4), "meanval_minus_L0_hi": round(hi, 4)})
                comp_rows.append(row)

        # idea-level table with 2-D PCA coordinates of representatives
        ks = sorted(E_rep); M = np.stack([E_rep[k] for k in ks]); Mc = M - M.mean(axis=0)
        U, Sv, Vt = np.linalg.svd(Mc, full_matrices=False); coords = Mc @ Vt[:2].T
        titles = {}
        for i in keep: titles.setdefault(idea_of[mem[i]["sample_id"]], mem[i]["title_en"])
        cell_keys = sorted(cells)
        S_all = M @ M.T; np.fill_diagonal(S_all, -1)                         # nearest other idea in the pooled task space
        nn = {k: (ks[int(np.argmax(S_all[j]))], float(S_all[j].max())) for j, k in enumerate(ks)} if len(ks) > 1 else {}
        zh_share = {k: np.mean([mem[i]["lang_orig"] == "zh" for i in idx]) for k, idx in groups.items()}
        prod_models = {k: sorted({mem[i]["model_key"] for i in idx}) for k, idx in groups.items()}
        prod_levels = {k: sorted({mem[i]["level"] for i in idx}) for k, idx in groups.items()}
        with open(out / f"ideas_{task}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["idea_id", "canonical_title", "size", "n_models", "models", "levels", "zh_origin_share", "value_mean", "valuable",
                        "x", "y", "nearest_idea", "nearest_cosine"] + [f"n[{m}|{L}]" for m, L in cell_keys] + [f"pi[{m}|{L}]" for m, L in cell_keys])
            cnt_cells = {k: collections.Counter(v) for k, v in cells.items()}; pi_cells = {k: pi_hat(c) for k, c in cnt_cells.items()}
            for j, k in enumerate(ks):
                w.writerow([k, titles.get(k, "")[:120], len(groups[k]), len(prod_models[k]), "+".join(prod_models[k]), "+".join(prod_levels[k]),
                            round(float(zh_share[k]), 3), round(idea_value.get(k, float("nan")), 3), (round(z[k], 3) if k in z else ""),
                            round(float(coords[j, 0]), 4), round(float(coords[j, 1]), 4), nn.get(k, ("", float("nan")))[0], round(nn.get(k, ("", float("nan")))[1], 4)]
                           + [cnt_cells[c].get(k, 0) for c in cell_keys] + [round(pi_cells[c].get(k, 0.0), 4) for c in cell_keys])
        extra.setdefault("maps", {})[task] = {"keys": ks, "coords": coords, "cells": {c: pi_cells[c] for c in cell_keys}, "z": z, "titles": titles}

    # ---- write tables
    def write(rows, name):
        keys = []
        for r in rows:
            for k in r:
                if k not in keys: keys.append(k)
        with open(out / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    write(cells_rows, "cells.csv"); write(comp_rows, "comparisons.csv")

    # ---- summary with pre-registered tallies
    lines = [f"# N–P–V summary — {args.phase} ({args.granularity} granularity, value={args.value_rep}"
             f", value: {'isotonic-calibrated' if (calib and args.value_mode == 'calibrated') else 'uncorrected judge' if args.value_mode != 'prob' else 'P(valuable | judge) expected indicator (exploratory)'}, B={args.bootstrap} ({'Chao assemblage' if args.bootstrap_scheme == 'chao' else 'naive resampling'} bootstrap, {'recentred' if args.ci == 'recentred' else 'raw'} percentile intervals){', flagged excluded' if args.exclude_flagged else ''}"
             f"{f', merge cosine>={args.merge_cosine}' if args.merge_cosine else ''})\n"]
    combos = sorted({(r["task"], r["model"]) for r in comp_rows})
    def tally(pred):
        hits = [c for c in combos if pred(c)]; return f"{len(hits)}/{len(combos)}" + (f" ({', '.join(f'{t}:{m}' for t, m in hits)})" if hits else "")
    def get(c, L, key):
        for r in comp_rows:
            if (r["task"], r["model"]) == c and r["level"] == L: return r.get(key)
        return None
    lines.append("## Pre-registered decision rules (bootstrap 95% CI of the difference excludes 0)\n")
    lines.append(f"- H1 (space non-identity): D(L2) − D(rep) > 0 in {tally(lambda c: (get(c,'L2_zh','D_minus_rep_lo') or 0) > 0)}  — rule: ≥ 5 of 6")
    lines.append(f"- Ordered factor, M-language over M-context: D(L2) − D(L1) > 0 in {tally(lambda c: (get(c,'L2_zh','D_minus_L1_lo') or 0) > 0)}; "
                 f"reverse (L1 farther than L2) in {tally(lambda c: (get(c,'L2_zh','D_minus_L1_hi') or 0) < 0)}  — rule: ≥ 4 of 6")
    lines.append(f"- L1 vs baseline: D(L1) − D(rep) > 0 in {tally(lambda c: (get(c,'L1_en_cn','D_minus_rep_lo') or 0) > 0)}")
    lines.append(f"- H3 (complementary richness): gain(L2) − gain(rep) > 0 in {tally(lambda c: (get(c,'L2_zh','gain_minus_rep_lo') or 0) > 0)}; "
                 f"union N̂ difference > 0 in {tally(lambda c: (get(c,'L2_zh','union_N_hat_minus_rep_lo') or 0) > 0)}")
    lines.append(f"- H4 (valuable complementarity): N̂_V(L0∪L2) − N̂_V(L0∪rep) > 0 in {tally(lambda c: (get(c,'L2_zh','union_N_V_hat_minus_rep_lo') or 0) > 0)}")
    lines.append(f"- C2 (capability): valuable share L2 − L0 CI excludes 0 downward in {tally(lambda c: (get(c,'L2_zh','valshare_minus_L0_hi') or 0) < 0)}; "
                 f"mean value L2 − L0 CI excludes 0 downward in {tally(lambda c: (get(c,'L2_zh','meanval_minus_L0_hi') or 0) < 0)}")
    lines.append(f"- H2 (rank correlation, estimable only with ≥ 5 shared ideas): " + "; ".join(
        f"{t}:{m} ρ(L2)={get((t,m),'L2_zh','rho')} [{get((t,m),'L2_zh','rho_lo')},{get((t,m),'L2_zh','rho_hi')}] vs ρ(rep)={get((t,m),'L0_en_rep','rho')} (shared {get((t,m),'L2_zh','shared')})"
        for t, m in combos))
    lines.append("\n## Divergence from L0 English, by level (D = 1 − Morisita–Horn; 95% CI)\n")
    lines.append("| task | model | D(rep) | D(L1) | D(L2) | D(L2)−D(rep) | D(L2)−D(L1) |\n|---|---|---|---|---|---|---|")
    for t, m in combos:
        f = lambda L, k="D": f"{get((t,m),L,k)} [{get((t,m),L,k+'_lo')}, {get((t,m),L,k+'_hi')}]"
        lines.append(f"| {t} | {m} | {f('L0_en_rep')} | {f('L1_en_cn')} | {f('L2_zh')} | {get((t,m),'L2_zh','D_minus_rep')} [{get((t,m),'L2_zh','D_minus_rep_lo')}, {get((t,m),'L2_zh','D_minus_rep_hi')}] | {get((t,m),'L2_zh','D_minus_L1')} [{get((t,m),'L2_zh','D_minus_L1_lo')}, {get((t,m),'L2_zh','D_minus_L1_hi')}] |")
    lines.append("\n## Per-cell richness, coverage and value\n")
    lines.append("| task | model | level | n | S_obs | f1 | f2 | N̂ | Ĉ | modal share | S_V | N̂_V [lo, hi] | Q_V | mean value | disp all | disp valuable |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in cells_rows:
        lines.append(f"| {r['task']} | {r['model']} | {r['level']} | {r['n']} | {r['S_obs']} | {r['f1']} | {r['f2']} | {r['N_hat']} | {r['C_hat']} | {r['modal_share']} | {r['S_V_obs']} | {r['N_V_hat']} [{r['N_V_lo']}, {r['N_V_hi']}] | {r['Q_V']} | {r['mean_value']} | {r['disp_all']} | {r['disp_valuable']} |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    if not args.no_figures:
        from figures import make_figures
        make_figures(out, cells_rows, comp_rows, extra, design, args)
    print(f"written: {out.relative_to(ROOT)}/ (cells.csv, comparisons.csv, ideas_<task>.csv, summary.md{'' if args.no_figures else ', figures/'})")
    print("\n".join(lines[2:11]))


if __name__ == "__main__":
    main()
