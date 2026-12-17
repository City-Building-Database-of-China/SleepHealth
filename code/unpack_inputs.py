"""Extract the Beijing EnergyPlus inputs for the main analysis."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile


def main():
    ArgumentParser(description=__doc__).parse_args()
    root = Path(__file__).resolve().parent / "data" / "energyplus_outputs"
    for category in ("IndoorEnv", "Energy", "Capacity"):
        dest = (root / category).resolve()
        for archive in sorted(dest.glob("*.zip")):
            with ZipFile(archive) as z:
                for member in z.infolist():
                    if not (dest / member.filename).resolve().is_relative_to(dest):
                        raise ValueError(f"Invalid archive path in {archive.name}")
                z.extractall(dest)
                print(archive.name, len(z.infolist()), "files")


if __name__ == "__main__":
    main()
