# Search map: everything tried so far (maintained; last update 2026-12-10)

Purpose: the standing order requires that a final verdict, whichever way, come with a complete map of what was searched. This file is that map. Details and numbers live in STATE.md (findings F1-F35, M1-M5, U1) and the reports in research/.

## A. Methods applied to the corpus itself (closed unless marked)
| Route | What was done | Verdict |
|---|---|---|
| Statistical key-fitting / dictionary hits | Inherited: Garg 2026 shows wrong keys beat the true key even on a planted language; Raghavendra 2026 refutes entropy-only language arguments | closed, do not pursue |
| Strokes as a number system | F1/F2/F5/F8/F15/F16/F20/F33/F34 on two transcriptions | not a number system on seals/tablets; pottery suggestive only (F33) |
| Kober-style paradigms (alternating endings) | F23 (retracted), corrected: alternation at chance (64 vs 58.6 +- 2.4); F32 robust to doubtful readings | no closed paradigm; no welded endings |
| Allographs / sign list | M3-M5, U1: image x distribution test validated by held-out perplexity; Mahadevan v3 (401), Wells v3 (586); bridge 176 signs | done; lists frozen |
| Function classes / grammar depth | M1b (K=3 only stable), M2 (bigram-deep), F21/F30 (blocks add nothing) | opener + core + closer, nothing finer |
| Physical correlates | F12 (M343 on smaller seals; the 1930s 're-analysis' uses the same measurements, F36; no support on the small independent metric subset, F37; re-measured on the CISI photographs it holds, -28% p = 0.0001, F42), F13, F14 (no sign x animal), F17 (no drift), F18, F19 (bar-seal lexicon, mislabelled 'round' until F44; F43: the Mohenjo-daro copper tablets share it, rho +0.47 over 97 signs, 40 vs 21 shared bigrams, no other class does; F44: Gulf seals do not), F24 (no site dialect), F27 | shape and size correlate; emblem, site, date do not |
| What the texts are | F22, F25, F26 (96% unique), F28/F29 (title blocks, opener formulae), title_blocks_v1 (replicated) | personal identifiers: opener formula + individual + title block + closer |
| Tamil Nadu graffiti continuity | F31 (look-alikes do not behave alike, p = 0.51) | closed (side test) |
| Third side of incised tablets (circle-dots, untranscribed) | F40 + 2026-12-10 sweep of all 187 tablet/misc pages of CISI vols 1-2 (new: vol. 2 p. 343, H-974-984); analysis/circles_pairs.py | open, NOT established: 10/13 tablets match but 7 are one issue; per distinct issue 4/7, p = 0.12 (Oct '8/9, p 0.02' withdrawn); circles only 2-3; vols 1-2 exhausted for tablets and pottery (no circle rows on any of 87 pottery pages); needs CISI vol. 3.1 |
| Hold-out / registry | 30% sealed (SHA-256 public), P1-P16 frozen, score_registry.py | ready; waiting for new inscriptions |

## B. Anchor routes (one object joining Indus signs to a readable script or a quantity)
| Place / source | Checked how | Result |
|---|---|---|
| Ur: Gadd 1932; UE III (Legrain 1936), UE IV, UE VII, UE X (Legrain 1951) | Gadd PDF; UE X and UE III read page by page via archive.org loan; UE IV/VII by paragorth | no Indus-sign impression on any tablet/bulla/sealing; hybrid-back seals (UE X 636-650) carry no signs; one ambiguous object U.17355 (Cat. 623) -> photo request drafted |
| Kish, Umma 2017 surface seal, Paris BnF seal, Nippur/Tell Asmar material | agent sweeps (research/umma_paris_seals.md, gulf_iran_sealings.md) | cuneiform-only or Indus-only; nothing bilingual |
| Failaka (Kjaerum 1983; F3/F6; 2025 temple finds) | literature sweep; Richter-Ushanas 'bilingual' traced | 2005 'bilingual' is fringe and the object unidentified; 2025 seals uncatalogued -> watch |
| Bahrain, Oman (Salut ST1 stamped jar, Ras al-Jinz), Iran (Susa text O, Konar Sandal, Tepe Yahya), Central Asia | agent sweeps (research/hybrid_seals_new_finds.md) | no object with Indus signs + readable script; Susa text O = aberrant Linear Elamite; both photos viewed 2026-10-16: no Indus-specific forms, closed |
| Museum collections abroad, finds 2018-2026 | agent sweep | zero new Indus-inscribed objects abroad since 2018 |
| India: Dholavira (Bisht 2015), Rakhigarhi 2011-26, Karanpura, Lothal L-56, Kanmer, Bhirrana, Farmana | reports/news sweeps (research/india_finds_2010-2026.md); L-56 checked on the CISI plate | Dholavira already in ICIT; Rakhigarhi seals unpublished; Karanpura's 4 objects already in corpus; L-56 Indus-only |
| Weights as a numeric anchor (PNAS 2021 dataset) | 408 Indus weights via Europe PMC API, F41 (analysis/weights1.py) | closed: no inscribed weight; system uses 1/2/4u, stroke value 3 is ~50% of {2,3} on texts vs 1.4% of weights; no counted sign takes weight-only values |
| Two-sided tablets (tall-N + cup formula) as quantities | F15, F33, F38, F39, P6/P16/P17; Wells's three Purana Qila pots (H-370-372) located in the corpus | formula with values {2,3,4}, never 5, rarely 1; value varies per issue within {2,3,4}; not shown to be counts |

