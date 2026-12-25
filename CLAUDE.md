# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## New approach is private (author, 2026-12-25)

Order: write the paper; it is accepted; present it at the conference; then, around that time, make public only this
approach (its paper's TeX folder) and add it to the deck as its own unit under geometry. Until then nothing about it
goes into any tracked file, slide deck, post or PDF: the repo is public. All of it stays under `private/`
(git-ignored; the E: mirror is its only backup): notes in `private/`, code in `private/code/`, the paper in
`private/paper/`, its slides in `private/slides/` (a self-contained deck for now; its `.tex` files join the main midcurve
deck later). Do not copy any of it to a public folder without the author's yes.

## Status: resumed as three independent tracks (2026-11-02)

The 2026-08-13 close-out (below) is superseded for new work. The live plan is
`src/proposal/06_EXECUTION_PLAN.md` (read `src/proposal/HANDOFF.md` first for the state at 2026-11-01).
Tick items in that file and in the matching per-track `TODO.md` as soon as they finish.

### New per-track workflow

Each of `src/image_based/`, `src/geometry_based/`, `src/text_based/` is independent (only
`src/data/raw/` with `.edges` and `splits.json` is shared) and has one driver:

- `run.py` (in the approach folder) with subcommands: image `prepare | train | eval`; graph `prepare | train | eval | baseline`;
  text `prepare | eval | check-model | train`.
- Layout (since 2026-11-03): `run.py`, `common/` (prepare_data, dataset, evaluate, losses, blocks), `methods/<method>/`
  (old code at the top, `enhanced/` with `model.py` and `runs/<split>__<tag>/`), `tests/`, `docs/`, `data/`.
  Each method keeps its own `README.md`; see Directory Structure below.
- Environment: conda env `genai` only (`midcurvenn` does not exist; shapely fails to import and drawsvg
  is missing, the new code uses neither). Launch from the track folder:
  `conda run -n genai python run.py train --model unet --split pose --tag h1`.
- Splits: `pose`, `default`, `loso:<Shape>` (image); `iid`, `ood_deg4`, `ood_size` (graph).
- Track status: image = code done, experiments partial ([RESULTS_image.md](src/proposal/RESULTS_image.md));
  graph = code done, reduced-budget results ([RESULTS_graph.md](src/proposal/RESULTS_graph.md));
  text = built but NOT RUN, no results. Do not quote figures that are not in a RESULTS file or a
  `metrics.json`.
- Legacy headline numbers were measured under train/test leakage. The earlier image UNet 0.998 used a
  3-channel input (outline, mask, distance transform) and a cut schedule. Re-measured 2026-11-02 with
  1-channel input: UNet F1 0.999 on the `pose` split, the same as with 3 channels (`RESULTS_image.md`);
  the pose split is interpolation over 4 shapes, so only leave-one-shape-out says anything about generalisation.
- Text track: built, NOT RUN; `src/proposal/RESULTS_text.md` says so and gives the restart recipe.
- `src/environment_genai.yml` is the recipe for the `genai` env. It was built once, on 2026-12-25, in a simulated fresh
  clone on the author's machine only; not yet on a real clone or another machine. The legacy `src/environment.yml` is not
  buildable.
- Rules for agents: one heavy training job per resource at a time (image owns the GPU; graph runs
  CPU-only with `--threads 2`); never run `src/utils/prepare_data.py` (it deletes `images-combo/` and
  `unet-splits/`); no file moves, zips or legacy-folder moves without the user's confirmation (the 2026-11-03 reorganisation was done on the user's explicit instruction, task by task; it does not lift this rule for future work); no CI,
  no CODE_OF_CONDUCT, no issue templates.

Direction (author, 2026-12-25): geometry-based approaches come first (neural encoder-decoders where they help), the
geometry track is no longer hibernated, and Claude Code works as co-scientist. The plan is in the top sections of
`TODO.md`. This supersedes the older notes below wherever they call Phase III hibernated.

The notes below describe the legacy code and remain true for it.

## Status (legacy): closed for active development (2026-08-13)

