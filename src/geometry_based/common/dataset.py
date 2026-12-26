"""Dataset access for the geometry track: gold shapes, seeded synthetic splits, torch featurisation.

Per-vertex features (7): x, y, prev-edge vector (dx,dy), next-edge vector (dx,dy), convex/reflex flag.
Everything is padded to NMAX vertices (boolean mask) and K=12 ground-truth node slots (boolean mask).
"""
import numpy as np

from common import geom
from common import prepare_data as pdata

NMAX = pdata.NMAX
K = 12
FEAT_DIM = 7


def load_gold():
    return pdata.load_gold()


def build_splits(split, n_train=20000, n_val=2000, n_test=1000, seeds=(0, 1, 2), holdout=None):
    """Return dict name -> list of samples. Synthetic data only; real4 is added by the caller.

    split "loso_real" (negative control): train/val = the 3 REAL shapes other than `holdout`
    (each repeated n_train / n_val times; the loader's augmentation makes the copies differ),
    test = the held-out real shape. The reported real4 block then contains 3 seen + 1 unseen shape.
    """
    s_tr, s_va, s_te = seeds
    if split == "loso_real":
        if holdout is None:
            raise ValueError("loso_real needs --holdout I|L|T|Plus")
        gold = load_gold()
        rest = [g for g in gold if g["shape"] != holdout]
        held = [g for g in gold if g["shape"] == holdout]
        if len(rest) != 3 or len(held) != 1:
            raise ValueError("unknown holdout shape %r" % holdout)
        rep = lambda n: [rest[i % 3] for i in range(n)]
        return dict(train=rep(n_train), val=rep(n_val), test=held)
    if split == "iid":
        return dict(train=pdata.make_dataset(n_train, s_tr),
                    val=pdata.make_dataset(n_val, s_va),
                    test=pdata.make_dataset(n_test, s_te))
    if split == "ood_deg4":
        out = dict(train=pdata.make_dataset(n_train, s_tr, allow_deg4=False),
                   val=pdata.make_dataset(n_val, s_va, allow_deg4=False),
                   test_in=pdata.make_dataset(n_test, s_te, allow_deg4=False))
        rng = np.random.default_rng(s_te + 1000)
        test = []
        while len(test) < n_test:
            s = pdata.make_sample(rng, allow_deg4=True)
            if s["deg_max"] == 4:
                test.append(s)
        out["test"] = test
        return out
    if split == "ood_size":
        return dict(train=pdata.make_dataset(n_train, s_tr, max_edges=5),
                    val=pdata.make_dataset(n_val, s_va, max_edges=5),
                    test=pdata.make_dataset(n_test, s_te, min_edges=6, max_edges=7))
    raise ValueError("unknown split %r (iid | ood_deg4 | ood_size)" % split)


def _insert_collinear(prof, nd_unused, rng, p=0.3, max_new=3, budget=None):
    pts = []
    n = len(prof)
    budget = NMAX - n if budget is None else budget
    for i in range(n):
        a, b = prof[i], prof[(i + 1) % n]
        pts.append(a)
        if budget > 0 and rng.random() < p:
            k = min(int(rng.integers(1, max_new + 1)), budget)
            ts = np.sort(rng.uniform(0.1, 0.9, size=k))
            for t in ts:
                pts.append(a * (1 - t) + b * t)
            budget -= k
    return np.asarray(pts)


