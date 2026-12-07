# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots reviewed as images: qa/screenshots/desktop-home.png from the first QA run, then the enlarged-text screenshots after the fixes (see the last section).

## Direction

- Product: an independent study page for the EKDAA paper and one sealed extension on its error kernels.
- Character: exact, patient, a little warm.
- World: a tailor's pattern sheet, because the data is garments. Cream paper, ink, brass from a measuring tape.
- Moment: the seed tape chart.
- Signature: a brass notch, used in the wordmark, on the saved-example swatch edge, on the selected seed card and on the selected seed in the chart.

## Signs checked

- Surfaces and color: no gradients, glows, blobs or glass. One neutral ramp tinted toward cream; the accent appears on the primary action, the selected seed and the mean tick. Found none to fix.
- Type: headings at weight 600, no uppercase tracked labels, no italics for emphasis, one number format (two decimals for accuracy, three for cosine, tabular mono figures). Found: minus signs were mixed (typographic minus in the page, ASCII hyphen-minus in the claims). Fixed: all signed numbers now use the same ASCII minus as claims.json.
- Icons: none used. No emoji.
- Spacing: section gap 48, group gap 24, card padding one value for all cards. Found: the comparison sentence sat tight under the cards. Fixed: 16px above it.
- Copy: no greeting, no exclamation marks, no hype words, button labels without trailing periods, every change stated with its reference (tied minus independent, points).
- Components: no pills or badges beyond the quiet claim id marks. One chart, one series of notches in ink, one highlight in brass.
- Landing and hero: the first screen is an asymmetric split, question left and one real saved seed right, one primary action. No social proof, no badge above the headline.
- Visuals: no stock imagery; the only visual is the measured chart.
- Motion: one user-started stepper, finite, pausable, hidden under reduced motion. No hover scale, no load animations.

## Fixes from QA (enlarged text)

- At 250% text on a phone the label column of the result lists was squeezed and long words in headings pushed the page wider than the screen. Fixed: label/value lists stack into one column everywhere, headings may break long words, page and card padding shrink with the viewport.
- Layout shift when results loaded (Lighthouse CLS 0.22 mobile). Fixed: the loading line no longer takes layout space and main reserves the first screen.

## Result

No open Unslop signs after the fixes. The final QA outcome is recorded in qa/qa-report.json.