Remaining Phase I and Phase II work was converted into GitHub issues rather than fixed. Phase III was promoted from a hibernated bug list to
a written MS/PhD research topic
(`publications/Midcurve_LaTeX/Main_TwoPager_MidcurveNN_GeometryResearch.tex`, 2 pages; a 12-slide
square LinkedIn carousel in `Main_Carousel_MidcurveNN_GeometryResearch.tex`; and an announcement
draft in `publications/linkedin_post_2026-08-13.md`).

Build gotcha for the carousel: beamer has **no** `aspectratio=11` option (tried; 100 errors, no
PDF). The square page comes from re-invoking `\geometry{papersize={128mm,128mm}}` *after* the class
loads, since beamer loads `geometry` itself. The `t` class option is also load-bearing: without it
beamer vertically centres each frame and leaves a gap under the title.

Practical consequences for a future session:

- **Do not regenerate the legacy Phase I datasets casually** (this concerns `image-pairs/`,
  `unet-splits/`, `images-combo/`; the new `image_based/data/dataset_v1.npz` is separate and cheap to
  rebuild with `run.py prepare`). `drawsvg` is absent from the current `genai`
  environment, the three dataset directories are 4,344 *git-tracked* files, and regenerating
  without also retraining all seven image variants leaves datasets and committed results silently
  disagreeing. See GitHub issue 7 for the full sequence a correct fix requires.
- **Every headline metric from the legacy code was measured under train/test leakage.** Treat all quoted
  accuracy figures as interpolation over 4 base shapes, not generalization.

## Project Overview

**MidcurveNN** computes the midcurve (medial axis/skeleton) of 2D closed polygons using neural networks. It is a research project with three approach families:

- **Image-based (Phase I)**: Rasterize polygons to 100×100 or 256×256 bitmaps → encoder-decoder networks
- **Geometry-based (Phase III)**: Graph neural network approach: exact coordinates, handles branching natively
- **Text-based (Phase II)**: LLM/seq2seq approach using B-rep JSON text representations (implemented)

Input: 2D closed polygon (`.dat` file = profile points). Output: midcurve polyline (`.mid` file = skeleton points).

## Directory Structure

Reorganised on 2026-11-03 into one template for all three approaches (plan and move log:
`src/proposal/08_REORG_PLAN.md`, `08_moves.csv`, `08_moves_done.csv`; rollback: `08_rollback.py`).

```
src/
├── config.py, environment_genai.yml, environment.yml (legacy), benchmark.py, run_all_tests.py, pytest.ini, conftest.py
├── data/raw/                    # raw .dat/.mid/.edges shared by ALL approaches (do not move)
├── data/golden/                 # approved midcurves, built by bench/make_golden.py (data/variants/ is git-ignored)
├── bench/                       # golden data, variants and picture-sheet scripts; review/ holds the verdicts
├── utils/                       # shared legacy utilities (prepare_data.py deletes images-combo/ and unet-splits/: never run)
├── proposal/                    # plans, reports, RESULTS_*.md
│
└── <approach>/                  # image_based | geometry_based | text_based: identical template
    ├── README.md  TODO.md  run.py  pytest.ini  conftest.py
    ├── common/                  # shared code of the approach (dataset, evaluate, losses, prepare_data, geom/blocks, prompts ...)
    ├── data/                    # approach data (stays in place; image_based/data has 4,344 git-tracked files)
    ├── docs/                    # analysis_report.md
    ├── tests/                   # approach-level tests (new contract tests + test_legacy_<approach>.py)
    └── methods/
        ├── __init__.py          # REGISTRY: --model name -> module
        └── <method>/            # snake_case; README.md; OLD implementation at the top level (code, notebooks,
            │                    #   weights, results, old tests); no legacy/ folder
            ├── enhanced/        # standard version: model.py, README.md, notebook.ipynb, runs/<split>__<tag>/
            └── model.py, runs/  # methods with no old implementation keep these at the top instead
```

Methods:

- image_based: simple_encoder_decoder (+ kaggle/), dense_encoder_decoder, cnn_encoder_decoder, denoiser_encoder_decoder,
  unet, pix2pix (+ img2img/ PyTorch variant), skeleton (classical baseline, model.py only). `--model` names unchanged:
  simple_ae dense_ae cnn_ae denoiser_ae unet pix2pix skeleton.
