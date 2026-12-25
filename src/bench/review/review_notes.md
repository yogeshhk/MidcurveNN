# Midcurve review

The author's verdict on each picture. Stored data is not changed; corrections go to new files.

| Shape | Verdict | Author's comment |
|---|---|---|
| 01 1my | approved | Looks fine. |
| 02 AerofoilSmall | correct it | The midcurve is odd; it should be smooth. |
| 03 Angle | correct it | The two midcurve lines should not meet at the end. Slightly before the end, a vertical line, parallel to the right-hand profile edge, should connect the horizontal and slanting lines, much as in 04. |
| 04 Bend | almost correct | The connecting line should be parallel to the corresponding profile line. |
| 05 ChairMan | correct it | Otherwise okay. In the head, a straight slanted line up to the centre of the head. |
| 06 to 21 | approved | |
| 22 ProfileSentByBayazit | correct it | The vertical line should go straight up to the top corner. The last tail looks wrong (to be clarified). |
| 23 to 25 | approved | |
| 26 S | correct it | The small spur on the top curve is not needed. |
| 27, 28 | approved | |
| 29 Stanley1 | correct it | The overlapping spur is not needed. |
| 30 | approved | |
| 31 Star | correct it | The midcurve segments should meet in one centre. |
| 32 to 43 | approved | |

## Second pass
05, 26, 29 and 31: the proposals are approved. 22: the author drew the correction (`22_author_sketch.png`): one line
from the upper junction to the bottom notch replaces the old lower tail. 02: the smooth curve is approved. Every shape now has an approved midcurve.

## Golden data
Built by `src/bench/make_golden.py` into `src/data/golden/`, without any shape whose correction is still pending.
Holes are kept as separate profile loops; the current track loaders read one loop only.

Golden data also drops repeated and zero-length segments, which does not change any drawing.
Corrections are coded in `src/bench/midcurve_fixes.py`; an approved one replaces the picture in `review/`.

## After all shapes are approved (author, 2026-12-25)
Do not start before every shape has a verdict.

1. Write the golden data to `src/data/golden/`, in the same text format as the PhD data (profile and midcurve
   per shape). `src/data/raw/` stays as it is.
2. Generate each track's data from the golden files only, by script:
   - image: paired profile and midcurve images;
   - text (LLM): JSON;
   - geometry: points and lines, with the profile closed (last point joined to the first).

## Proposals (in `proposed/`)
03 and 04: approved by the author ("perfect"). These, not the stored midcurves, go into the golden data.

## Bend rule (confirmed)
At a sharp bend, the two arm midlines are joined by one straight piece, parallel to the profile edge that closes the
bend and halfway between that edge and the inner side, instead of running on until they meet. It applies only where
such a flat edge closes the outside of the bend; without one, the arms simply meet.

- **23 Q, corrected later (author's drawing, `23_Q_author.png`):** the small triangle by the notch is removed; one straight line runs from the junction above the tail to the tip of the notch.
- **32 step, corrected later (approved proposal):** one horizontal line from end to end; the turn up to the top wall is removed.
- **17 M, corrected later (approved proposal):** bend rule applied at the bottom valley, as at the top corners; the tiny stub is removed.
