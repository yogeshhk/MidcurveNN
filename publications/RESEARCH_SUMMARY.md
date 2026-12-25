# Research summary: computing midcurves, 2010 to 2026

Working notes for later papers: what was tried, what worked, what did not, why, and what is still open.
Written 2026-12-25 from the author's papers, their LaTeX sources and the result files in this repo.

**How to read the numbers.** Each number names its source, and carries one of these labels:

| Label | Meaning |
|---|---|
| CLEAN | Measured by the new tracks, with training and test data separated as stated. Read the limits beside it |
| POSE | Clean code, but the test shapes are new poses of the same four training shapes. Interpolation only |
| LEAKED | Rotated, shifted or mirrored copies of the same shapes were in both training and test data. Do not quote as a result |
| UNVERIFIED | Printed in a paper or article, with no reproducible run behind it in this repo |

Short names for sources: `RESULTS_image`, `RESULTS_graph`, `RESULTS_gdl` and `RESULTS_text` are the files in
[`src/proposal/`](../src/proposal/). Papers are cited by short name and listed at the end.

## The findings in brief

- The problem is stable: closed thin 2D profile in, clean branched centre line out. The *framing* moved from geometry
  rules (2010 to 2017), to images (2019 to 2025), to text (2023 to 2026), and back to geometry (2026).
- No learned method has yet been shown to work on a kind of shape it did not learn from.
- A Voronoi rule with no learning is exact on the four real shapes used so far, so those shapes cannot show that
  learning helps.
- EquiCollapse is the strongest learned result, on synthetic right-angled tree shapes only, with one seed.
- "Voronoi medial axis plus spur cleanup" is not new as an idea. Pruning was already in the author's 2010 survey, and
  Boussuge and Marc (2021) already repair medial axis ends and connections with a network. A next paper must rest on
  something more specific.
- The 43 approved golden shapes are the most valuable new asset, because they hold curves, holes and slanted walls. They
  need a written midcurve convention before they can judge any method.

## The problem, and how its framing evolved

A **midcurve** is the centre line of a thin 2D shape, clean enough to use in engineering analysis. It differs from the
**medial axis** (the centres of all largest inscribed circles), which grows extra branches into every corner. The main use
is **midsurfaces**: sweeping a profile's midcurve gives the midsurface of a thin-walled part (EwC 2016, JCISE 2016).

| Period | Framing | Reason given in the papers |
|---|---|---|
| 2010 survey | Which family of methods extracts a skeleton? | No single method is robust as shapes grow complex |
| 2014, 2017 | Cut the polygon into simple pieces, draw each piece's midcurve, join them | Medial, chordal and straight skeletons leave gaps and extra branches |
| 2019 to 2022 | Picture in, picture out | Rules do not scale to all shapes. Input and output sizes vary, and padding with (0, 0) is wrong because (0, 0) can be a real point |
| 2023 to 2026 | Text in, text out: "graph summarisation" | Pictures lose exact coordinates; language models accept any length |
| 2026 | Graph in, graph out | Exact coordinates and branches are native to a graph |

**The definition also moved, and this matters.**

- IJCAET 2017 says no formal definition of a midcurve exists.
- CAD&A 2022 gives one: curve pieces, each from a pair of close, non-adjacent edges, forming a closed and connected
  set that keeps the shape's homotopy (its pieces and loops).
- ICONIEA 2024 and the 2026 comprehensive draft ask that every point be equidistant from the walls.
- The bend rule approved with the golden data (below) breaks strict equidistance near a sharp bend, on purpose.

So the next paper cannot copy an older definition. It needs its own, matching the golden data.

## Approaches tried

### Classical geometry

**Decomposition (ETES 2014, IJCAET 2017).** Improves Bayazit's convex decomposition, then applies a table of rules for
triangles and four-sided pieces, then extends and joins the pieces.

| | |
|---|---|
| Worked | Connected, mostly branch-free midcurves on letters and on profiles taken from other papers (IJCAET 2017, shown as pictures) |
| Did not | Curves are cut into straight facets, so the output is approximate. Holes need an added bridge line, and several holes make that choice hard. Both limits are stated in IJCAET 2017 |
| Later verdict | CAD&A 2022: reasonable on simpler shapes, but rules limit how far it scales |
| Evidence gap | No numbers. Neither paper reports a distance, a success rate or a timing |

