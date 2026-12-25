# Bibliography and publisher PDF check (2026-12-25)

## Coverage

- Looked up (Crossref, arXiv, web): the doubtful and most of the pre-deep-learning entries of
  `Midcurve_LaTeX/references.bib`, `midcurve_refs.tex`, and the reference lists of both TopoVal papers. The arXiv
  entries were matched on arXiv. Title matching only; a match does not prove the paper supports the claim citing it.
- Not looked up: well-known conference entries without an arXiv link (FCN, U-Net, pix2pix), web pages and blogs, books
  in the TopoVal lists, `IntroToGeoMod`, and the thesis `.bib` files under `Midsurface_PhDThesis/` (not checked at all).

## Corrected in place (not rebuilt; no PDF was recompiled)

`references.bib`: Tierney (author field, pages, DOI), Lien (issue), Chollet (year, false journal), Das (venue, pages,
DOI), midcurvenn2023 (year), midcurvenn2022 (two co-authors removed: the publisher record has one author; please
confirm), Fatemi (author Perozzi), Lavender (wrong DOI), Sherbrooke (wrong venue and DOI, which pointed to another
paper; now the 1995 symposium paper with this title, the 1996 TVCG paper has a slightly different title), Lee partial
entity structure (year, DOI), TRL (year, author name), Dwivedi (title).

`midcurve_refs.tex`: the CAD and Applications 2022 title, the Chollet year, and the ICCCIT 2025 item (its old title
"LLM Based Midcurve Generation" was not found; replaced by the published ICCCIT paper; please confirm).

## Cannot be found (kept, for you to decide)

`references.bib` (none of these is cited in the comprehensive paper's `.tex`):

- shen2021convolutional (TVCG skeleton extraction, 3D shapes)
- wang2023learningcontentflux (TPAMI)
- Rocha99 (technical report; related journal paper: IJDAR 6, 2003, 10.1007/s10032-003-0103-2)

Rodas2019 was found: a UPC bachelor's thesis (2019), so it could be typed as a thesis.

TopoVal lists (`Midsurface_LaTeX/Main_TopoVal_expanded_v1_2026.tex` = E,
`Midcurve_LaTeX/Main_Paper_TopoVal_upgraded.tex` = U). Not found as written; several look machine-made, so verify each
before the paper is used anywhere:

- E and U: Krishnamurti2002.
- E: Sheen2008, Lee2009a, Yamaguchi2002, Chen2006 (JCISE), Cao2011, Boussuge2013, Wu2014 (Wu and Kobbelt), Lipson
  (unpublished note), Antoine2014, Lee2001 (ACM TOG), Treeck (dissertation).
- U: Chen2022, Sequin2015, Treeck2003.

## Wrong fields in existing papers (not edited)

| List | Entry | What the record says |
|---|---|---|
| E | SHLee2001 | JCISE 1(4), 356-365, not 532-547 |
| E | Lockett2008 | pages 368-380 |
| E | MidcurveNN2025 | URL should be github.com/yogeshhk/MidcurveNN |
| E | Boussuge2013a | likely the 22nd Meshing Roundtable or Engineering with Computers 31(3) paper |
| U | Kim2014 | Computers & Graphics 38, not Comput. Aided Geom. Design |
| U | Dlotko2023 | GigaScience 12 (Dlotko and Gurnari) |
| U | Wu2014 | Procedia Engineering 82, 136-148 (Wu and Gao), fuller title |
| U | Yin2019 | published in CMAME 369, 2020 |
| U | Sheen2010 | a similar paper is Computer-Aided Design 42(8), 720-730 |

## Publisher PDFs (`Midsurface_PhDThesis/publications/MyPapers/`)

Nothing was deleted. Policies change and your signed agreements decide; this is not legal advice.

| File(s) | Situation | Recommendation |
|---|---|---|
| `Journal_EwC_Springer_...`, `old_Journal_EwC_...` | Springer typeset version and "author's personal copy"; only the accepted manuscript may be self-archived, after 12 months | Replace both with https://doi.org/10.1007/s00366-016-0466-x |
| `Journal_IJCAET_Inderscience_...` | Inderscience typeset PDF, not open access as far as seen; its PDF should not be posted elsewhere | Replace with https://doi.org/10.1504/IJCAET.2017.080772 |
| `Journal_CADandA_TopoVal_...`, `Journal_CADandA_Defeaturing_...` (also a copy of the first in `Midsurface_LaTeX/`) | Downloaded from Taylor & Francis, with its cover page and your name | Replace with the DOI (10.1080/16864360.2015.1033327, 10.1080/16864360.2016.1168238) or the copy from cad-journal.net |
| `PhD_Topological_...`, `PhD_Leveraging_...` | CAD and Applications typeset copies; [cad-journal.net](https://www.cad-journal.net/open-access.html) states CC BY-NC-SA 4.0 and lists old volumes under open access | Keep |
| `Journal_JCISE_ASME_...` | ASME accepted manuscript; ASME lets authors share it non-commercially with credit and copyright notice | Keep, add https://doi.org/10.1115/1.4034130 |
| `FrontPage_*` | Printouts of publisher web pages | Replace with DOI links |
| `Conference_*`, `PhD_` conference papers, `old_CADandA-Defeaturing_...` | Your conference papers or drafts; no publisher notice seen; rights not verified. The CADConf 2015 file could not be opened | Keep |
| `TopologicalValidation_Stanford Agentic Reviewer...` | An AI review of your paper, not a publication | Your choice; probably not meant to be public |

Also outside that folder: `MidcurveNN_ICCCIT2025.zip` holds an IEEE Xplore PDF. IEEE does not allow posting that
version; check it the same way.

Removing a file from the folder does not remove it from the repository history.
