"""NumPy reference calculations for paired masks and regional face crossings.

See docs/panel_metrics.md. Inputs are existing aligned arrays. The standalone
example uses only invented numbers and emits aggregate counts.
"""
import numpy as np


def _binary(values, ndim):
    a = np.asarray(values)
    if a.ndim != ndim or not a.size or a.dtype.kind not in "buif":
        raise ValueError("Expected a nonempty numeric or Boolean binary array")
    if not (np.isin(a, (0, 1)).all() or np.isin(a, (0, 255)).all()):
        raise ValueError("Expected a single binary encoding, 0/1 or 0/255")
    return a != 0


def mask_change(before, after):
    """Compare two full masks on the same grid. Foreground is nonzero."""
    original = _binary(before, 2)
    revised = _binary(after, 2)
    if original.shape != revised.shape:
        raise ValueError("Mask grids differ")
    gained = int(np.count_nonzero(revised & ~original))
    lost = int(np.count_nonzero(original & ~revised))
    both = int(np.count_nonzero(original & revised))
    changed = gained + lost
    union = both + changed
    return dict(gained=gained, lost=lost, changed=changed,
                changed_fraction=changed / original.size,
                iou=both / union if union else None)


def mask_summary(pairs):
    """Equal weight per supplied mask pair, including unchanged pairs."""
    counts = [mask_change(old, new)["changed"] for old, new in pairs]
    if not counts:
        raise ValueError("No paired masks")
    median, p95 = np.quantile(counts, (0.5, 0.95), method="linear")
    return dict(pairs=len(counts), changed_pairs=int(np.count_nonzero(counts)),
                median_changed=float(median), p95_changed=float(p95))


def _section(points, distances, axis):
    """Project the two plane-cut endpoints onto their common line."""
    distances = np.where(np.abs(distances) <= 1e-13, 0.0, distances)
    coordinate = points @ axis
    hits = list(coordinate[distances == 0])
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = distances[i], distances[j]
        if (a < 0 < b) or (b < 0 < a):
            t = a / (a - b)
            hits.append(coordinate[i] + t * (coordinate[j] - coordinate[i]))
    # Both signs and an optional on-plane vertex give two endpoints.
    if len(hits) != 2:
        raise ArithmeticError("Ambiguous plane section")
    return min(hits), max(hits)


def _strict_length(x, y, nx, ny, shared, tolerance):
    """Length in metres, or zero when no strict transverse crossing exists."""
    if len(shared) >= 2:
        return 0.0
    direction = np.cross(nx, ny)
    norm = np.linalg.norm(direction)
    if norm <= 1e-10:
        return 0.0
    da = (x - y[0]) @ ny
    db = (y - x[0]) @ nx
    for distances in (da, db):
        if distances.min() >= -tolerance or distances.max() <= tolerance:
            return 0.0
    direction /= norm
    # A shared vertex lies on both planes. Set its line coordinate to zero.
    origin = x[shared[0]] if shared else x[0]
    a, b = _section(x - origin, da, direction)
    c, d = _section(y - origin, db, direction)
    left, right = max(a, c), min(b, d)
    if right - left <= tolerance:
        return 0.0
    if shared and max(abs(left), abs(right)) <= tolerance:
        return 0.0
    return float(right - left)


def regional_crossings(vertices_m, faces, arm_faces, torso_faces, tolerance_m=1e-8):
    """Check the selected arm faces against the selected torso faces.

    The two disjoint masks are per face. Vertices are in metres and face
    indices start at zero. Return strict pairs and their aggregate measures.
    """
    v = np.asarray(vertices_m)
    f = np.asarray(faces)
    if v.ndim != 2 or v.shape[1] != 3 or v.dtype.kind not in "uif":
        raise ValueError("Expected real vertex coordinates with three columns")
    v = v.astype(np.float64, copy=False)
    if not np.isfinite(v).all():
        raise ValueError("Non-finite coordinates")
    if f.ndim != 2 or f.shape[1] != 3 or f.dtype.kind not in "ui":
        raise ValueError("Expected triangular faces with integer indices")
    if np.any(f < 0) or np.any(f >= len(v)):
        raise ValueError("Invalid vertex index")
    arm, torso = _binary(arm_faces, 1), _binary(torso_faces, 1)
    if len(arm) != len(f) or len(torso) != len(f) or (arm & torso).any():
        raise ValueError("Face masks must match the face list and be disjoint")
    if not arm.any() or not torso.any():
        raise ValueError("Both regions need selected faces")
    if not np.isfinite(tolerance_m) or tolerance_m <= 1e-13:
        raise ValueError("Tolerance must exceed the numerical plane snap distance")

    coordinates = v[f]
    normals = np.cross(coordinates[:, 1] - coordinates[:, 0],
                       coordinates[:, 2] - coordinates[:, 0])
    area2 = np.linalg.norm(normals, axis=1)
    valid = area2 > 1e-14
    normals[valid] /= area2[valid, None]
    low, high = coordinates.min(axis=1), coordinates.max(axis=1)
    other = np.flatnonzero(torso & valid)
    pairs = []
    affected = set()
    length_m = 0.0
    # Bound temporary storage to one arm face against the torso list.
    for i in np.flatnonzero(arm & valid):
        nearby = np.all((low[other] <= high[i] + tolerance_m) &
                        (high[other] + tolerance_m >= low[i]), axis=1)
        for j in other[nearby]:
            shared = [k for k, index in enumerate(f[i]) if index in f[j]]
            length = _strict_length(coordinates[i], coordinates[j], normals[i],
                                    normals[j], shared, tolerance_m)
            if length:
                pairs.append((int(i), int(j)))
                affected.update((int(i), int(j)))
                length_m += length
    return dict(pair_count=len(pairs), pairs=tuple(pairs),
                segment_length_m=length_m,
                affected_area_m2=float(area2[sorted(affected)].sum() / 2),
                degenerate_faces=int(np.count_nonzero((arm | torso) & ~valid)))


def main():
    change = mask_change([[1, 0, 0], [0, 1, 0]], [[0, 1, 0], [0, 1, 0]])
    print("Gained, lost, changed:", change["gained"], change["lost"], change["changed"])
    points = [(0, 0, 0), (3, 0, 0), (0, 3, 0),
              (1, -1, -1), (1, 3, -1), (1, 1, 1)]
    check = regional_crossings(points, [[0, 1, 2], [3, 4, 5]], [1, 0], [0, 1])
    print("Strict pairs:", check["pair_count"], "total length (m):", check["segment_length_m"])


if __name__ == "__main__":
    main()
