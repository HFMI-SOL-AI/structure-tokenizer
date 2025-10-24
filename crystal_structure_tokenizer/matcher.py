from collections.abc import Mapping, Sequence
from typing import Any, Tuple, Union

from pymatgen.analysis.structure_matcher import StructureMatcher
from pymatgen.core import Structure

from .config import DEFAULT_CONFIG, TokenizerConfig
from .tokenizer import decode, decode_from_dict


def structures_match(
    struct_a: Structure,
    struct_b: Structure,
    *,
    ltol: float = 0.2,
    stol: float = 0.3,
    angle_tol: float = 5.0,
    primitive_cell: bool = False,
    scale: bool = True,
    attempt_supercell: bool = True,
    matcher_kwargs: dict[str, Any] | None = None,
) -> bool:
    """Return True if two structures are symmetry-equivalent within tolerances.

    Parameters
    ----------
    struct_a, struct_b
        Pymatgen ``Structure`` objects to compare.
    ltol, stol, angle_tol
        Lattice, site, and angular tolerances forwarded to ``StructureMatcher``.
    primitive_cell, scale, attempt_supercell
        Additional ``StructureMatcher`` options controlling cell normalization.
    matcher_kwargs
        Optional dictionary of extra keyword arguments for ``StructureMatcher``.
    """

    kwargs: dict[str, Any] = matcher_kwargs.copy() if matcher_kwargs else {}
    kwargs.setdefault("ltol", ltol)
    kwargs.setdefault("stol", stol)
    kwargs.setdefault("angle_tol", angle_tol)
    kwargs.setdefault("primitive_cell", primitive_cell)
    kwargs.setdefault("scale", scale)
    kwargs.setdefault("attempt_supercell", attempt_supercell)

    matcher = StructureMatcher(**kwargs)
    return matcher.fit(struct_a, struct_b)


TokenInput = Union[Sequence[str], Mapping[str, Any]]


def tokens_match(
    tokens_a: TokenInput,
    tokens_b: TokenInput,
    *,
    cfg: TokenizerConfig = DEFAULT_CONFIG,
    compare: str = "full",
    **matcher_kwargs: Any,
) -> bool:
    """Return True if two token sequences decode to matching structures.

    Parameters
    ----------
    tokens_a, tokens_b
        Token sequences (list/tuple of strings) or dict payloads from
        :func:`encode_to_dict`.
    cfg
        Tokenizer configuration to use when decoding raw token lists.
        Ignored when the input is an encoded dict (config embedded there).
    compare
        Which decoded structure to compare: ``"full"`` (default) or ``"au"``.
    matcher_kwargs
        Optional keyword arguments forwarded to :func:`structures_match`.
    """

    def _decode(obj: TokenInput) -> Tuple[Structure, Structure]:
        if isinstance(obj, Mapping):
            return decode_from_dict(obj)
        if isinstance(obj, Sequence) and all(isinstance(tok, str) for tok in obj):
            return decode(list(obj), cfg)
        raise TypeError("tokens must be a sequence of strings or an encode_to_dict mapping")

    au_a, full_a = _decode(tokens_a)
    au_b, full_b = _decode(tokens_b)

    if compare not in {"full", "au"}:
        raise ValueError("compare must be 'full' or 'au'")

    struct_a = full_a if compare == "full" else au_a
    struct_b = full_b if compare == "full" else au_b

    return structures_match(struct_a, struct_b, **matcher_kwargs)
