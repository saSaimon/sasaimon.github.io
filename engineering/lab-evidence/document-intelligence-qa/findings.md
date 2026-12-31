# Quality findings — actual local execution

Scope: fictional synthetic invoice/receipt images, Apple Vision accurate OCR revision 3, strict baseline and candidate extraction replay. No production sign-off.

| Finding | Impact | Observed evidence | Candidate disposition |
|---|---|---|---|
| DIQ-091, DIQ-006 — label Unicode confusables | Valid documents unnecessarily go to manual review | OCR returns Cyrillic-lookalike tax labels at confidence 1.0; strict parser cannot locate tax | Fixed on these cases with restricted label-only normalization |
| DIQ-060, DIQ-069 — acquisition-noise label diacritics | Missing dates reduce coverage | OCR returns “Pürchase Date”; strict parser abstains | Fixed on these cases by normalizing known label diacritics only |
| DIQ-120 — numeric punctuation corruption | Incorrectly repairing amounts could misstate totals | OCR returns “Total: 44:45”, expected “44.45”; confidence 1.0 | Open; preserve abstention, require recapture/reviewer; no automatic repair |
| DIQ-127 — identifier substitution | Incorrect document linkage if repaired incorrectly | OCR returns “DI-303-45”, expected “DI-303-A5”; confidence 1.0 | Open; preserve abstention |
| DIQ-008 / DIQ-009 — required total hidden | Unsafe accept or invented value | Real image mask/crop removes total; subtotal+tax is not accepted as observed total | Passed; all 48 hidden-total cases abstained |

Baseline 183/216 strict pass, 33 failed; candidate replay 202/216 strict pass, 14 failed. All cases executed, both blocked. No unsafe accepts were observed in this dataset; this is not a general safety guarantee.

Next qualification: independent new templates and IDs, reviewer agreement on ambiguity, capture-quality retry, held-out fonts/languages/handwriting and confidence reliability plots. Validate any numeric/ID recovery against deliberate corruption and wrong accepted values. Never tune an acceptance gate merely to raise scores on the reviewed corpus.
