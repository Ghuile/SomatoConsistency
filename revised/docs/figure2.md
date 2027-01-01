# Figure 2 · Diagnostic illustration

[Companion](../README.md) · [Design and limitations](design.md) · [Check the panel](../methods/check_figure2.py)

The source for the illustration is **Figure 2 on page 5 of the accompanying manuscript**, “SomatoConsistency: Reconstruction Sensitivity and Consistency Training in Synthetic Body-Fat Regression”, by Vasileios Nikolaou, Daqing Chen and Perry Xiao. The analysis and publication of Figure 2 serve only research and academic purposes. This reader includes the image check and provenance. Use an authorised copy of the paper to view the panel.

## What the four panels show

The oblique torso views show an original fit and one measurement-compatible alternative. Black faces mark arm–torso crossings. The two right-hand panels show corresponding frontal mask crops at the same scale. The models used uncropped frontal masks. The example was selected for a crossing in the original fit. It cannot identify the frequency of affected predictions or the number of changed model-input pixels.

The revised illustration uses two identically sized torso regions and two 352 × 528 pixel frontal crops from the existing author composite. Each oblique crop was resized from 520 × 597 to 460 × 528 pixels with a Lanczos filter. The frontal crops retain their original RGB samples. The printed panel measures 345 × 147 points at 360 pixels per inch. The revision used no new mesh or model input. The original rendering credits Momentum Human Rig [3] in the manuscript, © Meta Platforms, Inc. and affiliates, Apache 2.0. Provider terms and the authors’ illustration rights remain applicable.

## Check the illustration in an existing file

Run one command from the `revised/` directory, supplying the location of the file. The examples assume that the file is beside the repository directory. These commands read the existing artwork into memory and write no images. Word and source checks use the standard library. The PDF check uses pypdf and Pillow, tested with versions 6.21.4 and 13.0.0 respectively.

~~~sh
python -B -S methods/check_figure2.py ../../SomatoConsistency.docx
python -B -S methods/check_figure2.py ../../SomatoConsistency_Source.zip
python -B methods/check_figure2.py ../../SomatoConsistency.pdf
~~~

| Identity check | SHA-256 |
|---|---|
| Finished PNG, 1,725 × 735 pixels | `4207189a19faf7f243162d20e77dc55419187eea4e13a53ef445924aef62390a` |
| Decoded 8-bit RGB samples in row order | `feef0ad921f31314fb73aabf4a990b63807548ab9bc75e2a2873fa587cdf931f` |

The decoded digest permits a comparison after lossless re-encoding in the controlled PDF. A different renderer may resample an otherwise similar image. Matching the panel does not establish the identity of the entire paper, anatomical validity or permission to redistribute it.

## Companion evidence for §7

The [design table](../data/design.csv) records regional crossings on 299 of the 300 original fits. The affected faces touched the outer frontal-mask boundary in 22 of the 1,463 evaluated assets. Those denominators answer different questions. Only 180 of the 294 families met the criteria for the crossing-reduction analysis. The [diagnostic contrasts](../data/diagnostics.csv) describe the selected subset. Shape and contour changes occurred together, so the intervention does not isolate the effect of crossings.
