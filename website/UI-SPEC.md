# UI spec: Learning to Reweight Examples, mass-matched control

## Audience and job
A machine learning reader (the paper's author or a student in the lab) who wants to know in one screen whether the learned per-example weights do more than a fixed class weight of the same size. The job: read the question and result, then open one trial, see which of its 500 test images each method got right, and export that trial as a checked record.

## Direction from the research object
The paper's object is a weight on each training example, chosen at every step by looking one step ahead on a tiny clean set. In our setting 20 images of class 4 sit among 4,970 of class 9. The page reads like a weigh-station ticket: a narrow left column states the question and the reading, the right column holds the measured chart, and the trial view is a tally sheet of 500 cells. Nothing decorative; every mark on the page is a measured quantity.

## Type pairing
Hoefler Text headings (fallback Georgia, serif), Gill Sans text (fallback Seravek, Helvetica Neue, sans-serif), Menlo figures (fallback ui-monospace) with tabular numerals. Weights 400 and 500 only. Sizes: 15, 17, 21, 28, 36 px.

## Palette and contrast
Light: paper #f6f5f1, ink #1c1f26 (15.1:1), muted ink #4f5562 (6.9:1), accent #7090c1 for marks only, drawn on a white chart panel (3.3:1, used as a UI line or fill, never as body text), accent text #2f4f86 (7.5:1), control mark #9a5b16 (5.0:1), baseline mark #6b707a (4.6:1). Dark: ground #15171c, ink #ecebe6, muted #b4b8c2, accent #8fa9d6, accent text #a9c0e6, control #d89a52, baseline #9ea3ad. Every pair is in palette.json with its kind.

## Spacing
4 px base; steps 4, 8, 12, 16, 24, 32, 48. Content column max 72rem. Hairlines at 1 px in a 12% ink tint.

## Layout archetype
Weigh-ticket split: question and finding on the left, the per-trial dot chart on the right on wide screens; one column under 52rem. Disclosures below for the paper, our extension, the reproduction, methods and limits, evidence, sources and licenses.

## Signature visualisation
The 500-cell tally sheet for the selected trial: each test image is a square cell. A filled accent cell means only the learned reweighting got it right; an outlined control cell means only the mass-matched control got it right; a light cell means both were right; a dark cell means both were wrong. The measured chart is a dot strip of test error per trial for the three methods (7 rows), with trial 2 visible as the one where the control dot sits left of ours.

## Control states
Trial buttons 0 to 6 as a segmented row, 44 px tall, aria-pressed for the selected one, visible focus ring 2 px accent text color. Export button primary, Play button secondary. Disabled state never used.

## Motion
One user-started playback that steps through the 7 trials at 900 ms each and stops at trial 6; Pause and stop on hidden tab; under reduced motion the Play button is hidden and the view jumps straight to a trial when one is chosen.

## Copy tone
Plain sentences with denominators. Headings name their own setting (for example "Our extension: fixed class weights at the same ratio"). No hype, no exclamation marks.

## References used
1. The paper's Figure 2 (test error vs majority proportion): decided the measured chart is test error in percent with methods as separate marks, not bars.
2. Printed weigh-station tickets: decided the split ticket layout and the mono figures.
3. Exam tally sheets: decided the 500-cell grid as the evidence view.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided one accent used for one thing, sentence-case labels, no glows or gradients.
