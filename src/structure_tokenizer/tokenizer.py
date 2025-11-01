from collections import Counter
from typing import List, Dict, Any
from pymatgen.core.lattice import Lattice
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

from .config import TokenizerConfig, DEFAULT_CONFIG
from .quant import to_bin, from_bin
from .canon import canonicalize


def encode(struct, cfg: TokenizerConfig = DEFAULT_CONFIG) -> List[str]:
    std, spg, wy, species, fracs = canonicalize(
        struct, cfg.symprec, cfg.angle_tolerance
    )
    composition = Counter(species)
    assert sum(composition.values()) == len(std)
    comp_items = sorted(composition.items())
    lat = std.lattice
    a, b, c = lat.a, lat.b, lat.c
    alpha, beta, gamma = lat.angles
    tokens: List[str] = ["[BOS]", "[VER:2]", f"[SG:{spg}]"]
    tokens.append("[COMP]")
    for el, count in comp_items:
        tokens.append(f"[El:{el}]")
        tokens.append(f"[Count:{count}]")
    tokens.append("[ENDCOMP]")
    tokens += [f"[a:{to_bin(a, cfg.bins.a_lo, cfg.bins.a_hi, cfg.bins.L_bins)}]"]
    tokens += [f"[b/a:{to_bin(b / a, cfg.bins.r_lo, cfg.bins.r_hi, cfg.bins.L_bins)}]"]
    tokens += [f"[c/a:{to_bin(c / a, cfg.bins.r_lo, cfg.bins.r_hi, cfg.bins.L_bins)}]"]
    tokens += [
        f"[alpha:{to_bin(alpha, cfg.bins.ang_lo, cfg.bins.ang_hi, cfg.bins.A_bins)}]"
    ]
    tokens += [
        f"[beta:{to_bin(beta, cfg.bins.ang_lo, cfg.bins.ang_hi, cfg.bins.A_bins)}]"
    ]
    tokens += [
        f"[gamma:{to_bin(gamma, cfg.bins.ang_lo, cfg.bins.ang_hi, cfg.bins.A_bins)}]"
    ]
    tokens += [f"[Z:{len(std)}]"]
    for (fx, fy, fz), el, w in zip(fracs, species, wy):
        tokens += [
            f"[WY:{w}]",
            f"[El:{el}]",
            f"[fx:{to_bin(float(fx), 0.0, 1.0, cfg.bins.F_bins)}]",
            f"[fy:{to_bin(float(fy), 0.0, 1.0, cfg.bins.F_bins)}]",
            f"[fz:{to_bin(float(fz), 0.0, 1.0, cfg.bins.F_bins)}]",
        ]
    tokens += ["[EOS]"]
    return tokens


def encode_to_dict(struct, cfg: TokenizerConfig = DEFAULT_CONFIG) -> Dict[str, Any]:
    toks = encode(struct, cfg)
    return {
        "version": 2,
        "tokens": toks,
        "config": {
            "symprec": cfg.symprec,
            "angle_tolerance": cfg.angle_tolerance,
            "bins": {
                "L_bins": cfg.bins.L_bins,
                "A_bins": cfg.bins.A_bins,
                "F_bins": cfg.bins.F_bins,
                "a_lo": cfg.bins.a_lo,
                "a_hi": cfg.bins.a_hi,
                "r_lo": cfg.bins.r_lo,
                "r_hi": cfg.bins.r_hi,
                "ang_lo": cfg.bins.ang_lo,
                "ang_hi": cfg.bins.ang_hi,
            },
        },
    }


def _parse_bin(tok: str, key: str) -> int:
    assert tok.startswith(f"[{key}:") and tok.endswith("]"), f"Bad token: {tok}"
    return int(tok[len(key) + 2 : -1])


def decode(tokens: List[str], cfg: TokenizerConfig = DEFAULT_CONFIG):
    it = iter(tokens)
    assert next(it) == "[BOS]"
    ver = next(it)
    assert ver.startswith("[VER:")
    sg_tok = next(it)
    assert sg_tok.startswith("[SG:")
    spg = int(sg_tok[4:-1])

    comp_tok = next(it)
    assert comp_tok == "[COMP]"
    comp_counts: Dict[str, int] = {}
    for tok in it:
        if tok == "[ENDCOMP]":
            break
        assert tok.startswith("[El:")
        el = tok[4:-1]
        cnt_tok = next(it)
        assert cnt_tok.startswith("[Count:")
        cnt = int(cnt_tok[7:-1])
        comp_counts[el] = cnt
    else:
        raise AssertionError("Composition block missing [ENDCOMP]")

    a_k = _parse_bin(next(it), "a")
    ba_k = _parse_bin(next(it), "b/a")
    ca_k = _parse_bin(next(it), "c/a")
    al_k = _parse_bin(next(it), "alpha")
    be_k = _parse_bin(next(it), "beta")
    ga_k = _parse_bin(next(it), "gamma")

    a = from_bin(a_k, cfg.bins.a_lo, cfg.bins.a_hi, cfg.bins.L_bins)
    b_a = from_bin(ba_k, cfg.bins.r_lo, cfg.bins.r_hi, cfg.bins.L_bins)
    c_a = from_bin(ca_k, cfg.bins.r_lo, cfg.bins.r_hi, cfg.bins.L_bins)
    b, c = b_a * a, c_a * a
    alpha = from_bin(al_k, cfg.bins.ang_lo, cfg.bins.ang_hi, cfg.bins.A_bins)
    beta = from_bin(be_k, cfg.bins.ang_lo, cfg.bins.ang_hi, cfg.bins.A_bins)
    gamma = from_bin(ga_k, cfg.bins.ang_lo, cfg.bins.ang_hi, cfg.bins.A_bins)

    z_tok = next(it)
    assert z_tok.startswith("[Z:")
    z_val = int(z_tok[3:-1])
    assert sum(comp_counts.values()) == z_val

    sites = []
    for tok in it:
        if tok == "[EOS]":
            break
        assert tok.startswith("[WY:")
        wy = tok[4:-1]
        el = next(it)
        assert el.startswith("[El:")
        el = el[4:-1]
        fx = from_bin(_parse_bin(next(it), "fx"), 0.0, 1.0, cfg.bins.F_bins)
        fy = from_bin(_parse_bin(next(it), "fy"), 0.0, 1.0, cfg.bins.F_bins)
        fz = from_bin(_parse_bin(next(it), "fz"), 0.0, 1.0, cfg.bins.F_bins)
        sites.append((el, wy, (fx, fy, fz)))

    lat = Lattice.from_parameters(a, b, c, alpha, beta, gamma)
    elements = [s[0] for s in sites]
    fracs = [s[2] for s in sites]
    au = Structure(
        lattice=lat,
        species=elements,
        coords=fracs,
        to_unit_cell=True,
        coords_are_cartesian=False,
    )

    sga = SpacegroupAnalyzer(
        au, symprec=cfg.symprec, angle_tolerance=cfg.angle_tolerance
    )
    full = sga.get_conventional_standard_structure()
    return au, full


def decode_from_dict(obj: Dict[str, Any]):
    tokens = obj["tokens"]
    cfg = DEFAULT_CONFIG  # could parse obj["config"] if you evolve versions
    return decode(tokens, cfg)
