"""Read-only probe of the shaped v2 body: arm axis, cross-section areas along the arm (wrist = minimum), torso half-widths, leg stations (headless Blender)."""
import os

import bpy
import numpy as np

bpy.ops.wm.open_mainfile(filepath=os.environ["IN_BLEND"])
me = bpy.data.objects["Body"].data
V = np.array([v.co[:] for v in me.vertices])
N = np.array([v.normal[:] for v in me.vertices])
print("V2B verts", len(V), "bbox", V.min(0).round(3), V.max(0).round(3))

# arm: left side (x>0). start with the points clearly in the arm
for sgn, tag in ((1, "L"), (-1, "R")):
    A = V[(V[:, 0] * sgn > 0.27) & (V[:, 2] < 1.33) & (V[:, 2] > 0.55)]
    c = A.mean(0)
    u, s, vt = np.linalg.svd(A - c, full_matrices=False)
    ax = vt[0] if vt[0][2] < 0 else -vt[0]
    print("V2B arm %s: %d pts, centre %s, axis %s (angle from vertical %.1f deg)" % (tag, len(A), c.round(3), ax.round(3), np.degrees(np.arccos(abs(ax[2])))))
    # refine with a robust line through the slice centroids
    zs = np.arange(1.30, 0.55, -0.04)
    cents = []
    for z in zs:
        sl = V[(np.abs(V[:, 2] - z) < 0.02) & (V[:, 0] * sgn > 0.2)]
        if len(sl):
            cents.append((z, sl[:, 0].mean(), sl[:, 1].mean(), len(sl)))
    print("V2B arm %s slice centroids (z, x, y, n):" % tag, [tuple(round(float(q), 3) for q in r) for r in cents[::2]])
    # cross-section area along the axis from the shoulder joint
    S = np.array([sgn * 0.20, 0.0, 1.36])
    prof = []
    for t in np.arange(0.0, 0.75, 0.03):
        P = V[np.abs((V - S) @ ax - t) < 0.015]
        P = P[np.linalg.norm((P - S) - ((P - S) @ ax)[:, None] * ax, axis=1) < 0.11]
        P = P[(P[:, 0] * sgn > 0.12)]
        if len(P) > 8:
            perp = (P - S) - ((P - S) @ ax)[:, None] * ax
            prof.append((round(t, 2), round(float(np.ptp(perp @ np.array([0, 1.0, 0]))), 3), round(float(np.ptp(perp @ np.cross(ax, [0, 1.0, 0]))), 3), int(len(P))))
    print("V2B arm %s along-axis (t, y-thickness, width, n):" % tag, prof)

print("V2B torso half-width / depth by z (|x|<0.2 columns only, arms excluded):")
for z in np.arange(0.80, 1.50, 0.05):
    band = V[(np.abs(V[:, 2] - z) < 0.01) & (np.abs(V[:, 0]) < 0.23)]
    print("   z=%.2f x[%.3f, %.3f] y[%.3f, %.3f] n=%d" % (z, band[:, 0].min(), band[:, 0].max(), band[:, 1].min(), band[:, 1].max(), len(band)))
print("V2B legs by z:")
for z in (0.05, 0.10, 0.2, 0.4, 0.6, 0.8, 0.9):
    for sgn in (1, -1):
        band = V[(np.abs(V[:, 2] - z) < 0.01) & (V[:, 0] * sgn > 0)]
        print("   z=%.2f side %+d x[%.3f, %.3f] y[%.3f, %.3f]" % (z, sgn, band[:, 0].min(), band[:, 0].max(), band[:, 1].min(), band[:, 1].max()))
foot = V[V[:, 2] < 0.03]
print("V2B feet y range", foot[:, 1].min().round(3), foot[:, 1].max().round(3), "x range", foot[:, 0].min().round(3), foot[:, 0].max().round(3))