It feeds the midsurface work: JCISE 2016 and EwC 2016 use this midcurve inside each cell, then join patches at interface
cells. The **join** was the hard part there too.

**Voronoi rule** ([`classical_voronoi`](../src/geometry_based/methods/classical_voronoi/)). Voronoi diagram of boundary
samples, short branches pruned, near junctions merged, straight lines refitted, ends extended to the wall.

| Test | Correct graph within a quarter wall width | Source |
|---|---|---|
| Four real shapes | 4 of 4, distance 0 | `RESULTS_graph`, CLEAN |
| Synthetic right-angled shapes, corrected labels | 0.862 | `RESULTS_gdl`, CLEAN |
| Same, rotated 5 to 45 degrees | 0.880 | `RESULTS_gdl`, CLEAN |
| Same, wall noise of 0.01 of the width | 0.293 | `RESULTS_gdl`, CLEAN |
| Same, wall noise of 0.05 of the width | 0.073 | `RESULTS_gdl`, CLEAN |

**Why noise hurts it, and why this is the best opening for a new paper.** At the smallest noise level the position is
still within tolerance for 0.787 of shapes, while the number of points is right for only 0.323
(`equi_collapse/runs/extended_metrics.json`). The line is mostly in the right place; the *cleanup* fails.

One cause can be seen in the code, though it has not been tested. The rule takes the shortest profile edge as the wall
width and scales every tolerance from it. The noise test splits the walls into short pieces, so the assumed width
shrinks and the tolerances with it. Any faceted curve would trigger the same fault. Part of the noise loss may therefore
be a repairable setting, not a limit of the method.

**Image skeleton with no learning.** Pixel F1 0.850, correct topology 0.09 (`RESULTS_image`, POSE). It finds the line and
fails on spurs.

### Image based

| Model | Pixel F1 | Topology correct | Source |
|---|---|---|---|
| Skeleton, no learning | 0.850 | 0.09 | `RESULTS_image`, POSE |
| One-layer encoder-decoder (2019 to 2022 design) | 0.722 | 0.10 | `RESULTS_image`, POSE |
| Deeper dense network | 0.556 | 0.20 | `RESULTS_image`, POSE |
| Denoising network | 0.997 | 0.90 | `RESULTS_image`, POSE |
| Convolutional with skip connections | 0.999 | 0.99 | `RESULTS_image`, POSE |
| Pix2Pix | 0.999 | 0.96 | `RESULTS_image`, POSE |
| UNet | 0.999 | 0.98 | `RESULTS_image`, POSE |

**Worked:** convolution. A dense layer has no notion of neighbouring pixels. The re-measured order (convolutional best, deeper
dense worse than one layer) agrees with ICCCIT 2025, although that paper's own figures are LEAKED.

**Did not work, or not shown:**

- *Clean output.* CAD&A 2022 itself reports stray pixels and calls the result not yet usable. A picture still has to be
  turned back into lines, and no such step was evaluated.
- *New shapes.* The leave-one-shape-out runs were never finished (`RESULTS_image`).
- *Ranking the good models.* Four of them reach 0.997 to 0.999, so this test is too easy to separate them.
- *Pixel scores alone.* UNet with plain cross-entropy keeps F1 0.999 while topology falls to 0.80 (`RESULTS_image`, POSE).
  Always report topology.

### Text based

| Trial | Outcome | Source |
|---|---|---|
| Few-shot prompt: L, I, Plus as examples, T as the question | Of the October 2023 answers, only GPT-4's is judged correct in the paper | ICONIEA 2024, UNVERIFIED, one try each |
| The same test, December 2023 | Claude right on T, then wrong on Plus | Medium 2023, UNVERIFIED, one try each |
| Fine-tuned CodeT5-small | Output far from the truth | LLM manuscript and Medium 2024, UNVERIFIED |
| Nemotron 3 Nano 4B, prompt only | Valid JSON, but an L collapsed to one line | Medium 2026, UNVERIFIED, one shape |
| Fine-tuned Qwen: MAE 0.78, parse rate 98 percent | Do not quote | `RESULTS_text`, LEAKED |
| "Nemotron": parse rate 85.7 percent, topology 0.83 | Do not quote. The repo's own article says the model was `gemma-2b-it`, on 7 shapes | [`nemotron3_midcurve_blog.md`](MediumBlogs/nemotron3_midcurve_blog.md), LEAKED |
| New text track | Built, **not run**; no result exists | `RESULTS_text` |

