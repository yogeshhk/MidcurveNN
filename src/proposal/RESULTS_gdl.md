# RESULTS_gdl.md: EquiCollapse (geometric deep learning for the graph-based midcurve)

Status: updated 2026-12-25 with the first runs on the fixed generator (next section). The rest was written 2026-11-03.

## Runs on the fixed generator (2026-12-25, incomplete)

Source: `metrics.json` of the `*__fix*` runs and `methods/equi_collapse/runs/extended_metrics_fixed.json`. 80 epochs, CPU,
1000 validation and 1000 test shapes, no `--clean-labels` (checked: no collinear label node in 1000 shapes of each data seed
used). The seed changes the training and validation data and the initial weights; the test set is fixed. The control is the
set transformer with `--rot-aug`. Stopped on the author's decision; what is left is in `src/geometry_based/TODO.md`.

Correct graph within 0.25w (`ok_025w`) on the iid test set, and all criteria of P3:

| Model | Training shapes | Seed 0 | Seed 1 | Seed 2 | Mean +/- sample std | P3 |
|---|---|---|---|---|---|---|
| EquiCollapse | 500 | 0.999 | 0.997 | 0.995 | 0.997 +/- 0.002 | pass, all three seeds |
| Set transformer control | 500 | 0.222 | 0.247 | 0.107 | 0.192 +/- 0.075 | fail |
| Set transformer control | 2000 | 0.585 | not run | not run | one seed | fail |
| Classical rule | none | 0.862 | | | | fail (`k_exact` 0.866, deg-seq 0.862) |

Mean Hausdorff over wall width at 500 shapes, averaged over the seeds: EquiCollapse 0.018, control 1.43; classical rule 0.067.
Classical rule on the other test sets: `ood_deg4` 0.869 (test_in) and 0.841 (test), `ood_size` 0.795.

Extended tests (`ok_025w`; three seeds are listed as seed 0 / 1 / 2):

| Test | Classical | Control, 500 | Control, 2000 (seed 0) | EquiCollapse, 500 |
|---|---|---|---|---|
| rot 5 deg | 0.880 | 0.237 / 0.290 / 0.103 | 0.620 | 1.000 / 0.997 / 0.997 |
| rot 15 deg | 0.880 | 0.213 / 0.273 / 0.050 | 0.647 | 1.000 / 0.997 / 0.997 |
| rot 30 deg | 0.880 | 0.273 / 0.260 / 0.003 | 0.603 | 1.000 / 0.997 / 0.997 |
| rot 45 deg | 0.880 | 0.220 / 0.207 / 0.060 | 0.633 | 1.000 / 0.997 / 0.997 |
| noise 0.01w | 0.293 | 0 / 0 / 0 | 0.000 | 0.400 / 0.260 / 0.317 |
| noise 0.02w | 0.200 | 0 / 0 / 0 | 0.000 | 0.373 / 0.160 / 0.247 |
| noise 0.05w | 0.073 | 0 / 0 / 0 | 0.000 | 0.220 / 0.033 / 0.160 |
| noise 0.1w | 0.003 | 0 / 0 / 0 | 0.000 | 0.073 / 0.000 / 0.060 |
| real4 (n=4) | 1.000 | 0.250 / 0.250 / 0.000 | 0.750 | 1.000 / 1.000 / 1.000 |
| real4 rotated 37 deg (n=4) | 1.000 | 0.500 / 0.250 / 0.000 | 0.500 | 1.000 / 1.000 / 1.000 |
| deg-4-only shapes | 0.841 | 0.026 / 0.006 / 0.000 | 0.625 | 1.000 / 1.000 / 1.000 |

What this adds:

- The ceiling near 0.90 on the iid test set came from the labels: on clean labels EquiCollapse reaches 0.995 to 0.999 with 500
  shapes, on three seeds.
- **Noise is not a clear win at this size.** At 500 shapes EquiCollapse varies a lot between seeds and seed 1 is below the
  classical rule at 0.01w, 0.02w and 0.05w. The larger advantage in Table 3 is one seed at 8000 shapes, before the fix.
- The control is compared here at small training sizes only, where it is known to be weak (Table 2). Its 8000-shape runs on the
  fixed generator are not done, so this is not its best result.
- The degree-4 row uses models that saw degree-4 shapes in training. `ood_deg4`, `ood_size` and `loso_real` are not trained yet
  on the fixed generator.

## Runs before the generator fix (2026-11-03)

Everything from here on describes the older runs, from their `metrics.json` files and
`methods/equi_collapse/runs/extended_metrics.json`.

**All runs in these sections used the generator BEFORE the 2026-11-03 fix** (spurious collinear nodes in about 10% of samples), with
`--clean-labels` on train and val labels. There is one seed only.
Method background: `07_GDL_RESEARCH_REPORT.md`. Code: `src/geometry_based/methods/equi_collapse/`.