## C. People and data access
| Who / what | Status |
|---|---|
| Dr Andreas Fuls (ICIT) | replied 2026-10-15: ICIT closed; our copy is an unauthorised, outdated snapshot without the completeness flag; asked for the export to be removed (decision pending with Ayush) |
| Dr Dennys Frenez | emailed 2026-10-15 (paper + correction); no reply yet; follow-up planned 2026-10-29 |
| Dr Nisha Yadav | no public address; via introduction |
| Prof. Asko Parpola (CISI editor) | emailed 2026-10-17 (helsinki.fi bounced; resent to his public gmail address) with the F40 observation; asked for vol. 3 plates of three-sided tablets |
| Wells 2015, Fuls 2022/2023 volumes | not on hand (sample PDF only); sign-list and table comparisons prepared (F34, note_wells2015_toc.md) |
| CISI vol. 3.1 (2010) | not on hand (only the 17-page front matter); needed for F33 pottery readings and the F40 three-sided tablets; scan request sent to the ASI library 2026-10-17; purchase option ~US$190 |

## D. Open watch (next sweep 2027-01)
Early check 2026-12-10 (web): no new Indus inscription published since October (Rakhigarhi seals still unpublished; no Failaka 2025 catalogue; the July 2026 Ministry of Culture 'Dholavira signboard' post is the known 1990s find). Registry P1-P19 still waiting for a lot. New claim logged in attempts.md: Siva Raj 2026 (fails a control-language test run by others).
Failaka F6 2025 seals; Rakhigarhi ASI seals; Konar Sandal; Tamil Nadu prize rules; any Gulf/Iran/Iraq find with Indus signs; U.17355 photo.

## 2026-10-16 (evening) — links from Nitish (Delhi)
- github.com/mayig/indus-valley-script-corpus: CISI JSON digitization, Parpola 1982 sign codes, per-side records. Checked: only M-1…M-184 (vol 1 Mohenjo-daro start), last commit 2025-04-16, no Harappa, no vol 3. Not useful for F40/vol 3; noted as a future per-side source if it grows.
- Google Books id 25tbzQEACAAJ = CISI vol 3.1 (2010, 443 pp, ISBN 9789514110405, OCLC 1123873858): no preview; sellers Rediff/Flipkart/Infibeam listed (Indian sellers — check stock).
- acadsci.fi 2020-01-28: CISI 3.2 (Humaniora 383, minor sites) published, €160; bundle vols 1+2+3+3.2 €300 at Tiedekirja (tiedekirja.fi). Tiedekirja = publisher's own shop → check vol 3.1 price there vs Ruslania €191.
- **Tiedekirja (tiedekirja.fi, Helsinki; the Finnish Academy's own outlet), checked 2026-10-16 in Chrome:** CISI vol 3.1 **€70, in stock ("VARASTOSSA")**, ISBN 978-951-41-1040-5 confirmed, https://tiedekirja.fi/fi/corpus-of-indus-seals-and-inscriptions-3-1 . Also vol 1 €50, vol 2 €50, vol 3.2 €160, vol 3.3 €220; bundle 1+2+3.1+3.2 €300 by email tiedekirja@tsv.fi. Card payment via Paytrail (Visa/Mastercard); delivery outside Europe 9–23 working days; shipping cost shown only in cart (not checked: cart step not taken). **Cheapest route to vol 3.1 by far** (vs Ruslania ~US$209, AbeBooks ~US$204).