- geometry_based: set_transformer, classical_voronoi (`--model classical`), equi_collapse (2026-11-03; results in `src/proposal/RESULTS_gdl.md`); graph_transformer (frozen negative result),
  finetuned_graph_transformer and gnn_encoder_decoder (retired), all three old code kept in place.
- text_based: fewshot_prompt, lmstudio_prompt (model.py only); qwen_qlora (top level = former `finetuning/`),
  nemotron_qlora (top level = former `nemotron3/`), each with enhanced/; code_t5, ludwig, manual_prompt (former `prompt/`).
  `common/` holds canonical, formats, recipes, prompts (+ `prompt_templates/`, was `prompts/`), sft_common, utils/.

Run folders: `methods/<method>/[enhanced/]runs/<split>__<tag>/` (metrics.json, grid.png, log.csv, args.json committed;
best.pt ignored). Smoke runs are `runs/smoke__<split>/` and git-ignored.

## Environment Setup

Use the conda env `genai` (see the new workflow above); its recipe is `src/environment_genai.yml`. The `midcurvenn`
env below is the legacy recipe, does not currently exist and is not buildable.

```bash
cd src
conda env create -f environment.yml
conda activate midcurvenn

# Extra dependency for finetuned_graph_transformer
pip install transformers>=4.35

# Extra dependencies for text_based/methods/qwen_qlora (QLoRA pipeline)
pip install peft>=0.7.0 trl>=0.7.0 bitsandbytes>=0.41.0 accelerate>=0.25.0 fastapi uvicorn pydantic
```

The environment targets Python 3.10 with TensorFlow 2.13, PyTorch, Keras, and Hugging Face transformers.

## Common Commands

### Generate training data from raw `.dat`/`.mid` files
Legacy only, and not for agents: it deletes `images-combo/` and `unet-splits/` (see the rules above).
```bash
cd src
python utils/prepare_data.py
```
Reads ASCII coordinate files from `src/data/raw/`, rasterizes via DrawSVG with augmentations
(rotation 0 to 350°, translation, mirroring). Outputs:
- PNG pairs → `src/image_based/data/image-pairs/` (shared by simple/cnn/dense/denoiser)
- UNet split PNGs → `src/image_based/data/unet-splits/train|test/`
- Pix2Pix combo JPGs → `src/image_based/data/images-combo/train|val|test/`
- Sequence JSON → `src/text_based/data/sequences.json`

### Train: Image-based (Phase I)
```bash
# Best performer (UNet, 2-stage training)
cd src/image_based/methods/unet
python train.py

# Simpler baselines (run from src/)
python image_based/methods/simple_encoder_decoder/main_simple_encoderdecoder.py
python image_based/methods/cnn_encoder_decoder/main_cnn_encoderdecoder.py
python image_based/methods/dense_encoder_decoder/main_dense_encoderdecoder.py
python image_based/methods/denoiser_encoder_decoder/main_denoiser_encoderdecoder.py
python image_based/methods/pix2pix/main_pix2pix.py
python image_based/methods/pix2pix/img2img/main_img2img_pytorch.py
```

### Train: Geometry-based (Phase III)
```bash
# Non-auto-regressive Graph Transformer (trained from scratch)
cd src/geometry_based/methods/graph_transformer
python main_graph_transformer.py
python main_graph_transformer.py --epochs 300 --quick   # smoke test

# Fine-tuned pretrained Graphormer
cd src/geometry_based/methods/finetuned_graph_transformer
python train.py
python train.py --quick --no-pretrained                 # offline / CI
```

### Train: Text-based / LLM (Phase II)
```bash
# Regenerate BRep CSV datasets from base shapes
cd src/text_based/common/utils
python create_brep_csvs.py

# Validate CSV data, then fine-tune with QLoRA
cd src/text_based/methods/qwen_qlora
python data_validator.py
python train.py
python evaluate.py --model_path Midcurve-Qwen-Coder-v1 --visualize

# Full pipeline in one command
python run_pipeline.py --full

# Serve predictions via FastAPI
python model_server.py --host 0.0.0.0 --port 8000
```

