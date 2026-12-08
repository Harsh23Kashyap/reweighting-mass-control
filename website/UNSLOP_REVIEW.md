# Unslop review

Method: the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e), checked against three QA screenshots viewed as images: desktop-home, tablet-text-200 and phone-text-250.

## Signs checked, none found
- Surfaces and color: one neutral paper ground, a white chart panel, one accent used for the learned-reweighting marks and the selected trial only. No gradients, glows, blobs or glass.
- Type: headings at weight 500, sentence-case labels, tabular mono figures on the chart axis and row labels, no italic emphasis.
- Icons: none; the key uses the same marks as the chart.
- Copy: no greetings, exclamation marks, hype words or trailing periods on buttons. Every number comes from the claim list.
- Components: one measured chart (dot strip, three series, muted grid) and one application view (the 500-cell sheet). No badges or pills.
- Landing: split layout, one primary action (export) and one secondary (play).

## Signs found and fixed
- Automatic hyphenation broke words mid-line in the lede and the checker path ("imbal-anced", "check_ex-port"). Paragraphs and code now use manual hyphenation; code wraps anywhere instead.
- The "both right" key swatch was close to the paper color and hard to see. It now has a hairline border.
- After the hyphenation change, list items in the key overflowed the phone width at 250% text; they now wrap inside the row. QA rerun passed 39 of 39 checks.

## Enlarged text
Tablet at 200% and phone at 250% both read as one column with no clipped or squeezed text in the final QA run.