**Worked:** the B-rep text format (`Points`, `Lines`, `Segments`). It can hold branches and holes, which a point list cannot.
**Did not work:** the geometry itself. The articles find the same pattern: right format, wrong shape.

**A flaw to fix before reuse.** In the published few-shot prompt, the L example's answer has an extra line that runs back
over the previous one. The models were shown a faulty example.

### Learned graph models

| Model | What happened | Source |
|---|---|---|
| Graph Transformer (2026, first version) | Rough positions, connections at chance: adjacency loss 1.13 to 1.18 | `graph_transformer/results/metrics.csv`, LEAKED |
| Set transformer: predicts points, a rule connects them | 0.893 correct (published labels); 0.920 on corrected labels | `RESULTS_graph`, `RESULTS_gdl`, CLEAN |
| Same model, input rotated 15 degrees | Falls to 0.007; training with rotations restores it to 0.880 | `RESULTS_gdl`, CLEAN |
| EquiCollapse: marks key cells of a triangulation, contracts the rest | See the next table | `RESULTS_gdl`, CLEAN |

**Why the first one failed.** Mostly faults in the set-up, not proof that graphs cannot learn connections. The
[analysis report](../src/geometry_based/docs/analysis_report.md) lists wrong true connections for T and Plus, no matching
between predicted and true points, and a loss that mixed the shapes in a batch. Do not cite it as evidence about graph
networks in general.

**What fixed it.** Predict the points, then derive the connections: with the true points, a spanning tree inside the
polygon restores every edge (`RESULTS_graph`). This holds only for shapes **without holes**, since a tree has no loops.

| Test (corrected labels unless noted) | Voronoi rule | Set transformer with rotations | EquiCollapse |
|---|---|---|---|
| Synthetic, same family | 0.862 | 0.896 | 1.000 |
| Four-way junctions, none in training | 0.841 (needs no training) | 0.798 | 1.000 |
| Larger shapes than in training (published labels) | not run | 0.293 | 0.836 |
| 500 training shapes (published labels, ceiling about 0.90) | not trained | 0.299 | 0.901 |
| Wall noise 0.01 | 0.293 | 0.000 | 0.683 |
| Wall noise 0.05 | 0.073 | 0.000 | 0.217 |

All from `RESULTS_gdl` and the `metrics.json` files. Limits that must travel with this table:

- one seed, so no spread;
- the generator's label fault (about 10 percent of samples) was present in every run; it is now fixed but the runs were not
  repeated;
- only right-angled, hole-free tree shapes;
- the noise column compares against a rule whose width setting is suspect, as explained above.

## Which claims are sound

| Claim | Verdict |
|---|---|
| The medial axis has corner branches that a midcurve must not have | Sound; standard, and the author's papers cite Ramanathan and Gurumoorthy 2004 for it |
| Fixed-size inputs and padding suit polygons badly | Sound as reasoning. Too strong if read as "sequence models cannot do it" |
| Graph networks are unsuitable because graphs carry only connections (LLM papers) | Out of date. The author's own graph results contradict it |
| Convolution beats dense layers on this picture task | Sound for these four shapes (POSE) |
| Convolution cut the average loss tenfold (ICCCIT 2025) | LEAKED; quote the direction only |
| One-layer network "learns the function reasonably well" (CAD&A 2022) | Weak. No held-out shapes, and today it scores below a skeleton with no learning |
| Training losses -17.6 and -8.3 (viXra 2019, CAD&A 2022) | Not valid as printed. Binary cross-entropy cannot be negative for targets between 0 and 1. The later row is also worse, under a caption that says improvement |
| The 2017 method is cleaner than earlier methods | UNVERIFIED: pictures only |
| GPT-4 "very effective" (ICONIEA 2024) | UNVERIFIED: one shape, one try |
| UNet is the best image model | Not shown: a tie |
| EquiCollapse is robust to rotation and needs little data | Sound inside its synthetic family |
| EquiCollapse beats the rule on noise | Provisional, until the rule's width setting is repaired |
| Any learned method works on new kinds of shape | **Not shown by any experiment** |
| Text figures in the comprehensive draft | LEAKED or without a source. That draft is marked do not submit |