def featurize(profile, nodes, rng=None, augment=False, rot_aug=False, loop_sizes=None):
    """Return a dict of numpy arrays. Augmentation acts on profile and GT nodes together.

    rot_aug adds a uniform random rotation on top of the 90-degree augmentation (default off).
    loop_sizes: for a shape with holes, the vertex count of each loop inside profile. Previous and next
    edges then stay within a loop, and the convex/reflex flag is taken from the material side.
    """
    prof = np.asarray(profile, dtype=float).copy()
    nd = np.asarray(nodes, dtype=float).copy()
    if augment and rot_aug:
        th = float(rng.uniform(0.0, 2 * np.pi))
        R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        prof, nd = prof @ R.T, nd @ R.T
    if augment:
        k = int(rng.integers(4))
        for _ in range(k):
            prof = np.stack([-prof[:, 1], prof[:, 0]], 1)
            nd = np.stack([-nd[:, 1], nd[:, 0]], 1)
        if rng.random() < 0.5:
            prof[:, 0] *= -1
            nd[:, 0] *= -1
    loops = [prof] if loop_sizes is None else np.split(prof, np.cumsum(loop_sizes)[:-1])
    if augment:
        if rng.random() < 0.5:
            loops = [p[::-1].copy() for p in loops]
        if rng.random() < 0.5:
            spare = NMAX - len(prof)
            for i, p in enumerate(loops):
                loops[i] = _insert_collinear(p, nd, rng, budget=spare)
                spare -= len(loops[i]) - len(p)
        loops = [np.roll(p, int(rng.integers(len(p))), axis=0) for p in loops]
    prof = np.concatenate(loops)
    n = len(prof)
    if n > NMAX or len(nd) > K:
        raise ValueError("shape too large for the models: %d vertices (max %d), %d nodes (max %d)"
                         % (n, NMAX, len(nd), K))
    prof_n, nd_n, centre, he = geom.normalize(prof, nd)
    parts = np.split(prof_n, np.cumsum([len(p) for p in loops])[:-1])
    areas = [geom.signed_area(p) for p in parts]
    outer = int(np.argmax(np.abs(areas)))
    feats = np.zeros((NMAX, FEAT_DIM), dtype=np.float32)
    start = 0
    for i, (p, area) in enumerate(zip(parts, areas)):
        nxt = np.roll(p, -1, axis=0) - p
        prv = p - np.roll(p, 1, axis=0)
        orient = (1.0 if area >= 0 else -1.0) * (1.0 if i == outer else -1.0)
        cr = prv[:, 0] * nxt[:, 1] - prv[:, 1] * nxt[:, 0]
        scale = np.maximum(np.linalg.norm(prv, axis=1) * np.linalg.norm(nxt, axis=1), 1e-12)
        flag = np.where(np.abs(cr) / scale < 1e-6, 0.0, np.sign(cr) * orient)
        feats[start:start + len(p)] = np.concatenate([p, prv, nxt, flag[:, None]], 1)
        start += len(p)
    mask = np.zeros(NMAX, dtype=bool)
    mask[:n] = True
    gt = np.zeros((K, 2), dtype=np.float32)
    gm = np.zeros(K, dtype=bool)
    m = len(nd_n)
    gt[:m] = nd_n
    gm[:m] = True
    return dict(feats=feats, mask=mask, gt=gt, gt_mask=gm, centre=centre, he=he)


try:
    import torch
    from torch.utils.data import Dataset, DataLoader

    class MidcurveDataset(Dataset):
        def __init__(self, samples, augment=False, seed=0, rot_aug=False):
            self.samples = samples
            self.augment = augment
            self.rot_aug = rot_aug
            self.rng = np.random.default_rng(seed)

        def __len__(self):
            return len(self.samples)

        def __getitem__(self, i):
            s = self.samples[i]
            return featurize(s["profile"], s["nodes"], self.rng, self.augment, self.rot_aug, s.get("loop_sizes"))

    def collate(items):
        n = int(max(it["mask"].sum() for it in items))  # trim padding to the longest ring in the batch
        return dict(
            feats=torch.from_numpy(np.stack([it["feats"][:n] for it in items])),
            mask=torch.from_numpy(np.stack([it["mask"][:n] for it in items])),
            gt=torch.from_numpy(np.stack([it["gt"] for it in items])),
            gt_mask=torch.from_numpy(np.stack([it["gt_mask"] for it in items])),
            centre=np.stack([it["centre"] for it in items]),
            he=np.array([it["he"] for it in items]),
        )

    def make_loader(samples, batch_size=128, shuffle=False, augment=False, seed=0, rot_aug=False):
        return DataLoader(MidcurveDataset(samples, augment, seed, rot_aug), batch_size=batch_size,
                          shuffle=shuffle, collate_fn=collate, num_workers=0)
except ImportError:  # pragma: no cover
    torch = None
