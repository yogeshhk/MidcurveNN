"""Sequential, resumable training queue for the runs on the fixed generator (tags `fix_*`).

  conda run --no-capture-output -n genai python rerun_queue.py --max-minutes 110
  conda run --no-capture-output -n genai python rerun_queue.py --list

One job at a time, CPU only. A run with metrics.json is skipped; an interrupted one continues from last.pt.
No new run starts after --max-minutes, so the same command also resumes the queue. Order: cheapest first.
"""
import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from methods import runs_dir

EXTRA = {"equi_collapse": ["--lr", "0.002", "--batch-size", "64"], "set_transformer": ["--rot-aug"]}


def jobs():
    """(model, split, n_train, seed) in run order."""
    both = ("set_transformer", "equi_collapse")
    out = [(m, "iid", 500, s) for m in both for s in (0, 1, 2)]
    out += [(m, "iid", 2000, s) for m in both for s in (0, 1, 2)]
    out += [(m, split, 2000, 0) for split in ("ood_deg4", "ood_size") for m in both]
    # negative control: train on three real shapes, test on the fourth ("loso_real:<held-out shape>")
    out += [(m, "loso_real:" + h, 500, 0) for m in both for h in ("I", "L", "T", "Plus")]
    out += [("set_transformer", "iid", 8000, s) for s in (0, 1, 2)]
    out += [("equi_collapse", "iid", 8000, 0)]
    out += [(m, split, 2000, s) for s in (1, 2) for split in ("ood_deg4", "ood_size") for m in both]
    out += [("equi_collapse", "iid", 8000, s) for s in (1, 2)]
    out += [(m, split, 8000, s) for s in (0, 1, 2) for split in ("ood_deg4", "ood_size") for m in both]
    return out


def tag(n, seed):
    return "fix_n%d_e80_s%d" % (n, seed)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--max-minutes", type=float, default=110.0, dest="max_minutes")
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--list", action="store_true", help="print the state of every run and exit")
    a = p.parse_args()
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="-1", PYTHONUNBUFFERED="1")
    t0 = time.time()
    for model, split, n, seed in jobs():
        name = "%s %s n%d seed %d" % (model, split, n, seed)
        split, _, holdout = split.partition(":")
        run_tag = tag(n, seed) + ("_" + holdout if holdout else "")
        rd = os.path.join(runs_dir(model), "%s__%s" % (split, run_tag))
        done = os.path.exists(os.path.join(rd, "metrics.json"))
        if a.list or done:
            print("DONE   " if done else "PENDING", name, flush=True)
            continue
        if (time.time() - t0) / 60 > a.max_minutes:
            print("STOP: time budget used, next would be", name, flush=True)
            return 0
        print("START  ", name, "at %.1f min" % ((time.time() - t0) / 60), flush=True)
        cmd = [sys.executable, "run.py", "train", "--model", model, "--split", split, "--tag", run_tag,
               "--epochs", "80", "--n-train", str(n), "--n-val", "1000", "--seed", str(seed), "--resume",
               "--threads", str(a.threads)] + EXTRA[model] + (["--holdout", holdout] if holdout else [])
        r = subprocess.run(cmd, cwd=HERE, env=env)
        if r.returncode != 0:
            print("FAILED ", name, "exit", r.returncode, flush=True)
            return r.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