## Prior work

### Cited in the author's papers

| Theme | Works |
|---|---|
| Medial axis | Blum 1967; Attali and others 2004 |
| Voronoi skeletons and pruning (2010 survey) | Brandt and Algazi 1992; Ogniewicz; Amenta and others; Dey and Zhao; Giesen and others 2009 (scale axis) |
| Thinning | Lam and others 1992 |
| Straight skeleton, chordal axis | Haunert and Sester 2004; Quadros 2008 |
| Polygon decomposition | Bayazit 2013; Keil and Snoeyink; Lien and Amato 2006; Rocha 1999; Zou and Yan 2001 |
| Midcurve and midsurface | Rezayat; Fischer and others 1999; Ramanathan and Gurumoorthy 2004; Sheen and others 2010; Woo 2014 |
| Learned skeletons from images | Shen and others 2016, 2017; Zhao and others 2018 (Hi-Fi); Wang and others 2018 (DeepFlux); Panichev and Voloshyna 2019 |
| Graphs as text | Fatemi and others 2023 |

**Do not reuse without checking.** In the unpublished LLM manuscript, the entries for Shen, Zhou and Zeng 2021, Wang, Zhou,
Wang and Liu 2023, and Rodas, Neumann and Wimmer 2020 could not be confirmed and may not exist. `Midcurve_LaTeX/references.bib` also
holds wrong details for some entries, so check each one against its DOI.

### Closest work a next paper must face

