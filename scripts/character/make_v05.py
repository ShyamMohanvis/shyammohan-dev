"""Derive hl_build_v05.py from hl_build_v04.py by exact, asserted replacements (v04 script is left untouched)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "hl_build_v04.py"), encoding="utf8").read()


def sub(old, new, count=1):
    global src
    assert src.count(old) >= 1, f"anchor not found: {old[:70]!r}"
    src = src.replace(old, new, count)


# output prefix and eye shift
sub('DO_HAIR, DO_GLASSES = E.get("HAIR", "1") == "1", E.get("GLASSES", "1") == "1"',
    'DO_HAIR, DO_GLASSES = E.get("HAIR", "1") == "1", E.get("GLASSES", "1") == "1"\n'
    'PREFIX = E.get("PREFIX", "head_v05")\nEYE_FWD = float(E.get("EYE_FWD", 0.0012))   # eyeballs moved forward to fill the fitted socket')
sub('path = os.path.join(OUT_R, f"head_v04_{key_name}.png")', 'path = os.path.join(OUT_R, f"{PREFIX}_{key_name}.png")')
sub("def make_eye(name, centre):\n", "def make_eye(name, centre):\n    centre = np.asarray(centre) + np.array([0, -EYE_FWD, 0])\n")

# manual modifier overrides (NOT optimised: values chosen by eye against the photos)
sub('V = F["V"].astype(np.float64)\n',
    'V = F["V"].astype(np.float64)\n'
    'EXTRA = {}\n'
    'for item in [s for s in os.environ.get("EXTRA_MODS", "").split(";") if s]:\n'
    '    k_, v_ = item.split("=")\n'
    '    EXTRA[k_.strip()] = float(v_)\n'
    'if EXTRA:\n'
    '    T_ = np.load(os.path.join(WORK, "face_targets.npz"), allow_pickle=True)\n'
    '    nm_ = [str(n) for n in T_["names"]]\n'
    '    D_ = T_["D"].astype(np.float64) * 0.1\n'
    '    vi_ = T_["vidx"]\n'
    '    wfit_ = dict(zip([str(n) for n in F["names"]], map(float, F["w"])))\n'
    '    dV_ = np.zeros_like(V)\n'
    '    for k_, new_ in EXTRA.items():\n'
    '        i_, old_ = nm_.index(k_), wfit_.get(k_, 0.0)\n'
    '        dV_[vi_] += (max(new_, 0) * D_[i_, 1] + max(-new_, 0) * D_[i_, 0]) - (max(old_, 0) * D_[i_, 1] + max(-old_, 0) * D_[i_, 0])\n'
    '    V = V + dV_\n')

# glasses: rounded-square (superellipse) lenses, thicker rims
sub("    Rm, a_, b_ = 0.0258, 0.0036, 0.0028      # sized to the black frames in the photo (larger, thicker than a first guess)\n"
    "    SQ = 0.93                                # slightly squarish: lenses a bit wider than tall\n",
    "    Rx, Rz, a_, b_, SE = float(E.get('GL_RX', 0.0265)), float(E.get('GL_RZ', 0.0198)), 0.0031, 0.0026, 2.8   # rounded-square lenses, thick rims\n\n"
    "    def se(th, rx, rz):\n"
    "        c_, s_ = math.cos(th), math.sin(th)\n"
    "        return rx * math.copysign(abs(c_) ** (2 / SE), c_), rz * math.copysign(abs(s_) ** (2 / SE), s_)\n")
sub("                rr = Rm + a_ * math.cos(ph)\n"
    "                ring.append(bm_.verts.new(ctr + Vector((rr * math.cos(th), b_ * math.sin(ph), rr * math.sin(th) * SQ))))",
    "                sx_, sz_ = se(th, Rx + a_ * math.cos(ph), Rz + a_ * math.cos(ph))\n"
    "                ring.append(bm_.verts.new(ctr + Vector((sx_, b_ * math.sin(ph), sz_))))")
sub("Vector((Rm * math.cos(2 * math.pi * k / 48), 0, Rm * math.sin(2 * math.pi * k / 48) * SQ))) for k in range(48)]",
    "Vector((se(2 * math.pi * k / 48, Rx, Rz)[0], 0, se(2 * math.pi * k / 48, Rx, Rz)[1]))) for k in range(48)]")
sub("x_out = c[0] + sgn * (Rm + a_)", "x_out = c[0] + sgn * (Rx + a_)")
sub("(cl[0] - Rm - a_ * 0.5, y_front, cl[2] + 0.010)", "(cl[0] - Rx - a_ * 0.5, y_front, cl[2] + 0.010)")
sub("(cr[0] + Rm + a_ * 0.5, y_front, cr[2] + 0.010)", "(cr[0] + Rx + a_ * 0.5, y_front, cr[2] + 0.010)")

# hair: add a large, slow wave on top of the tight curl; longer front fringe
sub("        guide = c_pts + curl\n",
    "        r_b, lam_b, ph_b = rng.uniform(0.007, 0.013) * (0.4 + top), rng.uniform(0.05, 0.085), rng.uniform(0, 6.28)\n"
    "        env_b = np.minimum(1.0, s / 0.02)\n"
    "        ang_b = 2 * math.pi * s / lam_b + ph_b\n"
    "        wave = r_b * ((np.cos(ang_b) - np.cos(ph_b)) * env_b)[:, None] * u + r_b * ((np.sin(ang_b) - np.sin(ph_b)) * env_b)[:, None] * v\n"
    "        guide = c_pts + curl + wave\n")
sub("if not fringe else 0.034", "if not fringe else 0.046")
# eyes: darker iris and greyer sclera (matches the photo), heavier lashes
sub("e2.color = (0.055, 0.026, 0.012, 1)", "e2.color = (0.026, 0.013, 0.007, 1)")
sub("e3.color = (0.11, 0.05, 0.02, 1)", "e3.color = (0.055, 0.027, 0.012, 1)")
sub("ramp.color_ramp.elements[0].color = (0.78, 0.74, 0.70, 1)", "ramp.color_ramp.elements[0].color = (0.60, 0.56, 0.53, 1)")
sub("for _ in range(38):", "for _ in range(95):")
sub("[0.00005] * len(lash_strands)", "[0.00007] * len(lash_strands)")
# bare (no hair/glasses/brows/lashes) renders with transparent film, for like-for-like comparison with a FaceBuilder head
sub('photo = VIEW_PHOTO[key_name]', 'photo = VIEW_PHOTO.get(key_name, key_name + ".jpg")')
sub("if brow_strands:", "if brow_strands and E.get('BARE') != '1':")
sub("if lash_strands:", "if lash_strands and E.get('BARE') != '1':")
sub('sc.render.image_settings.file_format = "PNG"',
    'sc.render.image_settings.file_format = "PNG"\nsc.render.film_transparent = E.get("TRANSPARENT") == "1"\nif sc.render.film_transparent:\n    sc.render.image_settings.color_mode = "RGBA"')
open(os.path.join(HERE, "hl_build_v05.py"), "w", encoding="utf8").write(src)
print("wrote hl_build_v05.py", len(src.splitlines()), "lines")
