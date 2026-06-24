"""
Extiende el JSON base: cargos políticos, servicios, relaciones PEP/mixers, TR101–103.
No añade jurisdicciones: el catálogo completo va en build_synthetic_data.
"""
import json
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "synthetic_data.json"


def apply_extend_data(d):
    """Modifica d in-place. No toca d['jurisdicciones']."""
    if "relaciones" not in d or not isinstance(d["relaciones"], dict):
        d["relaciones"] = {}

    d["cargos_politicos"] = [
        {
            "id": "CP01",
            "titulo": "Ministro de Economia",
            "pais": "Argentina",
            "fecha_inicio": "2020-12-10",
            "fecha_fin": None,
            "tipo": "ejecutivo",
        },
        {
            "id": "CP02",
            "titulo": "Senador Nacional",
            "pais": "Venezuela",
            "fecha_inicio": "2018-01-05",
            "fecha_fin": None,
            "tipo": "legislativo",
        },
        {
            "id": "CP03",
            "titulo": "Secretario de Estado",
            "pais": "Panama",
            "fecha_inicio": "2022-07-01",
            "fecha_fin": None,
            "tipo": "ejecutivo",
        },
        {
            "id": "CP04",
            "titulo": "Director de Banco Central",
            "pais": "Brasil",
            "fecha_inicio": "2019-03-01",
            "fecha_fin": "2023-03-01",
            "tipo": "ejecutivo",
        },
        {
            "id": "CP05",
            "titulo": "Juez de Corte Suprema",
            "pais": "Uruguay",
            "fecha_inicio": "2015-06-15",
            "fecha_fin": None,
            "tipo": "judicial",
        },
    ]

    d["servicios"] = [
        {"id": "SVC01", "nombre": "TornadoFork Finance", "tipo": "mixer", "tiene_kyc": False, "esta_bloqueado": True},
        {"id": "SVC02", "nombre": "CryptoBlend Protocol", "tipo": "mixer", "tiene_kyc": False, "esta_bloqueado": True},
        {"id": "SVC03", "nombre": "ShieldMix Pro", "tipo": "mixer", "tiene_kyc": False, "esta_bloqueado": True},
        {"id": "SVC04", "nombre": "PrivacyCoin Mixer", "tipo": "mixer", "tiene_kyc": False, "esta_bloqueado": True},
        {
            "id": "SVC05",
            "nombre": "SwapAnon Exchange",
            "tipo": "exchange_sin_kyc",
            "tiene_kyc": False,
            "esta_bloqueado": True,
        },
        {
            "id": "SVC06",
            "nombre": "QuickTrade NoKYC",
            "tipo": "exchange_sin_kyc",
            "tiene_kyc": False,
            "esta_bloqueado": False,
        },
        {"id": "SVC07", "nombre": "AnonSwap", "tipo": "exchange_sin_kyc", "tiene_kyc": False, "esta_bloqueado": True},
        {
            "id": "SVC08",
            "nombre": "FastEx NoKYC",
            "tipo": "exchange_sin_kyc",
            "tiene_kyc": False,
            "esta_bloqueado": False,
        },
        {
            "id": "SVC09",
            "nombre": "DarkPool Finance",
            "tipo": "exchange_sin_kyc",
            "tiene_kyc": False,
            "esta_bloqueado": True,
        },
        {
            "id": "SVC10",
            "nombre": "GhostTrade",
            "tipo": "exchange_sin_kyc",
            "tiene_kyc": False,
            "esta_bloqueado": False,
        },
        {
            "id": "SVC11",
            "nombre": "Binance",
            "tipo": "exchange_con_kyc",
            "tiene_kyc": True,
            "esta_bloqueado": False,
        },
        {
            "id": "SVC12",
            "nombre": "Coinbase",
            "tipo": "exchange_con_kyc",
            "tiene_kyc": True,
            "esta_bloqueado": False,
        },
        {
            "id": "SVC13",
            "nombre": "Kraken",
            "tipo": "exchange_con_kyc",
            "tiene_kyc": True,
            "esta_bloqueado": False,
        },
        {"id": "SVC14", "nombre": "OKX", "tipo": "exchange_con_kyc", "tiene_kyc": True, "esta_bloqueado": False},
        {"id": "SVC15", "nombre": "Bybit", "tipo": "exchange_con_kyc", "tiene_kyc": True, "esta_bloqueado": False},
        {"id": "SVC16", "nombre": "KuCoin", "tipo": "exchange_con_kyc", "tiene_kyc": True, "esta_bloqueado": False},
        {"id": "SVC17", "nombre": "Uniswap v3", "tipo": "dex", "tiene_kyc": False, "esta_bloqueado": False},
        {
            "id": "SVC18",
            "nombre": "Curve Finance",
            "tipo": "dex",
            "tiene_kyc": False,
            "esta_bloqueado": False,
        },
        {"id": "SVC19", "nombre": "SushiSwap", "tipo": "dex", "tiene_kyc": False, "esta_bloqueado": False},
        {"id": "SVC20", "nombre": "PancakeSwap", "tipo": "dex", "tiene_kyc": False, "esta_bloqueado": False},
    ]

    d["transacciones"] = list(d.get("transacciones") or [])
    d["transacciones"] += [
        {"id": "TR101", "monto": 85000.00, "moneda": "USDT", "fecha": "2024-06-10", "estado": "completed", "tipo": "transfer"},
        {"id": "TR102", "monto": 42000.00, "moneda": "USDC", "fecha": "2024-07-22", "estado": "completed", "tipo": "transfer"},
        {"id": "TR103", "monto": 15000.00, "moneda": "USDT", "fecha": "2024-08-05", "estado": "completed", "tipo": "transfer"},
    ]

    rels = d["relaciones"]
    rels["tiene_cargo"] = [
        {"inversor_id": "INV041", "cargo_id": "CP01"},
        {"inversor_id": "INV042", "cargo_id": "CP02"},
        {"inversor_id": "INV043", "cargo_id": "CP03"},
        {"inversor_id": "INV044", "cargo_id": "CP04"},
        {"inversor_id": "INV045", "cargo_id": "CP05"},
    ]

    rels["es_familiar_de"] = [
        {"inversor_id": "INV046", "familiar_id": "INV041", "parentesco": "hijo"},
        {"inversor_id": "INV047", "familiar_id": "INV042", "parentesco": "conyuge"},
        {"inversor_id": "INV048", "familiar_id": "INV043", "parentesco": "hermano"},
        {"inversor_id": "INV049", "familiar_id": "INV044", "parentesco": "hijo"},
        {"inversor_id": "INV050", "familiar_id": "INV045", "parentesco": "conyuge"},
        {"inversor_id": "INV015", "familiar_id": "INV041", "parentesco": "padre"},
        {"inversor_id": "INV020", "familiar_id": "INV042", "parentesco": "hermano"},
        {"inversor_id": "INV030", "familiar_id": "INV043", "parentesco": "hijo"},
    ]

    rels["wallet_servicio"] = [
        {"wallet_id": "W001", "servicio_id": "SVC01", "fecha": "2024-01-15", "monto": 50000.00, "tipo_operacion": "deposit"},
        {
            "wallet_id": "W010",
            "servicio_id": "SVC02",
            "fecha": "2024-02-20",
            "monto": 75000.00,
            "tipo_operacion": "withdrawal",
        },
        {"wallet_id": "W005", "servicio_id": "SVC05", "fecha": "2024-03-10", "monto": 30000.00, "tipo_operacion": "deposit"},
        {"wallet_id": "W025", "servicio_id": "SVC03", "fecha": "2024-04-12", "monto": 22000.00, "tipo_operacion": "deposit"},
        {"wallet_id": "W015", "servicio_id": "SVC11", "fecha": "2024-01-05", "monto": 100000.00, "tipo_operacion": "deposit"},
        {"wallet_id": "W060", "servicio_id": "SVC12", "fecha": "2024-02-01", "monto": 200000.00, "tipo_operacion": "deposit"},
        {"wallet_id": "W035", "servicio_id": "SVC17", "fecha": "2024-05-01", "monto": 8000.00, "tipo_operacion": "deposit"},
    ]

    rels["realizo_transaccion"] = list(rels.get("realizo_transaccion") or [])
    rels["realizo_transaccion"] += [
        {"wallet_id": "W010", "transaccion_id": "TR101"},
        {"wallet_id": "W025", "transaccion_id": "TR102"},
        {"wallet_id": "W060", "transaccion_id": "TR103"},
    ]
    rels["recibio_fondos_de"] = list(rels.get("recibio_fondos_de") or [])
    rels["recibio_fondos_de"] += [
        {"transaccion_id": "TR101", "wallet_id": "W020"},
        {"transaccion_id": "TR102", "wallet_id": "W030"},
        {"transaccion_id": "TR103", "wallet_id": "W070"},
    ]

    d["meta"] = d.get("meta") or {}
    d["meta"]["pep_inversores"] = ["INV041", "INV042", "INV043", "INV044", "INV045"]
    d["meta"]["familiares_pep"] = ["INV046", "INV047", "INV048", "INV049", "INV050", "INV015", "INV020", "INV030"]
    d["meta"]["mixer_wallets_direct"] = ["W001 (mixer)", "W010 (mixer)", "W005 (blocked exchange)", "W025 (mixer)"]
    d["meta"]["mixer_wallets_indirect"] = ["W020 (via W010)", "W030 (via W025)"]


def main():
    with open(DATA_PATH, encoding="utf-8") as f:
        d = json.load(f)
    apply_extend_data(d)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    rels = d["relaciones"]
    print("Done.")
    print(f"  jurisdicciones: {len(d['jurisdicciones'])}")
    print(f"  cargos_politicos: {len(d['cargos_politicos'])}")
    print(f"  servicios: {len(d['servicios'])}")
    print(f"  transacciones: {len(d['transacciones'])}")
    print(f"  tiene_cargo: {len(rels['tiene_cargo'])}")
    print(f"  es_familiar_de: {len(rels['es_familiar_de'])}")
    print(f"  wallet_servicio: {len(rels['wallet_servicio'])}")


if __name__ == "__main__":
    main()