| Work | What it does | Why it matters here |
|---|---|---|
| [Boussuge and Marc 2021](https://doi.org/10.5281/zenodo.5559223) (read) | Voronoi medial axis; a network redraws only the ends and connections as small pictures. Its training shapes come from thickening a known skeleton | Same diagnosis (ends and connections are the problem), same hybrid idea, same data trick. It states limits on mask direction, position and size, and stray marks, and scores nothing numerically in its results section |
| [ConvPSNet 2025](https://doi.org/10.1145/3757376.3771414) (read) | Picture network that outputs a pruned skeleton from a noisy shape; 2,928 pairs; F1 0.798 on its own data | Learned pruning exists. It outputs pixels, not a graph, and says converging branches at junctions are weak |
| [Rong and Ju 2023](https://doi.org/10.1111/cgf.14902) (not read) | Variational pruning of planar medial axes | A modern pruning baseline to compare with |
| [Giesen and others 2009](https://doi.org/10.1145/1542362.1542388), [Ogniewicz and Kubler 1995](https://doi.org/10.1016/0031-3203(94)00105-U), [Bai and others 2007](https://doi.org/10.1109/TPAMI.2007.59) (not read for this summary) | Scale axis; ranked Voronoi branches; pruning by contour simplification | Classical baselines |
| [MidSurfNet 2026](https://arxiv.org/abs/2606.01891) (abstract read) | Learns which faces pair up in 3D CAD models, then a fixed rule assembles them; benchmark of 1,575 labelled models | The 3D neighbour, and a good pattern: learn one decision, keep the rest exact |

**Novelty: nothing is claimed here.** This was a check of a few near neighbours, not a systematic search. A logged search
comes before any "first" or "novel" in a paper.

## The golden data

[`src/data/golden/`](../src/data/golden/) holds 43 profiles with midcurves approved by the author, as text files, pictures and
JSON. The verdicts are in [`review_notes.md`](../src/bench/review/review_notes.md).

**Contents** (counted from `src/data/golden/geometry/`):

| Property | Count |
|---|---|
| Shapes | 43, of which `1my` and `my` are the same profile |
| With holes | 8 |
| All walls horizontal or vertical | 17 |
| Profile points | 4 to 50; only `Horse` exceeds the 40 that the graph models accept |
| Midcurve points | 2 to 41 |
| Most lines meeting at one point | 5 (`Star`) |

**Bend rule.** At a sharp bend, the two arm centre lines do not run on until they meet. One straight piece joins them,
parallel to the profile edge that closes the bend, halfway between that edge and the inner side (`review_notes.md`).

**Cautions before using it as a test:**

- **It leans towards the 2017 method.** The starting midcurves are that method's output; 8 were corrected and 35 approved
  as they were. Scoring that method on them would be circular. Say so in any paper.
- **Three shapes are not unseen.** `L`, `T` and `Plus` are scaled copies of the shapes used in training (checked by comparing
  the profiles). Leave them out of any test of new shapes.
- **Holes are stored in two ways.** In `Rectw2Holes`, both holes sit in one loop joined by a bridge line, so counting loops
  gives one hole too few.
- **Tolerance.** One approver, one reading. Other engineers may join the same bend differently; Boussuge and Marc make the
  same point about connections.

**Shapes worth a second look.** These may be deliberate; no file was changed.

| Shape | Observation |
|---|---|
| `Q` | One hole, but the midcurve has two loops: a small extra triangle beside the notch, with one corner on the inner wall |
| `step` | The midcurve stops 130 units short of the left end, in a profile 460 long, and turns up to the top wall |
| `Wedge` | The same: both ends turn to the bottom wall and leave the end blocks uncovered |
| `M` | A stub of about 2 units at the bottom valley, although `S` and `Stanley1` had their spurs removed. The valley has a flat closing edge, as in `W`, but does not follow the bend rule |

## Gaps

- **A written convention.** Ends (reach the wall, or stop short as in the aerofoil and the head of `ChairMan`?), sharp bends,
  steps in thickness, tapers and wide regions.
- **A fair common test.** Each track scores differently today, on different data.
- **A map of failure.** Nobody has yet measured, here, where the Voronoi rule breaks on curves, holes, tapers and slanted walls.
- **Holes.** The rule and the set transformer read or return hole-free trees. EquiCollapse should keep holes by design, but this is untested.
- **Curves.** All methods work on faceted outlines and return straight pieces.
- **Variation.** One seed everywhere among the learned models.
- **Use in analysis.** No paper checks that a better midcurve gives a better engineering result.

## What a next geometry paper would need

**A defensible question.** Not "Voronoi plus cleanup", which exists. A sharper version:
*can a small set of explicit rules turn a medial axis into the midcurve an engineer accepts, and where do such rules stop
working?* The possible contribution is the stated convention, the open test set and the measured limits. Confirm each of
the three by a logged search.

**The method, step by step** (each step should be switched off once, to show what it adds):

| Step | Change from today's rule |
|---|---|
| Wall width | Measure it locally, from the inscribed circle radius, instead of the shortest edge |
| Read holes | Several loops, and bridge lines removed first |
| Cleanup | Compare branch length with local radius; add a published pruning method as a rival |
| Bends | Apply the bend rule. Today's rule snaps bends to where the arm lines meet, which contradicts it |
| Junctions | Merge by local radius; keep loops around holes |
| Curves | Fit arcs or smooth curves, not only straight pieces |
| Safety check | Number of loops must equal number of holes. This follows from homotopy, and needs no label |

**Alternatives to compare or combine:**

| Option | Attraction | Risk |
|---|---|---|
| Straight skeleton, pruned | Straight pieces by construction | Not equidistant; odd results at sharp inward corners (CAD&A 2022) |
| Chordal axis | Simple, and close to EquiCollapse's triangulation | Gaps at ends (IJCAET 2017) |
| Wall pairing | Closest to how engineers think, and to the 2022 definition | Finding the pairs and joining them (2010 survey) |
| 2017 decomposition | The author's own; handles many joins | Circular on the golden data |
| Rule first, small network corrects | Learning only where rules fail | Very near Boussuge and Marc; the difference would be working on the graph, not on pixels |
| EquiCollapse, retrained | Strongest learned result | Needs new families, several seeds and a repaired rival |

**Evidence a paper needs:**

- the repaired rule, a published pruning method, and at least one learned method, all on the same shapes and one scorer;
- new shape families with exact answers: slanted, curved, tapered, stepped, holed and noisy, some never used in training;
- golden shapes as the final exam only, with rule settings fixed beforehand on generated shapes;
- distance over wall width, correct connections, loop count, and share fully correct, by family. Failures counted;
- at least three seeds for anything trained;
- a second person's reading of a sample of golden shapes, to measure how far engineers disagree.

**Suggested order:** write the convention; run today's rule on the golden shapes and draw the failures; repair the width setting;
then decide whether a network has anything left to fix. If the rules win, that is still a paper: a test set and a map
of limits.

## Open questions for the author

1. Answered on 2026-12-25, after the table above was written: `Q`, `step` and `M` corrected, `Wedge` kept.
2. Answered on 2026-12-25: a joining piece is added only where a flat edge closes the outside of the bend (`Angle`,
   `Bend`, `W`, `M`); without one the arms simply meet (`L`, `V`).
3. Answered on 2026-12-25: a midcurve reaches the boundary where the end is a flat wall; at rounded or pointed ends it
   stops inside (the aerofoil, `ChairMan`'s head). `Wedge` is kept as a deliberate separate case.
4. Answered on 2026-12-25: no second labeller. A paper states that the golden midcurves are one author's labels.
5. Answered on 2026-12-25: yes; the note is in the repository README.

## Sources

**Author's papers**

| Short name | Paper |
|---|---|
| 2010 survey | Kulkarni, Deshpande. Medial Object Extraction: A State of the Art. ICAME, SVNIT Surat, 2010 |
| ETES 2014 | Kulkarni, Sahasrabudhe, Kale. Midcurves Generation Algorithm for Thin Polygons. ETES, Asansol, 2014 |
| EwC 2016 | Kulkarni, Sahasrabudhe, Kale. Leveraging feature generalization and decomposition to compute a well-connected midsurface. [doi](https://doi.org/10.1007/s00366-016-0466-x) |
| JCISE 2016 | Kulkarni, Sahasrabudhe, Kale. Computation of Midsurface by Feature-based Simplification-Abstraction-Decomposition. [doi](https://doi.org/10.1115/1.4034130) |
| IJCAET 2017 | Kulkarni, Sahasrabudhe, Kale. Dimension-reduction technique for polygons. [doi](https://doi.org/10.1504/IJCAET.2017.080772) |
| viXra 2019 | Kulkarni. MidcurveNN: Encoder-Decoder Neural Network for Computing Midcurve of a Thin Polygon. [1904.0429](http://vixra.org/abs/1904.0429) |
| CAD'21 | Kulkarni. MidcurveNN, extended abstract. [doi](https://doi.org/10.14733/cadconfP.2021.223-225). Same loss table as viXra 2019 |
| CAD&A 2022 | Kulkarni. MidcurveNN: Neural Network for Computing Midcurve of a Thin Polygon. [doi](https://doi.org/10.14733/cadaps.2022.1154-1161) |
| ICONIEA 2024 | Kulkarni. Large Language Model for Computing Midcurve of a Thin Polygon. Extended abstract |
| ICCCIT 2025 | Sreenivasan, Kulkarni. Computing Midcurve with multi-layer and Convolutional Neural Networks. [doi](https://doi.org/10.1109/ICCCIT62592.2025.10928152) |
| LLM manuscript | Kulkarni. MidcurveLLM: Geometric Dimension Reduction using Large Language Models. Unpublished |
| Comprehensive draft | `Midcurve_LaTeX/Main_Paper_MidcurveNN_Comprehensive.tex`, unpublished; do not submit |
| Medium 2023, 2024, 2026 | "Does ChatGPT understand Geometry?", "Tuning for Geometry", "Can Nemotron Understand Geometry?", in `MediumBlogs/` |

**Limits of this summary.** The PhD thesis was not read; that work is covered through the papers above. Talks were not
reviewed. Works marked "not read" were confirmed only as existing at the DOI given. The image and graph tables were compared
with the `metrics.json` files. No model was run or trained for this summary.