## What was compared

- `equi_collapse`: the new model (cell-complex message passing, outputs indexed by input elements).
- `set_transformer` control (tag `clrot_*`): the earlier model, retrained with the same cleaned training labels
  and continuous rotation augmentation (`--rot-aug`). This is the fair baseline for a rotation-equivariant model.
- `classical_voronoi`: the rule-based medial-axis baseline (no training).
- `set_transformer` e100: the earlier run with published labels and 90-degree turns only (reference).

All new runs: 80 epochs, `--clean-labels` (train and val labels only), 1000 validation and 1000 test shapes, seed 0,
CPU. `equi_collapse` uses `--lr 0.002 --batch-size 64`.

## Label caveat (read first)

In the generator used for these runs, about 10% of synthetic samples had a spurious collinear ground-truth node
(fixed since, in `common/prepare_data.py`). The standard `iid` test set of these runs keeps those labels, so no model
can exceed about 0.90 on it (EquiCollapse scores 0.904). The extended evaluation therefore reports `iid_published` and `iid_corrected` separately.
The 4 real shapes are unaffected.

## Table 1: standard test sets (published labels), correct graph within 0.25w (`ok_025w`)

| Model | iid n=8000 | ood_deg4 (test_in / test) | ood_size n=8000 |
|---|---|---|---|
| EquiCollapse | 0.904 | 0.897 / 0.877 | 0.836 |
| Set transformer control (clrot) | 0.810 | 0.809 / 0.716 | 0.293 |

Mean Hausdorff over wall width (lower is better), same runs: iid 0.006 vs 0.126; ood_deg4 test 0.031 vs 0.152;
ood_size 0.012 vs 0.756.

## Table 2: data efficiency (iid, published labels, `ok_025w`)

| Training shapes | EquiCollapse | Set transformer control |
|---|---|---|
| 500 | 0.901 | 0.299 |
| 2000 | 0.904 | 0.559 |
| 8000 | 0.904 | 0.810 |

EquiCollapse is already at the label ceiling with 500 shapes.

## Table 3: extended evaluation (`extended_metrics.json`; corrected labels unless stated; `ok_025w`)

| Test | Classical | ST e100 (published labels) | ST control n8000 | EquiCollapse n8000 |
|---|---|---|---|---|
| iid_published | 0.813 | 0.893 | 0.810 | 0.904 |
| iid_corrected | 0.862 | 0.920 | 0.896 | 1.000 |
| rot 5 deg | 0.880 | 0.370 | 0.907 | 1.000 |
| rot 15 deg | 0.880 | 0.007 | 0.880 | 1.000 |
| rot 30 deg | 0.880 | 0.000 | 0.890 | 1.000 |
| rot 45 deg | 0.880 | 0.000 | 0.877 | 1.000 |
| noise 0.01w | 0.293 | 0.000 | 0.000 | 0.683 |
| noise 0.02w | 0.200 | 0.000 | 0.000 | 0.510 |
| noise 0.05w | 0.073 | 0.000 | 0.000 | 0.217 |
| noise 0.1w | 0.003 | 0.000 | 0.000 | 0.083 |
| real4 (n=4) | 1.000 | 1.000 | 1.000 | 1.000 |
| real4 rotated 37 deg (n=4) | 1.000 | 0.000 | 1.000 | 1.000 |
| deg-4-only shapes | 0.841 | 0.852 | 0.939 | 1.000 |

Degree-4-only shapes, models trained WITHOUT any degree-4 shape (`ood_deg4` runs): ST control 0.798, EquiCollapse 1.000.
Noise: walls are subdivided up to 40 vertices and each vertex jittered by s times the wall width; at test time only,
no model was trained on noisy shapes.

## What this does and does not show

- On this synthetic family EquiCollapse matches the labels exactly (1.000 on corrected labels) at every rotation, with
  500 training shapes, and on a degree it never saw in training. The control does not; it also shows the data hunger the
  equivariant design was meant to remove.
- Caution: the family is hole-free rectilinear trees, where the classical rule itself reaches 0.86 and a spanning tree
  recovers every edge given the true nodes. A score of 1.000 here says the model learned this family's construction; it is
  not evidence of generalisation to other geometry families (curved, holes, thick shapes), which are untested (Session 2).
- Noise robustness is limited for every method. EquiCollapse is best (0.68 at 0.01w against 0.29 classical and 0 for the
  set transformers) but still degrades quickly; this is test-time noise only.
- ood_size is the weakest EquiCollapse result (0.836); failures are shapes larger than the training range.
- The real-shape test has 4 shapes, so it carries almost no statistical weight.
- Single seed (0) for all numbers above. Differences against the control are large, but there is no variance estimate yet.

## Seeds

Every number in the sections on the older runs is seed 0. Three seeds exist only for the 500-shape runs on the fixed generator
(first section).