### Train / Infer: Nemotron-Mini-4B (Phase II, nemotron3)
```bash
cd src/text_based/methods/nemotron_qlora
conda activate genai

# Approach 1: HuggingFace SFTTrainer QLoRA fine-tuning
python hf_sft_trainer.py

# Approach 2: Unsloth-accelerated QLoRA (auto-falls back to PEFT if Unsloth not installed)
python unsloth_trainer.py

# Approach 3: Few-shot prompting with the base model (no fine-tuning, no adapter needed)
python fewshot_prompter.py

# Evaluate a fine-tuned adapter
python evaluate.py --model_path results/Midcurve-Nemotron-Mini-v1

# Single inference from a trained adapter
python inference.py --single
```

### Test / Infer
```bash
# UNet
cd src/image_based/methods/unet && python test.py

# Graph Transformer
cd src/geometry_based/methods/graph_transformer && python evaluate.py

# Fine-tuned Graphormer
cd src/geometry_based/methods/finetuned_graph_transformer && python test.py

# LLM inference (after fine-tuning)
cd src/text_based/methods/qwen_qlora && python inference.py --single
```

### Run tests
```bash
cd src
conda run -n genai python run_all_tests.py                   # every suite, one pytest process each
cd image_based    && conda run -n genai python -m pytest -q  # Phase I   (tests/)
cd geometry_based && conda run -n genai python -m pytest -q  # Phase III (tests/)
cd text_based     && conda run -n genai python -m pytest -q  # Phase II  (tests/)
```
Each approach has its own `common` and `methods` packages, so the three suites must not share one pytest process.
Method-local legacy suites (`methods/unet/test_unet.py`, `methods/pix2pix/test_pix2pix.py`, ...) run one file per
process; `run_all_tests.py` lists them. Known pre-existing failures are in `src/proposal/08_REORG_PLAN.md` (baseline).

### Run benchmark
```bash
cd src
python benchmark.py                           # all approaches
python benchmark.py --approaches geometry     # geometry only
python benchmark.py --geometry-approach graph_transformer
```

## Code Architecture

### Configuration
- `src/config.py`: global config: `IMG_SHAPE`, `TRAIN_SIZE`/`TEST_SIZE`, `TWO_STAGE`, `COORD_CONV`, loss functions
- `src/image_based/methods/unet/config.py`: re-exports src/config.py for unet's local imports

### Data pipeline (`src/utils/`)
- `prepare_data.py`: reads `.dat`/`.mid` → DrawSVG rasterization → PNG pairs + sequences.json
- `prepare_plots.py`: visualization utilities:
  - `save_results_grid_images(inputs, gts, preds, save_path, n=7)`: **3 rows × n cols** PNG (Row 0=Input, Row 1=GT, Row 2=Predicted); per-cell auto-scale so low-contrast predictions remain visible
  - `save_results_grid_geometry(profiles, gt_midcurves, pred_midcurves, ..., save_path)`: n×3 grid PNG for graph-based approach (samples as rows)
  - Each approach saves its grid to `<approach>/results/results_grid.png` after training/test
  - Result grids copied to `publications/Midcurve_LaTeX/images/` as `<approach>_results_grid.png`
- `metric_utils.py`: Keras callbacks, best-epoch tracking, training history

### Path conventions (important for imports)
All `main_*.py` files under `image_based/` compute `project_root` as **3 levels up** from
the script (reaching `src/`), and also add `image_based/` to `sys.path` for cross-approach
imports (e.g. `denoiser` imports from `simpleencoderdecoder`).

Geometry-based scripts auto-resolve `src/data/raw` relative to `__file__`.

### Image-based approaches (`src/image_based/`)

| Directory | Architecture | Image size |
|---|---|---|
| `methods/simple_encoder_decoder/` | 1 dense hidden layer (100 units) | 100×100 |
| `methods/cnn_encoder_decoder/` | 4-level Conv2D encoder + Conv2DTranspose decoder | 128×128 |
| `methods/dense_encoder_decoder/` | Fully connected (10,000 dims) | 100×100 |
| `methods/denoiser_encoder_decoder/` | Denoising autoencoder (uses simple as first stage) | 100×100 |
| `methods/unet/` | 8-level UNet, auxiliary decoder, CoordConv, 2-stage WBCE | 256×256 |
| `methods/pix2pix/` | Pix2Pix GAN with discriminator (Keras) | 256×256 |
| `methods/pix2pix/img2img/` | Pix2Pix GAN (PyTorch) | 256×256 |

