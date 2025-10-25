from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer


def canonicalize(
    struct: Structure,
    symprec: float = 1e-3,
    angle_tolerance: float = 5.0,
):
    sga = SpacegroupAnalyzer(struct, symprec=symprec, angle_tolerance=angle_tolerance)
    std = sga.get_conventional_standard_structure()

    # Re-run symmetry analysis on the conventional cell to align Wyckoff data with its sites.
    std_sga = SpacegroupAnalyzer(std, symprec=symprec, angle_tolerance=angle_tolerance)
    spg = std_sga.get_space_group_number()
    ds = std_sga.get_symmetry_dataset()

    wy = list(ds.wyckoffs)
    fracs = std.frac_coords % 1.0 # just incase if coordinates are out of bounds
    species = [str(sp.specie) for sp in std]

    order = sorted(range(len(std)), key=lambda i: (wy[i], species[i], *fracs[i]))
    fracs = fracs[order]
    species = [species[i] for i in order]
    wy = [wy[i] for i in order]
    return std, spg, wy, species, fracs


if __name__ == "__main__":
    from pymatgen.core import Structure
    from pymatgen.core.lattice import Lattice

    struct = Structure(
        Lattice.cubic(3.0),
        ["Si", "Si"],
        [[0, 0, 0], [0.25, 0.25, 0.25]],
    )

    std, spg, wy, species, fracs = canonicalize(struct)
    print("Spacegroup:", spg)
