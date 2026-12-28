# Measuring mask changes and regional crossings

The [display map](display_map.tsv) links the archived tables and figures to their locations in the paper. External surface comparisons appear only in the archive.

Run the self-contained example and tests from the repository root with Python and NumPy 1.22 or later.

```sh
python -B methods/panel_metrics.py
python -B methods/test_panel_metrics.py
```

The artificial example has one gained and one lost pixel. Two analytic triangles have one strict crossing of length 2 metres. No study files are read. The functions operate on existing arrays that the reader is authorised to use.

## Binary changes behind archived Figure 4

`mask_change(before, after)` accepts two nonempty two-dimensional arrays of identical shape. Supply the full aligned input grid before and after the intervention. Use Boolean, 0/1 or 0/255 values, with nonzero marking foreground. Keep the camera, resolution and preprocessing fixed.

| Output | Definition |
|---|---|
| `gained`, `lost` | Background becoming foreground and foreground becoming background, respectively |
| `changed` | Sum of these two counts, equal to the number of differing pixels |
| `changed_fraction` | Changed pixels divided by all pixels in the grid |
| `iou` | Shared foreground divided by foreground union, or `None` when both masks are empty |

`mask_summary(pairs)` takes an iterable of before/after pairs. Use one comparable set of inputs per view. Each pair contributes once, including zero changes. The result gives pair counts, the number with any change, and the median and linear 95th percentile of the pixel counts. A percentile may fall between observations. The function does not select examples, crop masks or reconstruct a panel.

## Regional check behind Figure 2

`regional_crossings(vertices_m, faces, arm_faces, torso_faces)` accepts existing indexed triangle geometry. Supply finite vertex positions in metres, shape `(V, 3)`, and zero-based integer vertex indices, shape `(F, 3)`. The two binary arrays of length `F` must select disjoint, nonempty face sets. Provide both arm regions in the first mask and the combined torso region, excluding arm faces, in the second. The function cannot infer anatomical labels.

The routine screens candidate pairs by bounding boxes. A strict crossing requires both triangles to extend beyond the opposite plane on both sides by more than `tolerance_m` (default 10⁻⁸ m). Their plane sections must overlap along the common line by more than that tolerance. A shared edge or isolated shared vertex does not count. A crossing beyond a shared vertex can count.

The calculation excludes faces with twice-area at most 10⁻¹⁴ m² and pairs whose unit normals have cross-product magnitude at most 10⁻¹⁰. Distances within 10⁻¹³ m of a plane are snapped to zero during endpoint calculation. The tolerance must exceed that snap distance.

The result includes zero-based `(arm, torso)` face pairs, their count, summed pairwise segment length in metres, the area of distinct affected triangles in square metres and the number of degenerate selected faces. A face can contribute to several pairs but contributes its area once. These measures do not estimate a volume.

This independent implementation illustrates the strict criterion on small inputs. Only analytic cases were tested. It does not reconstruct the study's face masks, classify every kind of contact or establish agreement on the original geometry. It generates no meshes, renders or figure assets.
