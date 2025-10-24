import argparse
from pathlib import Path

from pymatgen.core import Structure
from pymatgen.analysis.structure_matcher import StructureMatcher

from crystal_structure_tokenizer.matcher import structures_match


def load_structure(path: Path) -> Structure:
    if not path.exists():
        raise FileNotFoundError(f"Structure file not found: {path}")
    return Structure.from_file(path)


def compare_structures(orig_path: Path, decoded_path: Path) -> None:
    orig = load_structure(orig_path)
    decoded = load_structure(decoded_path)

    matches = structures_match(orig, decoded, primitive_cell=False)
    print(f"Structures match? {matches}")

    if not matches:
        print("Structures are not symmetry-equivalent under current tolerances.")
        return

    matcher = StructureMatcher(
        primitive_cell=False,
        ltol=0.2,
        stol=0.3,
        angle_tol=5.0,
    )
    rms = matcher.get_rms_dist(orig, decoded)
    transform = matcher.get_transformation(orig, decoded)

    print(f"RMS displacement (cartesian, Å): {rms}")
    if transform is not None:
        matrix, translation, mapping = transform
        print("Transformation matrix (orig → decoded):")
        for row in matrix:
            print("  ", row)
        print(f"Translation vector: {translation}")
        print(f"Site mapping (orig index → decoded index): {mapping}")

    lat_o = orig.lattice
    lat_d = decoded.lattice
    print("\nOriginal lattice abc:", lat_o.abc)
    print("Decoded lattice abc: ", lat_d.abc)
    print(
        "Delta lattice abc:  ",
        tuple(round(d - o, 6) for d, o in zip(lat_d.abc, lat_o.abc)),
    )
    print("Original angles:", lat_o.angles)
    print("Decoded angles: ", lat_d.angles)
    print(
        "Delta angles:  ",
        tuple(round(d - o, 6) for d, o in zip(lat_d.angles, lat_o.angles)),
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compare original and decoded crystal structures for equivalence."
    )
    parser.add_argument(
        "original", type=Path, help="Path to the original CIF/structure file."
    )
    parser.add_argument(
        "decoded",
        type=Path,
        help="Path to the decoded CIF/structure file (typically decoded_full.cif).",
    )
    args = parser.parse_args()

    compare_structures(args.original, args.decoded)


if __name__ == "__main__":
    main()