### Geometry-based approaches (`src/geometry_based/`)

| Directory | Description |
|---|---|
| `set_transformer/`, `classical_voronoi/`, `equi_collapse/` (under `methods/`) | The current methods: see each `README.md` |
| `graph_transformer/` | Non-auto-regressive Graph Transformer trained from scratch. Input: polygon graph (nodes=corners, features=(x,y)). Output: midcurve coords + adjacency. Loss: Chamfer + BCE. |
| `finetuned_graph_transformer/` | Pretrained `clefourrier/graphormer-base-pcqm4mv2` (HuggingFace) fine-tuned in two phases: frozen head-only → joint fine-tuning. |
| `gnn_encoder_decoder/` | Legacy stub: not implemented, kept for reference. |

### Data format
Raw data in `src/data/raw/`:
- `.dat` = profile polygon points (ASCII, one `x y` per line, closed polygon)
- `.mid` = midcurve polyline points (same format, open/branched)

Shapes: I, L, T, Plus (simple); and many complex shapes under `PhDdata/` subdirectory.

## Known Gotchas

- **`src/utils/prepare_data.py` lazy imports**: TensorFlow and matplotlib are imported lazily (try/except at the top) so that geometry and text tests can import the module without those heavy deps installed. Do not move them to unconditional top-level imports: the light test subset will break.

- **`config` module name collision**: `src/config.py` and `src/text_based/common/utils/config.py` both register as `config` in `sys.modules`. When the full test suite runs, Phase I tests cache `src/config.py`; Phase II `create_brep_csvs` then picks up the wrong config. Test 24 (`test_24_create_brep_csvs_importable`) clears the stale cache entry before importing: do not remove that guard.

- **Image model `_build()` pattern**: All four image encoder-decoder classes (`simple`, `cnn`, `dense`, `denoiser`) build their Keras sub-models in `_build()` called from `__init__()`, not inside `train()`. This is required for `predict()` to work without training first (e.g. in tests). Do not inline model construction back into `train()`.

- **HuggingFace Graphormer is deprecated**: The `finetuned_graph_transformer` targets `clefourrier/graphormer-base-pcqm4mv2`. Newer `transformers` versions mark this deprecated and the `forward()` API has changed incompatibly. The two forward-pass tests gracefully `skipTest` on `IndexError/RuntimeError/TypeError`: this is intentional.

- **No CI/CD in this repo**: there is no `.github/workflows/` directory and none should be added (standing preference). A lightweight local check for the image-based suite only needs `numpy`, `pillow`, and `pytest` if run as `-k "not model and not unet_import"` (no TF or matplotlib required). Keep visualisation and model tests behind the existing skip guards so that subset stays runnable without the heavier deps.

- **`unet/test.py` import ordering**: `unet/config.py` inserts `src/` at `sys.path[0]`, so `from utils.prepare_plots import save_results_grid_images` must be imported **before** `unet/` is inserted and before `from utils import get_coord_layers` runs. After the `prepare_plots` import, `sys.modules['utils']` must be evicted (`sys.modules.pop('utils', None)`) so that inserting `unet/` at position 0 and re-importing `utils` finds `unet/utils.py` rather than the cached `src/utils/` package. The fixed import block in `test.py` looks like:
  ```python
  from config import *                              # inserts src/ into sys.path
  from utils.prepare_plots import save_results_grid_images
  sys.modules.pop('utils', None); sys.modules.pop('utils.prepare_plots', None)
  sys.path.insert(0, _HERE)                        # unet/ before src/
  from utils import get_coord_layers               # finds unet/utils.py
  ```

- **Image model `models/` directories**: `cnn`, `dense`, and `denoiser` encoder-decoders save trained weights under `<approach>/models/`. The directory is created automatically via `os.makedirs(..., exist_ok=True)` in `__init__`. Model files use `.keras` extension (Keras 3 format).

