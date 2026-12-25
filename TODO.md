# TODO.md: Repo-Level Index

Index only, not a duplicate: points at where the real plans/status live so "what's next" from the
repo root gives a global picture without digging through every subfolder.

## Author: now
- [ ] Commit and push the README positioning, this file and the LinkedIn draft.
- [ ] Finish the repository history clean-up, then work from a fresh clone (commit first, or today's changes are lost).

## Checks (author, 2026-12-25)
In order. Each is ticked only when the author has seen it.

**Before the Sunday post (2026-12-27)**
- [ ] Clone and run: from a fresh clone, follow the README and run the code. The post asks people to do
  this before contacting, so it must work first. Tried 2026-12-25 on a simulated clone, not yet seen: passes after
  fixes to `README.md` and `src/environment_genai.yml`. **Commit and push those before the post goes out**, then try
  one real clone. Not run: the full graph training and the legacy workflow.
- [ ] Post the LinkedIn draft (on the author's Desktop) after the check above. Its contact condition is for the post
  only, not the README.

**Research**
- [ ] Dataset: 43 approved golden shapes are in `src/data/golden/`. `src/bench/make_variants.py` makes
  50 variants of each (picture pairs and rows with geometry), split by shape, in the ignored `src/data/variants/`. The
  tracks do not load it yet.
- [ ] Benchmark the existing approaches: not done (no run on the golden data yet).
- [ ] New papers folder, reorganised beside the old papers: not done.
- [ ] Paper on the new approach: not started. The research notes are local only.
- [ ] New `.tex` files for the slide deck: not done.
- [ ] Co-scientist way of working: stated in `CLAUDE.md` and below. No new approach has been proposed and evaluated yet.
- [ ] Scout for a new conference to present at: done 2026-12-25, not yet seen:
  the list is local only, in `private/`.

## Direction: Claude Code as co-scientist (author, 2026-12-25)

Adds to the programme below. Midcurves only.

**Dataset**
- [ ] Later: one curated dataset that serves the image, text and geometry approaches alike.

**Approaches**
- [ ] Claude proposes further geometry approaches for the author to evaluate.

**Papers (Opus tasks)**
- [ ] A new paper, kept local in `private/paper/` until it is accepted and presented; existing papers and the thesis are
  not edited.

**Outreach**
- [ ] Find a conference to present the work, and a route to guide M.Tech students.

## Next: benchmark and research programme (author, 2026-12-24)

This section comes first; everything below it is older. Rule: few critical fixes, new work beside the old, one new
approach open at a time. The correct answer is the clean CAD midcurve, not the medial axis.

**Critical fixes**
- [ ] Rebuild the PDFs whose sources changed (leaked-number labels): the seminar presentation and cheat sheet, the
      two-pager (check it is still two pages) and the carousel, in `publications/Midcurve_LaTeX/`. Rebuilt
      2026-12-25, not yet seen; two-pager still two pages. The two-pager and carousel need the XeTeX engine, as
      their headers say. Overflowing tables and the clipped Nemotron slide fixed the same day.
- [ ] Build `environment_genai.yml` once from scratch and record the result. Done 2026-12-25, not yet seen: the
      conda recipe did not finish solving on conda 23.1; the packages now come from pip and the build works.
- [ ] Check that the publisher PDFs under `publications/Midsurface_PhDThesis/` may be shared; if not, link the DOI.

**Survey first (2D midcurves only)**
- [ ] Reading table: every paper opened and read; input, output, branches, holes, arcs, data, metric, code, limits.
- [ ] Search log, then the gap analysis (methods against abilities), then the survey note and paper.

**Benchmark in `src/bench/`**
- [ ] One master JSON per shape; pictures, graphs and text are generated from it; fixed split lists.
- [ ] One scoring script, tested on cases with known answers.
- [ ] Generator of shape families with exact answers; some families never shown in training.
- [ ] Teach the track loaders to read shapes with holes (several profile loops) before using the golden data.
- [ ] Treat 1my and my as one shape in any train and test split (same profile points).
- [ ] Score the rules, then the existing methods with at least three seeds, then adapted methods of other people.

**New approaches**
- [ ] After the benchmark: built in `private/code/`, following the author's local research plan; moved into
  `src/<approach>/methods/` only when its paper is public.

**Papers**
- [ ] `publications/shared/` and `publications/papers/<topic>/`, starting with the survey; copy only, move nothing.
- [ ] Correct the bibliography entries before any reuse; delete those that cannot be found.

## Current plan -- 2026-11-02

Work has resumed as three independent tracks, each driven by its own `run.py`
(`prepare | train | eval | baseline`), env `genai`. The live plan is
[`src/proposal/06_EXECUTION_PLAN.md`](src/proposal/06_EXECUTION_PLAN.md); per-track task lists are
`src/image_based/TODO.md`, `src/geometry_based/TODO.md`, `src/text_based/TODO.md`. Tick items in both
places as they finish.

| Track | Status | Results |
|---|---|---|
| Image | Code, dataset, tests done; experiments partial. Next: confirm test vs val block, 1-channel default, full-schedule runs, ablations, leave-one-shape-out | [RESULTS_image.md](src/proposal/RESULTS_image.md) |
| Graph | Code and tests done; reduced-budget runs, P3 narrowly missed. Next: longer training, seeds, `ood_size`, 3-shape negative control | [RESULTS_graph.md](src/proposal/RESULTS_graph.md) |
| Text | Built, NOT RUN. Next: LM Studio timing probe (Session 3) | none |

2026-11-03: the three approach folders were reorganised into one template (`common/`, `methods/<method>/`,
`docs/`, `tests/`; old code stays at each method's top level, standard versions in `enhanced/`). Plan, move log and
rollback: `src/proposal/08_REORG_PLAN.md`. This closes the `_legacy/` decision: there is no `_legacy/` folder.

Pending decisions needing the user, one at a time: publications moves and zip, GPU QLoRA. Legacy numbers are leaked; the earlier image UNet 0.998 used a leaky
3-channel input and is being re-measured with 1-channel input.

The sections below are the 2026-08 legacy state and are kept for history. The "Close-out" below is
superseded for new work.

## Close-out -- 2026-08-13

**Active development on this repo has stopped.** Everything still open was either converted to a
GitHub issue or promoted to a research proposal. Nothing was left half-done on disk.

- **Phase III is now a supervised research topic, not a bug list.** Its blocker was always
  architectural rather than a defect. It is written up as a two-page proposal for MS/PhD students:
  [`publications/Midcurve_LaTeX/Main_TwoPager_MidcurveNN_GeometryResearch.tex`](publications/Midcurve_LaTeX/Main_TwoPager_MidcurveNN_GeometryResearch.tex)
  (compiles to exactly 2 pages, for back-to-back printing). Three companion pieces:
  a 12-slide 1:1 LinkedIn carousel
  ([`Main_Carousel_MidcurveNN_GeometryResearch.tex`](publications/Midcurve_LaTeX/Main_Carousel_MidcurveNN_GeometryResearch.tex),
  upload the PDF directly as a document post), an announcement draft in
  [`publications/linkedin_post_2026-08-13.md`](publications/linkedin_post_2026-08-13.md), and a status
  banner on `README.md`.
- **Nothing was regenerated or retrained** in the legacy Phase I datasets: regenerating them without
  also retraining would have left the repo in a worse state than it was in.

The standing caveat, unchanged and still important: **every headline accuracy figure in this repo
was measured under train/test leakage** and reflects interpolation over 4 base shapes rather than
generalization. This is documented consistently across all three `analysis_report.md` files.

## By approach (long-term research project, three parallel phases)

| Phase | Folder | Status | Known issues / next steps |
|---|---|---|---|
| Phase I: Image-based | `src/image_based/` | Implemented, 7 encoder-decoder variants; all cataloged bugs fixed 2026-08-02 except the augmentation-leakage/dataset-regeneration pair (Bugs 7, 11). 48/48 tests passing. **Bugs 7/11 filed as issue 7, 2026-08-13** -- blocked on a missing `drawsvg` dependency, 4,344 git-tracked data files, and the retraining that would have to accompany regeneration. | See [`src/image_based/docs/analysis_report.md`](src/image_based/docs/analysis_report.md) |
| Phase II: Text/LLM-based | `src/text_based/` | Implemented with caveats: 6 code-level bugs fixed 2026-08-02 (B1, B3, B5, B6, B8, B9), 44/45 tests passing. Reported metrics (QLoRA Qwen2.5-7B: MAE=0.78, PSR=98%) still reflect train/test leakage; fix decided (leave-one-shape-out), **filed as issues 1-6, 2026-08-13**, not executed. Nemotron-Mini-4B few-shot also working. | See [`src/text_based/docs/analysis_report.md`](src/text_based/docs/analysis_report.md) |
| Phase III: Geometry-based (comes first since 2026-12-25, see the top sections) | `src/geometry_based/` | Implemented (from-scratch Graph Transformer + fine-tuned Graphormer variant). Node positions roughly learned; **topology not learned at all** (adjacency BCE ~1.15, i.e. chance). Hibernated 2026-08-02; **promoted 2026-08-13 to a written MS/PhD research topic** rather than a bug-fixing effort. | Proposal: [`publications/Midcurve_LaTeX/Main_TwoPager_MidcurveNN_GeometryResearch.tex`](publications/Midcurve_LaTeX/Main_TwoPager_MidcurveNN_GeometryResearch.tex); technical detail: [`src/geometry_based/docs/analysis_report.md`](src/geometry_based/docs/analysis_report.md) |

## Open problems (from root README's "Pending" section)

- Network-to-network encode/decode (not graph, since graphs are topological/connectivity-based, not spatial)
- Handling different input/output sizes
- Closed -> closed/open and manifold -> manifold/non-manifold transformations

## Not actively tracked here yet

`publications/` (paper/talk archives, including the Midsurface PhD work) is supporting material,
not an active development thread.

## Remaining cataloged bugs (started 2026-08-02)

Reports: `docs/analysis_report.md` in each approach folder.

### `src/image_based/docs/analysis_report.md`

- [ ] Bug 7 (MEDIUM) -- augmentation-level leakage in all splits (shared root cause across all
      3 phases per the "Code Analysis Reports" note in `CLAUDE.md`) -- NOT fixed by Bug 6;
      held-out samples can still be rotated/translated variants of a training shape. **Split
      strategy decided 2026-08-02: leave-one-shape-out** -- see "Decided, ready to execute next
      session" below.
- [ ] Bug 11 (MEDIUM) -- `unet-splits/` cannot be regenerated from raw data -- related to Bug 7,
      same decided fix applies (regenerate together, once execution starts)

### `src/geometry_based/docs/analysis_report.md` -- open again (2026-12-25)

Hibernated on 2026-08-02; lifted by the author on 2026-12-25. Geometry-based approaches now come first
(see the top sections). The rule still holds: few critical fixes, new work beside the old.

### `src/text_based/docs/analysis_report.md`

**Still open, no decision yet:**
- [ ] Bug A3 (MEDIUM, dataset) -- only 4 topological families exist; expanding needs new shape
      authoring (content creation, not a code fix). Not brainstormed 2026-08-02; revisit later.
- [ ] Bug B7 (LOW) -- `combined_score` ignores MAE/RMSE/vertex_count_accuracy -- not yet
      addressed. Not purely mechanical: it needs a weighting decision on how much each metric
      should count, which is a modelling judgement rather than a bug fix.
- [ ] Bug B10 (LOW) -- `nemotron3/run_demo.py` duplicates `fewshot_prompter.py` almost verbatim
      -- not yet addressed (lower priority, left for a future pass).

## Decided, ready to execute (brainstormed 2026-08-02)

Both items are a session of their own and are deliberately not started. They regenerate `image-pairs/`, `unet-splits/`,
`images-combo/` and `data/csvs/`, which invalidates any existing checkpoint's split and means the
headline QLoRA figures (MAE 0.78, PSR 98%) have to be re-measured afterwards, most likely coming
out worse since they currently benefit from the leakage being removed. That is the point of the
fix, but it is not a tail-end job.


Each decision is written
here as a self-contained, executable instruction so a future session can act on it directly
without re-deriving the reasoning or re-reading the full `analysis_report.md` entries.

### 1. Dataset split strategy: leave-one-shape-out

Applies to **both** `image_based` Bugs 7/11 and `text_based` Bugs A1/A2 -- the same underlying
fix, since all three phases share the same 4 base shapes and the same augmented-variant-leakage
failure mode (documented as a shared root cause in `CLAUDE.md`'s "Code Analysis Reports" note).

- Decision: split train/test/val by **base shape identity**, not by a flat shuffle over
  augmented variants. E.g. train on I/L/T, test entirely on Plus (or some rotation of which
  shape is held out); no augmented variant of the held-out shape appears in training at all.
- Rejected alternative: held-out transform ranges (e.g. reserve rotations 150-180 degrees) --
  keeps all 4 shapes in both splits but still risks family-level overfitting since the model has
  seen the shape itself, just not that exact transform. Leave-one-shape-out is the cleaner test
  of true generalization.
- To execute:
  - `image_based`: regenerate `image-pairs/`, `unet-splits/`, `images-combo/` from
    `utils/prepare_data.py`, grouping by base shape before splitting (fixes Bugs 7, 11).
  - `text_based`: regenerate `data/csvs/` from `text_based/common/utils/create_brep_csvs.py`, grouping by base
    shape before splitting (fixes Bug A2; do this together with item 2 below, which also touches
    `create_brep_csvs.py`, so both land in the same regeneration pass -- fixes Bug A1 too).
  - Caveat: with only 4 shapes total, leave-one-shape-out means holding out 1 of 4 (25% of
    families) for test -- small, but the report's own alternative (transform-range holdout) is
    weaker. Revisit if Bug A3 (more shape families) ever gets picked up -- more shapes make this
    split more statistically meaningful.

### 2. text_based Bug A1: thin the translation grid

- Decision: reduce `TRANSLATE_X_START/STOP/STEP` and `TRANSLATE_Y_START/STOP/STEP` in
  `text_based/common/utils/config.py` from the current 51x51 dense grid (-50..50 step 2 each axis) down
  to a handful of qualitatively different offsets per axis (~5-10 each), per the report's R1
  reasoning: translation invariance is nearly free for a coordinate-regression LLM to learn from
  a few examples, so a dense grid buys little and drowns out rotation (the transform that
  actually changes the BRep JSON non-trivially).
- Rejected alternative: keep the dense config but randomly subsample translated variants at
  CSV-build time in `create_brep_csvs.py` -- rejected in favor of just fixing the config directly
  (simpler, and keeps `config.py`'s ranges honest about what actually gets generated).
- To execute: edit `text_based/common/utils/config.py`'s translation range constants, then regenerate
  `data/csvs/` (same pass as item 1's `text_based` split-by-shape change -- both are config/data
  regeneration, do them together).
- Note: regenerating `data/csvs/` invalidates any existing fine-tuned checkpoint's original
  train/val/test split.
