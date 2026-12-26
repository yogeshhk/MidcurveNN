# Smoke test on golden variants: status (2026-12-25, done for everything that can run in `genai`)

Smoke runs only check that code runs. Scores mean nothing and are not results. Slow methods were run on 2 to 3 samples
only (author, 2026-12-25).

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
| Image | pix2pix/img2img (legacy PyTorch) | pass | pass | 3 samples, CPU, 23 s |
| Image | old Keras versions, Kaggle notebooks | blocked | blocked | TensorFlow not in `genai` |
| Geometry | classical | none | pass | |
| Geometry | set_transformer, equi_collapse | pass | pass | CPU |
| Geometry | graph_transformer (old) | pass | pass | 3 samples, CPU, 16 s |
| Geometry | finetuned_graph_transformer (old) | pass | pass | random start weights, not the pretrained ones; trained on 75 rows (then 3), inference on 3; CPU |
| Geometry | gnn_encoder_decoder | n/a | n/a | stub, raises NotImplementedError |
| Text | lmstudio_prompt | none | pass | 10 rows, `qwen/qwen3-1.7b`, 1 to 6 s per row; parsed 6 of 10 in `json`, 0 of 10 in `mcv2` (see below) |
| Text | fewshot_prompt | none | pass | 3 rows, SmolLM2 on CPU, about 9 s per row; 2 of 3 parsed |
| Text | qwen_qlora, nemotron_qlora (enhanced) | pass | pass | SmolLM2 stand-in, 2 steps on GPU, adapter loaded for 3 rows; output not parseable, as expected after 2 steps |
| Text | old qwen_qlora and nemotron_qlora scripts | pass | pass | SmolLM2 stand-in, 3 rows, GPU; `train.py` and `inference.py` only; output not parseable |
| Text | code_t5, ludwig (notebooks) | blocked | blocked | model not cached; ludwig not installed |
| Text | manual_prompt | n/a | n/a | hand-run prompts, no model code |

Test suites (`run_all_tests.py`, after all changes): no new failures. Four suites fail only in the known old ways
(text `test_34`, `graph_transformer`, `finetuned_graph_transformer`, `test_metrics.py` import error). TensorFlow tests
are skipped. The stand-in proves the code path only: the real Qwen and Nemotron models have not been loaded.

### Why the local LLM was slow and did not parse

- Empty answer: Qwen3's thinking used 510 of the 512 allowed tokens. Now switched off with `/no_think`.
- Bad labels: the format text said `v<k>`, and the model copied `v<1>` literally. It now says `v0`, numbered from 0.
- No examples: fold `all` has no training rows, so `--shots 1` gave none. Use `--fold default`.
- About 100 s per row: not the prompt. The same row, with thinking on, took 12 s when repeated. Most likely other smoke
  jobs were sharing the machine or the model was still loading (not proven).
- Still 0 of 10 in `mcv2`: the text is now well formed, but this 1.7B model lists edges to vertices that do not exist,
  and the decoder rejects the whole answer. The decoder was left strict on purpose; use `--format json` with this model.

## Changes made

Second session (all run):
- `lmstudio_prompt/model.py`: thinking off for model ids containing `qwen3`. `common/prompts.py`: `mcv2` wording above.
- `finetuned_graph_transformer/test.py`: tensor and NumPy mix in the scaling back to real units.
- old `qwen_qlora/train.py`: arguments moved to `SFTConfig`, as the installed TRL needs.
- `src/bench/smoke_golden.py`: `SMOKE_LIMIT`; for the old text scripts, 64 new tokens and flash attention off.

First session:

- `src/bench/make_variants.py`: `--out`; also writes `geometry.jsonl` and `text.jsonl`. Run and checked.
- `src/bench/smoke_golden.py`: new.
- `src/geometry_based/methods/finetuned_graph_transformer/model.py`: `input_edges` given the 5 dimensions Graphormer
  expects, and coordinate bins reduced so node ids stay below `num_atoms`. Now run: training and inference pass.

