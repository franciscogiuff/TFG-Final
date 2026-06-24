"""
Casos A/B adicionales. Las jurisdicciones deben existir ya en jurisdicciones_completas.
Mapeo respecto a los ids del script antiguo: BVI J11→J240, RU J14→J193, CY J15→J64,
LU J16→J139, ES J17→J76, US J18→J06, PA J19→J04.
"""
import json
import sys
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "synthetic_data.json"

# IDs alineados con data/jurisdicciones_completas.json
J_BVI = "J240"
J_RU = "J193"
J_CY = "J64"
J_LU = "J139"
J_ES = "J76"
J_US = "J06"
J_PA = "J04"


def apply_extend_casos(d):
    """Requiere apply_extend_data previo (cargos_politicos, servicios). Modifica d in-place."""
    if "cargos_politicos" not in d or "servicios" not in d:
        print("Error: falta la capa extend_data (cargos_politicos, servicios).", file=sys.stderr)
        sys.exit(1)

    d["entidades_legales"] = list(d.get("entidades_legales") or [])
    d["entidades_legales"] += [
        {
            "id": "CASO_A_ENT_01",
            "nombre": "Black Sea Capital Ltd.",
            "tipo": "holding",
            "jurisdiccion_id": J_BVI,
            "fecha_constitucion": "2018-06-15",
        },
        {
            "id": "CASO_A_ENT_02",
            "nombre": "Helios Investment Holdings S.A.",
            "tipo": "holding",
            "jurisdiccion_id": J_CY,
            "fecha_constitucion": "2019-03-20",
        },
        {
            "id": "CASO_A_ENT_03",
            "nombre": "Meridian European Growth Fund SICAV",
            "tipo": "fondo",
            "jurisdiccion_id": J_LU,
            "fecha_constitucion": "2020-01-10",
        },
        {
            "id": "CASO_A_ENT_04",
            "nombre": "Adriatica Real Estate Investments S.L.",
            "tipo": "empresa",
            "jurisdiccion_id": J_ES,
            "fecha_constitucion": "2020-08-25",
        },
        {
            "id": "CASO_A_ENT_05",
            "nombre": "Punta Capital S.A.",
            "tipo": "empresa",
            "jurisdiccion_id": "J03",
            "fecha_constitucion": "2021-11-30",
        },
        {
            "id": "CASO_B_ENT_01",
            "nombre": "MendozaFam Holdings LLC",
            "tipo": "holding",
            "jurisdiccion_id": J_US,
            "fecha_constitucion": "2019-07-01",
        },
        {
            "id": "CASO_B_ENT_02",
            "nombre": "Southern Cone Ventures S.A.",
            "tipo": "empresa",
            "jurisdiccion_id": "J03",
            "fecha_constitucion": "2020-04-15",
        },
        {
            "id": "CASO_B_ENT_03",
            "nombre": "Río Plata Token Fund",
            "tipo": "fondo",
            "jurisdiccion_id": "J01",
            "fecha_constitucion": "2021-09-01",
        },
    ]

    d["inversores"] = list(d.get("inversores") or [])
    d["inversores"] += [
        {
            "id": "CASO_A_INV_00",
            "nombre": "Vladislav Morozov",
            "tipo": "individual",
            "jurisdiccion_id": J_RU,
            "estado_kyc": "verified",
            "nivel_riesgo": "high",
            "fecha_registro": "2021-05-10",
        },
        {
            "id": "CASO_A_INV_FACHADA",
            "nombre": "Punta Capital S.A.",
            "tipo": "institucional",
            "jurisdiccion_id": "J03",
            "estado_kyc": "verified",
            "nivel_riesgo": "low",
            "fecha_registro": "2022-01-20",
        },
        {
            "id": "CASO_B_INV_PEP",
            "nombre": "Aurelio Mendoza",
            "tipo": "individual",
            "jurisdiccion_id": J_PA,
            "estado_kyc": "verified",
            "nivel_riesgo": "medium",
            "fecha_registro": "2020-02-01",
        },
        {
            "id": "CASO_B_INV_ESPOSA",
            "nombre": "Carmen Ruiz de Mendoza",
            "tipo": "individual",
            "jurisdiccion_id": J_PA,
            "estado_kyc": "verified",
            "nivel_riesgo": "medium",
            "fecha_registro": "2020-02-01",
        },
        {
            "id": "CASO_B_INV_CUNADO",
            "nombre": "Roberto Funes",
            "tipo": "individual",
            "jurisdiccion_id": "J01",
            "estado_kyc": "verified",
            "nivel_riesgo": "low",
            "fecha_registro": "2022-06-15",
        },
    ]

    d["cargos_politicos"] = list(d["cargos_politicos"])
    d["cargos_politicos"] += [
        {
            "id": "CASO_B_CARGO_01",
            "titulo": "Senador de la República",
            "pais": "País Centroamérica X",
            "fecha_inicio": "2020-01-15",
            "fecha_fin": None,
            "tipo": "legislativo",
        },
    ]

    d["servicios"] = list(d["servicios"])
    d["servicios"] += [
        {
            "id": "SVC21",
            "nombre": "RusCoin Exchange",
            "tipo": "exchange_sin_kyc",
            "tiene_kyc": False,
            "esta_bloqueado": True,
        },
        {"id": "SVC22", "nombre": "TornadoCash Clone", "tipo": "mixer", "tiene_kyc": False, "esta_bloqueado": True},
    ]

    d["wallets"] = list(d.get("wallets") or [])
    d["wallets"] += [
        {
            "id": "CASO_A_WAL_00",
            "direccion": "0xaaccbb0000000000000000000000000000000a00",
            "red": "Ethereum",
            "fecha_creacion": "2022-01-01",
            "estado": "flagged",
        },
        {
            "id": "CASO_A_WAL_INT_01",
            "direccion": "0xaacc110000000000000000000000000000000001",
            "red": "Ethereum",
            "fecha_creacion": "2022-03-10",
            "estado": "flagged",
        },
        {
            "id": "CASO_A_WAL_INT_02",
            "direccion": "0xaacc110000000000000000000000000000000002",
            "red": "Ethereum",
            "fecha_creacion": "2022-03-10",
            "estado": "flagged",
        },
        {
            "id": "CASO_A_WAL_INT_03",
            "direccion": "0xaacc110000000000000000000000000000000003",
            "red": "Ethereum",
            "fecha_creacion": "2022-03-10",
            "estado": "flagged",
        },
        {
            "id": "CASO_A_WAL_INT_04",
            "direccion": "0xaacc110000000000000000000000000000000004",
            "red": "Ethereum",
            "fecha_creacion": "2022-03-10",
            "estado": "flagged",
        },
        {
            "id": "CASO_A_WAL_INT_05",
            "direccion": "0xaacc110000000000000000000000000000000005",
            "red": "Ethereum",
            "fecha_creacion": "2022-03-10",
            "estado": "flagged",
        },
        {
            "id": "CASO_A_WAL_LIMPIA",
            "direccion": "0x1a00cc000000000000000000000000000000cc01",
            "red": "Ethereum",
            "fecha_creacion": "2022-04-01",
            "estado": "active",
        },
        {
            "id": "CASO_B_WAL_ROBERTO",
            "direccion": "0xbb000000000000000000000000000000b0b00001",
            "red": "Polygon",
            "fecha_creacion": "2022-06-15",
            "estado": "active",
        },
        {
            "id": "CASO_B_WAL_FONDO",
            "direccion": "0xbb000000000000000000000000000000f0nd0001",
            "red": "Polygon",
            "fecha_creacion": "2022-09-01",
            "estado": "active",
        },
        {
            "id": "CASO_B_WAL_MENDOZAFAM",
            "direccion": "0xbb000000000000000000000000000000d00d0001",
            "red": "Polygon",
            "fecha_creacion": "2022-07-01",
            "estado": "active",
        },
    ]

    d["transacciones"] = list(d.get("transacciones") or [])
    d["transacciones"] += [
        {"id": "TR201", "monto": 1500000.00, "moneda": "USDT", "fecha": "2022-04-05", "estado": "completed", "tipo": "transfer"},
        {"id": "TR202", "monto": 1500000.00, "moneda": "USDT", "fecha": "2022-04-05", "estado": "completed", "tipo": "transfer"},
        {"id": "TR203", "monto": 1500000.00, "moneda": "USDT", "fecha": "2022-04-06", "estado": "completed", "tipo": "transfer"},
        {"id": "TR204", "monto": 1500000.00, "moneda": "USDT", "fecha": "2022-04-06", "estado": "completed", "tipo": "transfer"},
        {"id": "TR205", "monto": 1500000.00, "moneda": "USDT", "fecha": "2022-04-07", "estado": "completed", "tipo": "transfer"},
        {"id": "TR206", "monto": 1450000.00, "moneda": "USDT", "fecha": "2022-04-15", "estado": "completed", "tipo": "transfer"},
        {"id": "TR207", "monto": 1450000.00, "moneda": "USDT", "fecha": "2022-04-15", "estado": "completed", "tipo": "transfer"},
        {"id": "TR208", "monto": 1450000.00, "moneda": "USDT", "fecha": "2022-04-16", "estado": "completed", "tipo": "transfer"},
        {"id": "TR209", "monto": 1450000.00, "moneda": "USDT", "fecha": "2022-04-16", "estado": "completed", "tipo": "transfer"},
        {"id": "TR210", "monto": 1450000.00, "moneda": "USDT", "fecha": "2022-04-17", "estado": "completed", "tipo": "transfer"},
        {"id": "TR211", "monto": 250000.00, "moneda": "USDC", "fecha": "2022-10-01", "estado": "completed", "tipo": "transfer"},
        {"id": "TR212", "monto": 750000.00, "moneda": "USDT", "fecha": "2022-10-15", "estado": "completed", "tipo": "transfer"},
    ]

    rels = d["relaciones"]
    for key in rels:
        if isinstance(rels[key], list):
            rels[key] = list(rels[key])

    rels["aparece_en"] += [
        {
            "inversor_id": "CASO_A_INV_00",
            "lista_id": "LS01",
            "fecha_inclusion": "2022-03-15",
            "motivo": "Oligarca ruso - violaciones sanciones EEUU 2022",
        }
    ]
    rels["entidad_aparece_en"] += [
        {
            "entidad_id": "CASO_A_ENT_01",
            "lista_id": "LS01",
            "fecha_inclusion": "2022-03-15",
            "motivo": "Holding de Vladislav Morozov - sanciones EEUU 2022",
        },
    ]

    rels["controla"] += [
        {
            "inversor_id": "CASO_A_INV_00",
            "entidad_id": "CASO_A_ENT_01",
            "porcentaje_control": 100.0,
            "desde_fecha": "2018-06-15",
        },
        {
            "inversor_id": "CASO_A_INV_FACHADA",
            "entidad_id": "CASO_A_ENT_05",
            "porcentaje_control": 100.0,
            "desde_fecha": "2021-11-30",
        },
        {
            "inversor_id": "CASO_B_INV_ESPOSA",
            "entidad_id": "CASO_B_ENT_01",
            "porcentaje_control": 100.0,
            "desde_fecha": "2019-07-01",
        },
    ]

    rels["es_subsidiaria_de"] += [
        {"entidad_hija_id": "CASO_A_ENT_02", "entidad_padre_id": "CASO_A_ENT_01", "porcentaje_participacion": 75.0},
        {"entidad_hija_id": "CASO_A_ENT_03", "entidad_padre_id": "CASO_A_ENT_02", "porcentaje_participacion": 40.0},
        {"entidad_hija_id": "CASO_A_ENT_04", "entidad_padre_id": "CASO_A_ENT_03", "porcentaje_participacion": 60.0},
        {"entidad_hija_id": "CASO_A_ENT_05", "entidad_padre_id": "CASO_A_ENT_04", "porcentaje_participacion": 100.0},
        {"entidad_hija_id": "CASO_B_ENT_02", "entidad_padre_id": "CASO_B_ENT_01", "porcentaje_participacion": 80.0},
        {"entidad_hija_id": "CASO_B_ENT_03", "entidad_padre_id": "CASO_B_ENT_02", "porcentaje_participacion": 60.0},
    ]

    rels["es_beneficiario_de"] += [
        {"inversor_id": "CASO_B_INV_CUNADO", "entidad_id": "CASO_B_ENT_03", "porcentaje_beneficio": 20.0}
    ]

    rels["posee_wallet"] += [
        {"inversor_id": "CASO_A_INV_00", "wallet_id": "CASO_A_WAL_00", "verificada": False},
        {"inversor_id": "CASO_A_INV_FACHADA", "wallet_id": "CASO_A_WAL_LIMPIA", "verificada": True},
        {"inversor_id": "CASO_B_INV_CUNADO", "wallet_id": "CASO_B_WAL_ROBERTO", "verificada": True},
    ]

    rels["wallet_de_entidad"] += [
        {"entidad_id": "CASO_B_ENT_03", "wallet_id": "CASO_B_WAL_FONDO", "verificada": True},
        {"entidad_id": "CASO_B_ENT_01", "wallet_id": "CASO_B_WAL_MENDOZAFAM", "verificada": False},
    ]

    rels["realizo_transaccion"] += [
        {"wallet_id": "CASO_A_WAL_00", "transaccion_id": "TR201"},
        {"wallet_id": "CASO_A_WAL_00", "transaccion_id": "TR202"},
        {"wallet_id": "CASO_A_WAL_00", "transaccion_id": "TR203"},
        {"wallet_id": "CASO_A_WAL_00", "transaccion_id": "TR204"},
        {"wallet_id": "CASO_A_WAL_00", "transaccion_id": "TR205"},
        {"wallet_id": "CASO_A_WAL_INT_01", "transaccion_id": "TR206"},
        {"wallet_id": "CASO_A_WAL_INT_02", "transaccion_id": "TR207"},
        {"wallet_id": "CASO_A_WAL_INT_03", "transaccion_id": "TR208"},
        {"wallet_id": "CASO_A_WAL_INT_04", "transaccion_id": "TR209"},
        {"wallet_id": "CASO_A_WAL_INT_05", "transaccion_id": "TR210"},
        {"wallet_id": "CASO_B_WAL_ROBERTO", "transaccion_id": "TR211"},
        {"wallet_id": "CASO_B_WAL_MENDOZAFAM", "transaccion_id": "TR212"},
    ]

    rels["recibio_fondos_de"] += [
        {"transaccion_id": "TR201", "wallet_id": "CASO_A_WAL_INT_01"},
        {"transaccion_id": "TR202", "wallet_id": "CASO_A_WAL_INT_02"},
        {"transaccion_id": "TR203", "wallet_id": "CASO_A_WAL_INT_03"},
        {"transaccion_id": "TR204", "wallet_id": "CASO_A_WAL_INT_04"},
        {"transaccion_id": "TR205", "wallet_id": "CASO_A_WAL_INT_05"},
        {"transaccion_id": "TR206", "wallet_id": "CASO_A_WAL_LIMPIA"},
        {"transaccion_id": "TR207", "wallet_id": "CASO_A_WAL_LIMPIA"},
        {"transaccion_id": "TR208", "wallet_id": "CASO_A_WAL_LIMPIA"},
        {"transaccion_id": "TR209", "wallet_id": "CASO_A_WAL_LIMPIA"},
        {"transaccion_id": "TR210", "wallet_id": "CASO_A_WAL_LIMPIA"},
        {"transaccion_id": "TR211", "wallet_id": "CASO_B_WAL_FONDO"},
        {"transaccion_id": "TR212", "wallet_id": "CASO_B_WAL_FONDO"},
    ]

    rels["wallet_servicio"] += [
        {
            "wallet_id": "CASO_A_WAL_00",
            "servicio_id": "SVC21",
            "fecha": "2022-03-20",
            "monto": 8000000.00,
            "tipo_operacion": "withdrawal",
        },
        {
            "wallet_id": "CASO_A_WAL_INT_01",
            "servicio_id": "SVC22",
            "fecha": "2022-04-10",
            "monto": 1500000.00,
            "tipo_operacion": "deposit",
        },
        {
            "wallet_id": "CASO_A_WAL_INT_02",
            "servicio_id": "SVC22",
            "fecha": "2022-04-10",
            "monto": 1500000.00,
            "tipo_operacion": "deposit",
        },
        {
            "wallet_id": "CASO_A_WAL_INT_03",
            "servicio_id": "SVC22",
            "fecha": "2022-04-11",
            "monto": 1500000.00,
            "tipo_operacion": "deposit",
        },
        {
            "wallet_id": "CASO_A_WAL_INT_04",
            "servicio_id": "SVC22",
            "fecha": "2022-04-11",
            "monto": 1500000.00,
            "tipo_operacion": "deposit",
        },
        {
            "wallet_id": "CASO_A_WAL_INT_05",
            "servicio_id": "SVC22",
            "fecha": "2022-04-12",
            "monto": 1500000.00,
            "tipo_operacion": "deposit",
        },
    ]

    rels["opera_en"] += [
        {"inversor_id": "CASO_A_INV_00", "jurisdiccion_id": J_RU},
        {"inversor_id": "CASO_A_INV_FACHADA", "jurisdiccion_id": "J03"},
        {"inversor_id": "CASO_B_INV_PEP", "jurisdiccion_id": J_PA},
        {"inversor_id": "CASO_B_INV_ESPOSA", "jurisdiccion_id": J_PA},
        {"inversor_id": "CASO_B_INV_CUNADO", "jurisdiccion_id": "J01"},
    ]

    rels["registrada_en"] += [
        {"entidad_id": "CASO_A_ENT_01", "jurisdiccion_id": J_BVI},
        {"entidad_id": "CASO_A_ENT_02", "jurisdiccion_id": J_CY},
        {"entidad_id": "CASO_A_ENT_03", "jurisdiccion_id": J_LU},
        {"entidad_id": "CASO_A_ENT_04", "jurisdiccion_id": J_ES},
        {"entidad_id": "CASO_A_ENT_05", "jurisdiccion_id": "J03"},
        {"entidad_id": "CASO_B_ENT_01", "jurisdiccion_id": J_US},
        {"entidad_id": "CASO_B_ENT_02", "jurisdiccion_id": "J03"},
        {"entidad_id": "CASO_B_ENT_03", "jurisdiccion_id": "J01"},
    ]

    rels["tiene_cargo"] += [
        {"inversor_id": "CASO_B_INV_PEP", "cargo_id": "CASO_B_CARGO_01"},
    ]

    rels["es_familiar_de"] += [
        {"inversor_id": "CASO_B_INV_ESPOSA", "familiar_id": "CASO_B_INV_PEP", "parentesco": "conyuge"},
        {"inversor_id": "CASO_B_INV_CUNADO", "familiar_id": "CASO_B_INV_ESPOSA", "parentesco": "hermano"},
    ]

    d["meta"] = d.get("meta") or {}
    d["meta"]["caso_a"] = {
        "descripcion": "Pirámide de Vladislav - oligarca ruso con 5 niveles corporativos",
        "inversor_registro": "CASO_A_INV_FACHADA (Punta Capital S.A.)",
        "wallet_limpia": "CASO_A_WAL_LIMPIA",
        "detectado_por": [
            "Q3 (4 saltos ES_SUBSIDIARIA_DE)",
            "BVI = J240 en catálogo",
            "Q8 (TornadoCash Clone en wallets intermediarias)",
        ],
    }
    d["meta"]["caso_b"] = {
        "descripcion": "Red del Senador - PEP a 2 saltos familiares",
        "inversor_registro": "CASO_B_INV_CUNADO (Roberto Funes)",
        "cadena_familiar": "Roberto → Carmen (hermano) → Aurelio PEP (conyuge)",
        "detectado_por": ["Q7 (2 hops ES_FAMILIAR_DE)"],
    }

    d["relaciones"] = rels


def main():
    with open(DATA_PATH, encoding="utf-8") as f:
        d = json.load(f)
    apply_extend_casos(d)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    r = d["relaciones"]
    print("Done.")
    print(f'  entidades_legales: {len(d["entidades_legales"])}')
    print(f'  inversores:        {len(d["inversores"])}')
    print(f'  tiene_cargo:       {len(r["tiene_cargo"])}')
    print(f'  es_subsidiaria_de: {len(r["es_subsidiaria_de"])}')


if __name__ == "__main__":
    main()
