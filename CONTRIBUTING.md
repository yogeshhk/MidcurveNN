# Contributing to MidcurveNN

Thank you for your interest in contributing. This is a research project, so contributions that improve correctness, reproducibility, or documentation are especially welcome.

## Getting Started

```bash
# 1. Fork and clone
git clone https://github.com/<your-username>/MidcurveNN.git
cd MidcurveNN

# 2. Create conda environment (recipe not yet tested from scratch)
cd src
conda env create -f environment_genai.yml
conda activate genai

# 3. Only for GPU fine-tuning (Phase II)
pip install transformers "peft>=0.7.0" "trl>=0.7.0" "bitsandbytes>=0.41.0" "accelerate>=0.25.0"
```

## Running Tests

```bash
cd src

# All suites, one pytest process each
python run_all_tests.py

# Per-approach (run from inside the approach folder; the suites cannot share one process)
cd image_based && python -m pytest -q       # Phase I
cd ../geometry_based && python -m pytest -q # Phase III
cd ../text_based && python -m pytest -q     # Phase II

# Benchmark
cd ..
python benchmark.py --approaches geometry text
```

Tests that require optional dependencies (TensorFlow, PyTorch Geometric, GPU) skip automatically when those packages are not available.

## Adding a New Shape

1. Add `<shape>.dat` and `<shape>.mid` to `src/data/raw/` (one `x y` coordinate per line).
2. Add a hand-authored `<shape>.json` to `src/text_based/data/brep/` following the BRep schema in `src/text_based/README.md`.
3. Regenerate the text CSV dataset (from `src/`):
   ```bash
   cd text_based/common/utils && python create_brep_csvs.py
   ```

## Adding a New Neural Network Approach

1. Create `src/<phase>/methods/<method>/`, where `<phase>` is `image_based`, `geometry_based`, or `text_based`.
2. Add `model.py` and register the method in `<phase>/methods/__init__.py`; `<phase>/run.py` is the entry point.
3. Add tests in `src/<phase>/tests/test_<method>.py`.
4. Update the phase-level `README.md` table.

## Code Style

- Python 3.10, PEP 8 formatting.
- Prefer readability over cleverness: this is an academic codebase.
- Add comments only when the **why** is non-obvious.
- Match import conventions of the surrounding file.

## Reporting Issues

Please open a GitHub Issue with:
- Your OS and Python/conda environment (`conda env export`)
- The exact command you ran and the full error output
- Which phase (I / II / III) is affected

## Pull Requests

- One logical change per PR.
- Reference the related issue.
- Include a description of what changed and why.
- All existing tests must pass (skips are OK; new failures are not). `run_all_tests.py` marks the known old failures.