## What remains

- Runs with the real models: need the downloads below. The old Qwen script's default `USE_FLASH_ATTENTION_2 = True`
  needs the `flash_attn` package, which was switched off for the smoke run; set it to False in its `config.py` first.
- Blocked: Keras versions and Kaggle notebooks (TensorFlow), code_t5 (model), ludwig (package).
- CPU only since 2026-12-26 (author): set `CUDA_VISIBLE_DEVICES=-1`. The runs marked GPU above were made before that
  and have not been repeated on the CPU.
- Old text scripts, on the CPU with the SmolLM2 stand-in and `SMOKE_LIMIT=3`:

| Script | State |
|---|---|
| nemotron `evaluate.py` | pass, 3 rows, 750 s; output not parseable, as expected |
| nemotron `fewshot_prompter.py` | model loads; stopped during the first row, no verdict |
| nemotron `hf_sft_trainer.py`, `unsloth_trainer.py`, `train_unsloth.py`, `run_demo.py` | not run; the trainers use 4-bit loading and an 8-bit optimiser, which may not work on a CPU |
| qwen `data_validator.py`, `evaluate.py`, `error_analysis.py`, `model_server.py` | not run |

  Example: `Invoke-Smoke script text_based/methods/nemotron_qlora fewshot_prompter.py`. `smoke_golden.py` now keeps the
  picture grids of these scripts inside the run folder, and tests `model_server.py` in-process without a network port
  (this server check has not been run yet).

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

# slow methods: 3 samples each
$env:SMOKE_LIMIT="3"

# CPU (GPU hidden)
$env:CUDA_VISIBLE_DEVICES="-1"
Invoke-Smoke img2img
Invoke-Smoke graph_old
Invoke-Smoke finetuned_old

# text; --max-rows stands for run.py's --n, which "conda run" swallows
$ds = "data/variants/smoke/text_dataset.jsonl"
Invoke-Smoke text eval --model fewshot_prompt --model-id HuggingFaceTB/SmolLM2-135M-Instruct --fold default --split test --shots 1 --max-rows 3 --max-tokens 64 --dataset $ds --tag golden
Invoke-Smoke text eval --model lmstudio_prompt --model-id qwen/qwen3-1.7b --format json --fold default --split test --shots 1 --max-rows 10 --max-tokens 1024 --dataset $ds --tag golden_json

# GPU
Remove-Item Env:CUDA_VISIBLE_DEVICES
foreach ($m in "qwen_qlora", "nemotron_qlora") {
  Invoke-Smoke text train --model $m --model-id HuggingFaceTB/SmolLM2-135M-Instruct --fold default --max-steps 2 --confirm-gpu --dataset $ds --tag golden
  Invoke-Smoke text eval --model $m --model-id HuggingFaceTB/SmolLM2-135M-Instruct --adapter-dir "text_based/methods/$m/enhanced/runs/smoke__golden/${m}__golden" --fold default --split test --max-rows 3 --max-tokens 64 --dataset $ds --tag golden
}

# old text scripts (their Config is pointed at the smoke CSVs and SmolLM2)
Invoke-Smoke script text_based/methods/qwen_qlora train.py --smoke_test
Invoke-Smoke script text_based/methods/qwen_qlora inference.py --num_samples 2
Invoke-Smoke script text_based/methods/nemotron_qlora train.py
Invoke-Smoke script text_based/methods/nemotron_qlora inference.py --single
```

Then run the suites: `conda run -n genai python run_all_tests.py`.

With `--fold all` there are no training rows, so the text baselines and shots are empty; use `--fold default` for
shots (15 test rows).

Already passed, to repeat if wanted:
`Invoke-Smoke image train --model unet --tag golden --epochs 1 --steps 25 --bs 4` (then `eval ... --tta`), and
`Invoke-Smoke geometry train --model set_transformer --tag golden --epochs 2 --batch-size 16 --threads 2`.