- **Denoiser train() must call `process_images`**: `build_denoiser_encoderdecoder_model.py` `train()` must call `self.process_images()` on both X and Y before fitting, to reshape flat/2-D inputs to `(N, 100, 100, 1)`. Raw `midcurve_gray_objs` must be normalized to `[0, 1]` before being passed.

- **`finetuning/config_enhanced.py` and `metrics_enhanced.py`**: These are alias re-exports (`from config import Config` / `from metrics import GeometricMetrics`). They exist so older scripts that import `config_enhanced` / `metrics_enhanced` continue to work without change. Do not delete them.

- **`finetuning/evaluate.py` output path**: Default output is `results/evaluation_results.csv` (relative to the `finetuning/` directory). `os.makedirs` is called before saving to ensure the directory exists.

- **`unet/test.py` memory and performance**: `plt.close('all')` is called after each per-image save to prevent "Fail to allocate bitmap" crashes. The loop breaks after collecting `_GRID_N=7` samples so only 7 test images are processed instead of all 400+.

- **`unet/train.py` load path: no `model_from_json`**: Keras 3 removed `model_from_json`. The `load=True` code path in `train_stage1()` and `train_stage2()` now reconstructs the model by calling `unet_stage1()` / `unet_stage2()` (the same factory functions used during `init()`), then calls `load_weights()`. Do not reintroduce `model_from_json`.

- **`pix2pix` and `img2img` results grids**: Both `main_pix2pix.py` and `main_img2img_pytorch.py` now call `save_results_grid_images` after training. Pix2Pix loads test data via `data_loader.load_data(batch_size=7, is_testing=True)`; img2img converts PyTorch tensors (B, C, H, W) in [-1,1] to grayscale numpy arrays via `_tensor_to_gray_list()`. Results go to `<approach>/results/results_grid.png`.

