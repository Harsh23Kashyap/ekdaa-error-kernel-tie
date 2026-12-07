# UI spec: error kernels in EKDAA, tied or independent

Written before the page code.

## Audience and job

A researcher who knows backpropagation and wants to know, in two minutes, what the EKDAA paper claims, what this independent study re-ran, and whether tying the error kernels to the forward weights changes test accuracy. Their job on the page: read the question and the paper's result, pick one real seed, inspect its three runs, compare it with a second seed, and export a record they can check.

## Direction (from the research object)

- Product: an independent study page for the EKDAA paper and one sealed extension on its error kernels.
- Character: exact, patient, a little warm.
- World: Fashion-MNIST is a garment dataset, so the page borrows a tailor's pattern sheet: cream pattern paper, brass from a measuring tape, ink for text. The tint of the neutrals and the accent come from that.
- Moment: the seed tape, the one measured chart.
- Signature: notches on a measuring-tape rule, one per seed, placed at tied minus independent accuracy, with the -1.0 margin chalked as a dashed line. The same notch marks the selected seed in the seed bench.

## Type pairing

Charter (system serif on macOS, falls back to Georgia and serif) for headings and text at weights 400 and 600. SF Mono and Menlo (ui-monospace) with tabular figures for seed numbers and accuracies. No web fonts, so nothing is fetched at render time.

## Palette and contrast

Light: page #f7f3ea, raised #fffdf8, ink #26221c, muted #5b5345, hairline #d8ceb9 for borders, chart line #8f836c, accent #856b2c (registry claim). Dark: page #1b1915, raised #24211b, ink #ece5d6, muted #b8ad98, hairline #3d382e for borders, chart line #7a705e, accent #cfae62. Every text and line pair is declared in palette.json and checked by `prt contrast`. The accent is used for the selected seed, the primary button and links only.

## Spacing

4px grid. Section gap 48, group gap 24, inside a group 8 to 12. Page edge 24 on phone, 40 on desktop, text measure 68ch.

## Layout archetype

A pattern sheet split on wide screens: left column holds the question, the paper's result and our finding with its denominator; right column holds one saved seed swatch (seed 100's three arms) and one action. Below, single column: the paper, what we reproduced, the extension and its chart, the seed bench, then disclosures. Everything stacks into one column under 60rem and at enlarged text.

## Signature visualisation

The seed tape: an SVG rule from -6 to +2 points with 14 notches (tied minus independent per seed), the 95% interval as a shaded band, the mean as a brass tick, the -1.0 margin as a dashed line and 0 as a solid line. Values come from the projected per-seed differences; the summary numbers in its caption come from claims.json.

## Control states

Buttons and selects: 44px minimum, hairline border, hover darkens the surface one step, focus shows a 3px ring in ink, disabled at 50% opacity with no hover. The selected notch is brass and taller; others are ink at 60%.

## Motion

One user-started "Step through seeds" control moves the selection through the 14 seeds at 700 ms a step, stops at the last seed, pauses on a hidden tab, and is hidden under reduced motion, where the static chart stays.

## Copy tone

Plain, specific, with denominators. Sentence case labels, no trailing periods on buttons. The BP gap against the paper sits in the study section as a difference in setup, never in the first screen.

## References used

1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): no gradients, no uppercase tracked labels, one accent used once or twice per screen.
2. The paper's own Table 2 layout: the reported means with their plus or minus spread inform the first-screen result line.
3. Tailor's measuring tape: brass accent and the notched rule as the chart form.
4. Paired-difference dot plots in statistics texts: one dot per pair against a zero line, chosen over three separate bars so the paired design is visible.
