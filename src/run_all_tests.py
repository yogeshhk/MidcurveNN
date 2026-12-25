"""Run every test suite of MidcurveNN, one pytest process per suite, and print a table.

    cd src
    conda run -n genai python run_all_tests.py            # approach suites + method-local legacy suites
    conda run -n genai python run_all_tests.py --approach image_based
    conda run -n genai python run_all_tests.py --no-legacy-methods

Why separate processes: each approach has its own `common` and `methods` packages, and several old scripts define
generic module names (config, utils), so suites cannot share one interpreter. Known failures that predate the
2026-11-03 reorganisation are listed in proposal/08_REORG_PLAN.md (baseline table) and in KNOWN below.

Exit status: 1 if any suite has a failure or error that is not in KNOWN, else 0. A suite that fails only in known
ways is printed with the mark "[KNOWN old failure]".
"""
import argparse
import os
import re
import subprocess
import sys

SRC = os.path.dirname(os.path.abspath(__file__))

# (approach, target relative to the approach folder, kind)
SUITES = [
    ("image_based", "tests", "approach"),
    ("geometry_based", "tests", "approach"),
    ("text_based", "tests", "approach"),
    ("image_based", "methods/unet/test_unet.py", "method"),
    ("image_based", "methods/pix2pix/test_pix2pix.py", "method"),
    ("image_based", "methods/pix2pix/img2img/test_img2img.py", "method"),
    ("image_based", "methods/simple_encoder_decoder/test_simple_encoderdecoder.py", "method"),
    ("image_based", "methods/cnn_encoder_decoder/test_cnn_encoderdecoder.py", "method"),
    ("image_based", "methods/dense_encoder_decoder/test_dense_encoderdecoder.py", "method"),
    ("image_based", "methods/denoiser_encoder_decoder/test_denoiser_encoderdecoder.py", "method"),
    ("geometry_based", "methods/graph_transformer/test_graph_transformer.py", "method"),
    ("geometry_based", "methods/finetuned_graph_transformer/test_finetuned_graph_transformer.py", "method"),
    ("text_based", "methods/qwen_qlora/test_metrics.py", "method"),
]


# Failures that predate the 2026-11-03 reorganisation: (approach, target) -> names expected in pytest's
# FAILED / ERROR summary lines.
KNOWN = {
    ("text_based", "tests"): ["test_34_nemotron3_results_placeholder_exists"],
    ("image_based", "methods/cnn_encoder_decoder/test_cnn_encoderdecoder.py"): ["test_04_input_shape_is_128"],
    ("geometry_based", "methods/graph_transformer/test_graph_transformer.py"): [
        "test_12_loss_positive_not_nan", "test_13_chamfer_zero_for_identical"],
    ("geometry_based", "methods/finetuned_graph_transformer/test_finetuned_graph_transformer.py"): [
        "test_04_forward_coords_shape", "test_05_forward_adj_shape", "test_06_loss_computable",
        "test_07_loss_decreases_with_perfect_coords"],
    ("text_based", "methods/qwen_qlora/test_metrics.py"): ["methods/qwen_qlora/test_metrics.py"],  # import error
}


def run(approach, target):
    cmd = [sys.executable, "-m", "pytest", target, "-q", "-p", "no:cacheprovider", "-rfE"]
    p = subprocess.run(cmd, cwd=os.path.join(SRC, approach), capture_output=True, text=True, errors="replace")
    out = (p.stdout or "") + (p.stderr or "")
    lines = out.splitlines()
    tail = [ln for ln in lines if re.search(r"\b(passed|failed|error|errors|skipped)\b", ln)]
    res = tail[-1].strip("= ").strip() if tail else "no result line (exit %d)" % p.returncode
    bad = [ln.split(" - ")[0].strip() for ln in lines if ln.startswith(("FAILED ", "ERROR "))]
    return res, p.returncode, bad


def only_known(approach, target, code, bad):
    """True if every FAILED / ERROR line of a failed suite is a known old one."""
    names = KNOWN.get((approach, target), [])
    # pytest exit 1 = test failures, 2 = interrupted (collection error); anything else is never "known".
    return code in (1, 2) and bool(bad) and all(any(ln.endswith(n) for n in names) for ln in bad)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--approach", default=None)
    ap.add_argument("--no-legacy-methods", action="store_true")
    a = ap.parse_args()
    new_failures = 0
    for approach, target, kind in SUITES:
        if a.approach and approach != a.approach:
            continue
        if a.no_legacy_methods and kind == "method":
            continue
        res, code, bad = run(approach, target)
        mark = ""
        if code != 0:
            if only_known(approach, target, code, bad):
                mark = "  [KNOWN old failure]"
            else:
                mark = "  [FAILED]"
                new_failures += 1
        print("%-15s %-75s %s%s" % (approach, target, res, mark), flush=True)
        if mark == "  [FAILED]":
            for ln in bad:
                print("    " + ln.encode("ascii", "replace").decode())
    print("Suites with new failures: %d" % new_failures)
    return 1 if new_failures else 0


if __name__ == "__main__":
    sys.exit(main())
