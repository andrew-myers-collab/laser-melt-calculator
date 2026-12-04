"""Materials CSV reader. Each row is checked for rule IN006."""

import csv
from pathlib import Path

COLUMNS = ["name", "density_kg_m3", "cp_J_kgK", "k_W_mK", "t_melt_C", "latent_J_kg"]
DEFAULT_FILE = Path(__file__).parent / "data" / "materials.csv"


def load_materials(path=None):
    """Return (good, bad). good maps name to a dict. bad maps name to a message."""
    good, bad = {}, {}
    with open(path or DEFAULT_FILE, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            name = (row.get("name") or "").strip()
            if not name:
                continue
            problem = None
            mat = {"name": name, "note": (row.get("note") or "").strip()}
            for col in COLUMNS[1:]:
                raw = row.get(col)
                if raw is None or str(raw).strip() == "":
                    problem = "missing column or value: " + col
                    break
                try:
                    value = float(raw)
                except ValueError:
                    problem = "not a number in " + col + ": " + str(raw)
                    break
                if not value > 0:
                    problem = col + " must be greater than 0"
                    break
                mat[col] = value
            if problem:
                bad[name] = problem
            else:
                good[name] = mat
    return good, bad
