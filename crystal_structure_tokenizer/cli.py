import json
import click
from pathlib import Path
from pymatgen.core import Structure
from .tokenizer import encode_to_dict, decode_from_dict


@click.group()
def main():
    """CST — crystal-structure-tokenizer CLI."""
    pass


@main.command()
@click.argument("input_struct", type=click.Path(exists=True))
@click.option(
    "-o",
    "--out",
    "out_path",
    type=click.Path(),
    default=None,
    help="Output JSON for tokens.",
)
def encode(input_struct, out_path):
    """Encode CIF/POSCAR/JSON structure → token JSON."""
    s = Structure.from_file(input_struct)
    obj = encode_to_dict(s)
    if out_path is None:
        out_path = Path(input_struct).with_suffix(".tokens.json")
    with open(out_path, "w") as f:
        json.dump(obj, f, indent=2)
    click.echo(f"Wrote tokens to {out_path}")


@main.command()
@click.argument("tokens_json", type=click.Path(exists=True))
@click.option(
    "--out-au",
    type=click.Path(),
    default=None,
    help="Output CIF for asymmetric unit.",
)
@click.option(
    "--out-full",
    type=click.Path(),
    default=None,
    help="Output CIF for conventional full cell.",
)
def decode(tokens_json, out_au, out_full):
    """Decode tokens JSON → CIFs (AU and full conventional cell)."""
    with open(tokens_json, "r") as f:
        obj = json.load(f)
    au, full = decode_from_dict(obj)
    if out_au is None:
        out_au = Path(tokens_json).with_suffix(".au.cif")
    if out_full is None:
        out_full = Path(tokens_json).with_suffix(".full.cif")
    au.to(filename=str(out_au))
    full.to(filename=str(out_full))
    click.echo(f"Wrote AU CIF:   {out_au}")
    click.echo(f"Wrote FULL CIF: {out_full}")


if __name__ == "__main__":
    main()
