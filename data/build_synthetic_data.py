"""
Ensambla synthetic_data.json: generador base + jurisdicciones_completas + capas extend.
Los listados masivos (personas.json, empresas.json) se cargan en el seed, no en este JSON.

Uso: python build_synthetic_data.py
Modo grande: SEED_SIZE=large python build_synthetic_data.py
"""
import json
import os
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
ROOT = DATA_DIR.parent
sys.path.insert(0, str(DATA_DIR))
sys.path.insert(0, str(ROOT / "scripts"))

from generate_data import build_data  # noqa: E402
from extend_data import apply_extend_data  # noqa: E402
from extend_casos import apply_extend_casos  # noqa: E402

OUT = DATA_DIR / "synthetic_data.json"
JURIS_FILE = DATA_DIR / "jurisdicciones_completas.json"


def main():
    seed_size = os.getenv("SEED_SIZE", "small").lower()

    with open(JURIS_FILE, encoding="utf-8") as f:
        juris = json.load(f)
    d = build_data()
    d["jurisdicciones"] = juris
    apply_extend_data(d)
    apply_extend_casos(d)

    if seed_size == "large":
        print("SEED_SIZE=large: generando cadenas de benchmarking...")
        from generate_large_data import apply_large_data  # noqa: E402
        apply_large_data(d)

    d["meta"] = d.get("meta") or {}
    d["meta"]["seed_size"] = seed_size
    d["meta"]["jurisdicciones_fuente"] = "jurisdicciones_completas.json"
    d["meta"]["bulk_personas_archivo"] = "personas.json (carga en seed)"
    d["meta"]["bulk_empresas_archivo"] = "empresas.json (carga en seed)"

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    r = d["relaciones"]
    print(f"Escrito: {OUT}  [SEED_SIZE={seed_size}]")
    print(f"  jurisdicciones:    {len(d['jurisdicciones'])}")
    print(f"  inversores:        {len(d['inversores'])}")
    print(f"  entidades:         {len(d['entidades_legales'])}")
    print(f"  wallets:           {len(d['wallets'])}")
    print(f"  transacciones:     {len(d['transacciones'])}")
    print(f"  servicios:         {len(d.get('servicios', []))}")
    print(f"  es_subsidiaria_de: {len(r.get('es_subsidiaria_de', []))}")
    print(f"  entidad_aparece_en:{len(r.get('entidad_aparece_en', []))}")


if __name__ == "__main__":
    main()
