# Smoke test on golden variants: status (2026-12-25, stopped; rest deferred by the author)

Smoke runs only check that code runs. Scores mean nothing and are not results.

## Data

Generated (git-ignored) with `python src/bench/make_variants.py --per-shape 150 --out src/data/variants/n150`:
43 shapes x 150 = 6450 variants (train 4650, val 900, test 900; split by shape). Before this, `src/data/variants/`
held 50 per shape (2150); it was left as it was.

| Modality | Where (under `src/data/variants/n150/`) | Count |
|---|---|---|
| Image | `image/<split>/` profile and midcurve PNG pairs | 6450 pairs |
| Geometry | `geometry.jsonl` (points and lines) | 6450 |
| Text | `text.jsonl` (B-rep layout) | 6450 |

Checked on all rows: every profile loop closed (last point joined to the first), no zero-length line, ids match,
midcurve scaled like the profile, 6450 distinct profiles. A sheet of eight samples looked right.

- Images are fitted to the frame, so only mirroring and rotation differ between them, not scale or translation.
- To look at: `Rectw2Holes` shows a small gap between the middle bar and one wall, while its midcurve crosses it.
- The tracks' own `prepare` steps still use only the four shapes of `data/raw`.

The smoke data is 100 rows per modality (70/15/15) in `src/data/variants/smoke/`. Model limits reduce the shapes:
image 43 of 43, geometry 29 (one loop, padding limits), graph_old 33, text 28 (one loop, at most 24 vertices),
old text CSV 25 (at most 16 vertices).

## Results per method

Driver: `src/bench/smoke_golden.py` (redirects data and run folders; outputs in `runs/smoke__golden/`).

| Track | Method | Train | Inference | Note |
|---|---|---|---|---|
| Image | skeleton, simple_ae, dense_ae, cnn_ae, denoiser_ae, unet, pix2pix | pass | pass (with TTA) | GPU |
| Image | pix2pix/img2img (legacy PyTorch) | not run | not run | data ready |
| Image | old Keras versions, Kaggle notebooks | blocked | blocked | TensorFlow not in `genai` |
| Geometry | classical | none | pass | |
| Geometry | set_transformer, equi_collapse | pass | pass | CPU |
| Geometry | graph_transformer (old) | pass | partly | stopped while drawing per-shape predictions; needs `CUDA_VISIBLE_DEVICES=-1` on CPU |
| Geometry | finetuned_graph_transformer (old) | not re-run | not run | failed on first batch; fix below is untested |
| Geometry | gnn_encoder_decoder | n/a | n/a | stub, raises NotImplementedError |
| Text | lmstudio_prompt | none | pass | 2 rows, `qwen/qwen3-1.7b`; about 100 s per row, neither output parsed |
| Text | fewshot_prompt | none | not run to the end | stopped before the first row finished (SmolLM2 on CPU) |
| Text | qwen_qlora, nemotron_qlora (enhanced) | not run | not run | can use SmolLM2 as a stand-in |
| Text | old qwen_qlora and nemotron_qlora scripts | not run | not run | driver command `script` |
| Text | code_t5, ludwig (notebooks) | blocked | blocked | model not cached; ludwig not installed |
| Text | manual_prompt | n/a | n/a | hand-run prompts, no model code |

Test suites: not run after these changes.

## Changes made

- `src/bench/make_variants.py`: `--out`; also writes `geometry.jsonl` and `text.jsonl`. Run and checked.
- `src/bench/smoke_golden.py`: new.
- `src/geometry_based/methods/finetuned_graph_transformer/model.py`: `input_edges` given the 5 dimensions Graphormer
  expects, and coordinate bins reduced so node ids stay below `num_atoms`. Untested.

## Models that need the author's yes before download (sizes approximate, check licences)

| Model | Size | Used by |
|---|---|---|
| `Qwen/Qwen2.5-Coder-1.5B-Instruct` (Apache-2.0) | 3 GB | default of fewshot_prompt and qwen_qlora |
| `nvidia/Nemotron-Mini-4B-Instruct` (NVIDIA licence) | 8 GB | default of nemotron_qlora |
| `Qwen/Qwen2.5-Coder-7B-Instruct` (Apache-2.0) | 15 GB | default of the old qwen_qlora scripts |
| `clefourrier/graphormer-base-pcqm4mv2` | 0.2 GB | finetuned_graph_transformer pretrained weights |
| CodeT5 (`Salesforce/codet5-*`) | 0.5 to 2 GB | code_t5 notebooks |

Cached already and enough for smoke runs: `HuggingFaceTB/SmolLM2-135M-Instruct`, `unsloth/gemma-3-270m-it`.

## Resume

PowerShell, from `src/`:

```
$env:HF_HUB_OFFLINE=1; $env:PYTHONUNBUFFERED=1; $env:MPLBACKEND="Agg"
$run = "conda", "run", "--no-capture-output", "-n", "genai", "python", "bench/smoke_golden.py"
function Invoke-Smoke { & $run[0] $run[1..($run.Length-1)] @args }

# only if src/data/variants is missing
conda run -n genai python bench/make_variants.py --per-shape 150 --out data/variants/n150
Invoke-Smoke data

# CPU (GPU hidden)
$env:CUDA_VISIBLE_DEVICES="-1"
Invoke-Smoke img2img
Invoke-Smoke graph_old
Invoke-Smoke finetuned_old

# text; --max-rows stands for run.py's --n, which "conda run" swallows
$ds = "data/variants/smoke/text_dataset.jsonl"
Invoke-Smoke text eval --model fewshot_prompt --model-id HuggingFaceTB/SmolLM2-135M-Instruct --fold all --split test --max-rows 10 --max-tokens 128 --dataset $ds --tag golden
Invoke-Smoke text eval --model lmstudio_prompt --model-id qwen/qwen3-1.7b --fold default --split test --shots 1 --max-rows 15 --dataset $ds --tag golden

# GPU
Remove-Item Env:CUDA_VISIBLE_DEVICES
Invoke-Smoke text train --model qwen_qlora --model-id HuggingFaceTB/SmolLM2-135M-Instruct --fold default --max-steps 5 --confirm-gpu --dataset $ds --tag golden
Invoke-Smoke text train --model nemotron_qlora --model-id HuggingFaceTB/SmolLM2-135M-Instruct --fold default --max-steps 5 --confirm-gpu --dataset $ds --tag golden
# then "text eval --model <same> --model-id <same> --adapter-dir <run folder under its runs/smoke__golden>"

# old text scripts (their Config is pointed at the smoke CSVs and SmolLM2)
Invoke-Smoke script text_based/methods/qwen_qlora train.py --smoke_test
Invoke-Smoke script text_based/methods/nemotron_qlora train.py
```

Then run the suites: `conda run -n genai python run_all_tests.py`.

With `--fold all` there are no training rows, so the text baselines and shots are empty; use `--fold default` for
shots (15 test rows).

Already passed, to repeat if wanted:
`Invoke-Smoke image train --model unet --tag golden --epochs 1 --steps 25 --bs 4` (then `eval ... --tta`), and
`Invoke-Smoke geometry train --model set_transformer --tag golden --epochs 2 --batch-size 16 --threads 2`.
