
# structure-tokenizer

**`structure_tokenizer`** is a linearized hierarchical tokenizer for crystal structures—symmetry-aware, near-lossless, and grammar-constrained—designed for next-token models and VAEs

It encodes a structure into a deterministic sequence of tokens and decodes it back (via asymmetric unit + space‑group expansion). Designed for ML/LLM pipelines and multimodal generation (text/PXRD/DOS ↔ structure).

## Features
- Deterministic canonicalization (`spglib`) with fixed tolerances
- Invariances: translation, rotation, permutation, conventional-cell choice
- Token grammar: `[SG] [COMP] [lattice] [Wyckoff, El, frac coords]*`
- Near-lossless via configurable binning (default frac bins: 1024)
- CLI: `stcli encode <input.cif>`, `cst decode <tokens.json>`

## Install
```bash
pip install -U pip setuptools wheel
pip install -e .
# or: pip install structure-tokenizer (once published)
```

## Quickstart
```bash
# Encode CIF → tokens (JSON)
stcli encode examples/data/Si.cif -o si_tokens.json

# Decode tokens → CIF (asymmetric unit + full conventional cell)
stcli decode si_tokens.json --out-au si_au.cif --out-full si_full.cif
```