- **Common Windows/conda environment errors** (moved here from README.md's dead comment block, 2026-08-02):
  - `no library called "libcairo-2" was found`: install the GTK 3 runtime (needed by DrawSVG for rasterization) and add it to `PATH`.
  - `Failed to create a directory: models/autoencoder_model.pkl\variables`: use a forward slash or `os.path.join(...)` for checkpoint/model paths instead of a literal backslash.
  - Keras layer errors mentioning `*_constraint`: pass constraint arguments explicitly if using an older Keras layer API.
  - `Could not load dynamic library 'cudart64_100.dll'`: CUDA toolkit version mismatch with the pinned TensorFlow version; verify the CUDA/cuDNN version matches what TensorFlow 2.13 expects.

## Code Analysis Reports

Each of the three approach folders has a standalone `analysis_report.md` (bugs,
design risks, and accuracy recommendations):
- `src/image_based/docs/analysis_report.md` -- as of 2026-08-02, every cataloged bug is
  fixed except Bugs 7/11 (augmentation-level dataset leakage + `unet-splits/` not
  regenerable), deliberately deferred together as a larger task (requires splitting
  by base shape and regenerating all 3 Phase I datasets from scratch). That includes
  pix2pix (3 bugs), img2img (5 bugs, plus 2 more -- a `Gen`/`Disc` class-shadowing bug
  and a `test_pix2pix.py` sys.path bug -- found while verifying the img2img fix),
  denoiser (broken EarlyStopping + a stale unnormalized `__main__`), all 4 plain
  encoder-decoders evaluating on their own training data, dense/CNN callback and
  checkpoint bugs, and several UNet/shared-utils issues (Keras-3-incompatible
  optimizer, non-square CoordConv support, a `unet/test_unet.py` import-ordering bug
  and a stale `CoordConv` test assertion found while verifying that fix, a fragile
  Profile/Midcurve file-pairing scheme, and a `print_best_metrics` KeyError on empty
  history). Confirmed via `python -m pytest image_based/methods/unet/test_unet.py
  image_based/methods/pix2pix/test_pix2pix.py image_based/methods/pix2pix/img2img/test_img2img.py
  image_based/tests/test_legacy_image_based.py -v` (48/48 passing), plus real end-to-end
  training runs for a couple of the encoder-decoders.
- `src/geometry_based/docs/analysis_report.md` -- no code changes applied from it. It was hibernated on
  2026-08-02; that is lifted (author, 2026-12-25): geometry-based work now comes first.
- `src/text_based/docs/analysis_report.md` -- as of 2026-08-02, 6 of the cataloged bugs are
  fixed and verified with synthetic-data checks (real QLoRA training runs are
  impractical to use for verification here): B1 (`run_pipeline.py` called a
  nonexistent `train_enhanced.py`), B3 (MAE/RMSE were asymmetric, letting degenerate
  short predictions score artificially low -- verified via a synthetic case going
  from a "perfect" 0.0 to a correct 3.536), B5 (ported `nemotron3`'s proven MST-style
  graph-repair algorithm into `finetuning/inference.py` -- verified ~50% shorter
  repair connections on a synthetic 3-component case), B6 (a path bug in the same
  `run_pipeline.py`), B8 (`visualize.py` always overwrote a stray file), and B9
  (`data_validator.py`'s BFS seeded at a hardcoded, possibly-unreferenced node 0, no
  index bounds-check). Confirmed via `python -m pytest text_based/tests/test_legacy_text_based.py -v` (44/45 passing; the 1 failure,
  `test_34_nemotron3_results_placeholder_exists`, is pre-existing/unrelated -- the
  whole `nemotron3/results/` directory doesn't exist on disk). Remaining: A1/A2/A3
  (dataset), B2, B4 (config), B7, B10 -- see `TODO.md` for status and, for A1/A2/B2/B4,
  a set of decisions already made 2026-08-02 but not yet executed.

All three flag the same root cause independently: augmented variants (rotate/
scale/translate/mirror) of one base shape are shuffled flatly across
train/test/val instead of being grouped by shape identity, so reported
accuracy metrics likely reflect interpolation rather than generalization.
**Decided 2026-08-02 (not yet executed): split by base-shape identity
(leave-one-shape-out)** -- see `TODO.md`'s "Decided, ready to execute next session"
for the full writeup covering both `image_based` (Bugs 7/11) and `text_based`
(Bugs A1/A2). This affects the validity of headline numbers cited in Research
Context below for all three phases.

## Research Context

- **Phase I** limitation: raster approximation loses exact geometry; post-processing needed to extract clean polylines from bitmaps. Four in-scope variants: Simple AE, Dense AE, CNN AE, Denoising AE.
- **Phase II** (`text_based/`) legacy claims (leaked, not verified under a clean split; do not call it the best performer): QLoRA Qwen2.5-7B reported MAE=0.78, RMSE=1.24, Hausdorff=2.1, PSR=98% on the 100-sample test set; Nemotron-Mini-4B 2-shot PSR=85.7%, topology accuracy=0.83, ~2 GB VRAM. The new text track is NOT RUN.
- **Phase III** (`graph_transformer/`) operates directly on polygon graphs: exact coordinates, branching native. Comprehensive evaluation ongoing (preliminary status); target architecture for future work.
- **Phase III-b** (`finetuned_graph_transformer/`) adds transfer learning from pretrained Graphormer.
- BRep JSON format solves the serialization challenge for branched midcurves via explicit `Lines`/`Segments` topology
- `text_based/data/brep/`: 4 base BRep JSON shapes; `text_based/data/csvs/`: 993-row train/test/val CSV splits
- `text_based/methods/qwen_qlora/`: full pipeline: QLoRA training, inference+repair, evaluation, FastAPI server, geometric metrics (Chamfer, Hausdorff)
- `text_based/methods/nemotron_qlora/`: Nemotron-Mini-4B pipeline: HF SFTTrainer QLoRA, Unsloth-accelerated QLoRA, few-shot prompting

## Publications

- `publications/Midcurve_LaTeX/Main_Paper_MidcurveNN_Comprehensive.tex`: IEEEtran journal paper covering all 3 phases (created May 2026). Single authoritative paper; older per-phase drafts have been removed.
- `publications/Midcurve_LaTeX/Main_Seminar_Midcurve_Presentation.tex`: consolidated Beamer presentation. Short-version files removed; Nemotron and Phase III conceptual slides added.
- `publications/Midcurve_LaTeX/Main_Paper_TopoVal_upgraded.tex`: separate topological validation paper, unrelated to the neural midcurve work.
