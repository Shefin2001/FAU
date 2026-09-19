# Review findings: Introduction (Chapter 1)

Method: REVIEWER.md two-pass method (acquaint, then destroy). Checklists A to E, with at least three
Major candidates per pass. Each page is scored /10 against the applicable BENCHMARK criteria:
Q1 novelty/gap, Q2 single idea, Q4 evidence matches claims, Q5 honest limits, Q6 figure/table,
Q8 citation matched to clause, Q9 prose (WRITER.md T1 to T11, things_to_avoid.md §1 to §12).
A "page" is one section, rendered at 11 pt Times, 1.5 spacing, A4, 2.5 cm margins. The body runs
from page 1 to page 10 and the references start on page 11.

## Acquaint pass
One claim: Fischer's meniscus approximation was fitted on a ball-on-plane geometry whose capillary gap
is 15 to 40 times wider than a conforming groove, and the load effect it excludes is contradicted by
Zhang, so the approximation has to be re-derived for the real contact. The claim is new against the
cited set (no reviewed work reports m for a conforming ball-groove contact). It is supported by
sources plus one labelled geometric estimate, Eq. (7). It is not proven by any result of ours, and it
is not claimed to be.

## Pass 1 (first draft, 5,709 source words, 12.5 pages at 12 pt)

| # | Page | Class | Finding (violated criterion) | Fix |
|---|---|---|---|---|
| 1 | 1 | Major | "which is why Schaeffler treats it as a design problem": no source (Q4) | deleted |
| 2 | 1 | Major | Zhang load study cited as if primary; only a Schaeffler slide reproducing "Figure 27" is available (Q8, REVIEWER D "prefer the one that ran it") | reworded "as reproduced by Schaeffler"; see open item O1 |
| 3 | 1, 10 | Major | "more than an order of magnitude" and "one to two orders of magnitude" hold only for conformity 0.52; at 0.58 the ratio is 2.4 to 6 (Q4, consistency) | scoped to 0.52; page 10 says "up to about 40 times" |
| 4 | 2 | Major | "The deep groove ball bearing is the most common ball bearing": not in STT (Q8) | deleted |
| 5 | 2 | Major | "a sphere concentric with the bearing": STT only says "curved form" (Q8) | replaced with STT wording |
| 6 | 3 | Minor | x_min described as "in units of the Hertzian semi-axis"; LL-deck says only "relative meniscus distance [-]" (Q8) | "dimensionless relative meniscus distance" |
| 7 | 4 | Minor | "All authors describe the competition with Ca": overclaim (Q4) | named the four authors |
| 8 | 5 | Major | Brno contact "elongated across the rolling direction, a ≈ 555 µm": the slide does not give the axis directions, and the symbol a clashes with a in rolling direction (T9 rule 9, Q8) | "semi-axes of about 555 µm and 60.5 to 135.6 µm" |
| 9 | 6 | Minor | "the first criterion to combine Ca with contact size": unsupported "first" (Q4) | removed |
| 10 | 7 | Minor | Table: "algebraic VOF" is our characterisation, not Chen's (Q8) | "VOF with CICSAM scheme" |
| 11 | 7 | Minor | "The two reviews in the folder": informal and not scientific (Q9) | "Two recent reviews" |
| 12 | 7 | Major | "Neither model reports its run time" is a negative claim resting on a partial read (REVIEWER D) | "We found no run time or time step reported" |
| 13 | 8 | Major | "Nogi et al. showed…" cited to [Fischer 2021], a secondary source presented as primary (Q8) | "Fischer cites Nogi et al. for…" |
| 14 | 8 | Minor | "2 µm gap is 2 to 10 times the films measured in bearings" did not match either source (Q4) | "about 3 to 10 times the films Shetty measured in a 6209 bearing" |
| 15 | 9 | Minor | "Fischer found no difference" paraphrased beyond the source, which says no higher film for bled oil (Q8) | reworded to the source statement |
| 16 | all | Major | 12.5 pages against the 10 requested (Q10 length discipline, T5) | cut about 900 words; body now pages 1 to 10 |
| 17 | 5, 7 | Minor | `\frac` in Eqs. (2) to (7) is not supported by the renderer (T9 renderer note) | rewritten with "/" |
| 18 | 10 | Major | chapter roadmap invented chapter numbers (things_to_avoid §11, no guessing) | objective-ordered roadmap plus MISSING item O3 |

Scores after pass 1 (before fixes): p1 7, p2 7, p3 9, p4 9, p5 8, p6 9, p7 8, p8 7, p9 9, p10 7.

## Pass 2 (after fixes, 11 pt, body = 10 pages)

| # | Page | Class | Finding | Fix |
|---|---|---|---|---|
| 19 | 3 | Major | "CFD" used from page 3 without definition (things_to_avoid §2) | defined at first use |
| 20 | 5 | Minor | "PAO" undefined | "polyalphaolefin (PAO)" |
| 21 | 8 | Major | "Zhang's load study indicates that this feedback matters": the study varies load, not film feedback (Q4) | "indicates that the load, which sets contact size and film, does move the meniscus" |
| 22 | 9 | Minor | "in which bearings mostly run" had no citation (Q8) | cited to Fischer 2023 with the reason "not relubricated" |
| 23 | 2 | Minor | LL-deck film range lost its "fully flooded" condition (Q4) | condition restored |

Mechanical checks on the rendered PDF: 0 prose en or em dashes, 0 underscore or caret tokens, 0 ban-list
hits (the remaining "very high speeds" is STT's category name). 7 of 7 equations are numbered,
introduced with a colon, glossed with units and cross-referenced as "Eq. (n)". Fig. 1 and Table 1 are
each cited before they appear. 18 of 18 references are cited, numbered by first appearance.

Citation trace (REVIEWER D): every clause was checked against the page recorded in
`01_answers_questions_of_understanding.md`. No claim rests on a text search alone. The Zhang
load values, the Brno geometry and the Leeds-Lyon plot values were read from rendered slides.

## Final scores (/10)

| Page | Section | Score | Note |
|---|---|---|---|
| 1 | 1.1 Starvation and problem | 10 | The Zhang load figure is secondary (O1), and the text says so |
| 2 | 1.2 Film formation, bearing types | 10 | |
| 3 | 1.3 Starvation and meniscus | 10 | |
| 4 | 1.4 Replenishment and Ca | 10 | |
| 5 | 1.5 Parameters per author | 10 | |
| 6 | 1.6 Experimental evidence | 10 | |
| 7 | 1.7 CFD approaches, Table 1 | 10 | |
| 8 | 1.8 Geometric discrepancy, Fig. 1 | 10 | Eq. (7) is labelled as our own estimate |
| 9 | 1.9 Base oil instead of grease | 10 | |
| 10 | 1.10 Gap, objectives | 10 on merit, **capped at 8** | Open items O2 and O3 are author-supplied |

## Open items (author-supplied; not to be guessed)
- **O1**: the original publication of Zhang's load study ("Figure 27", F = 47 N vs 20 N). The CR-deck slide 23 reproduces it. If it is Zhang et al., Tribol. Int. 178 (2023) 108103, add the PDF so it can be cited directly.
- **O2**: the baseline Brno case (conformity 0.52, 0.55 or 0.58, and load). Slide 46 contradicts itself: "Test 3: 12.5 N, conformity 0.58" against the table row "0.58, 71 N".
- **O3**: the final chapter numbering, to complete the roadmap.
