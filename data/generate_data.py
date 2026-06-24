"""
Generates synthetic_data.json used to seed both Neo4j and MySQL with identical data.
Run: python generate_data.py
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

BASE_DATE = datetime(2020, 1, 1)


def rand_date(start_year=2018, end_year=2024):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    return (start + timedelta(days=random.randint(0, (end - start).days))).strftime("%Y-%m-%d")


JURISDICCIONES = [
    {"id": "J01", "pais": "Argentina",       "codigo_iso": "AR", "nivel_riesgo": "medium"},
    {"id": "J02", "pais": "Brasil",           "codigo_iso": "BR", "nivel_riesgo": "low"},
    {"id": "J03", "pais": "Uruguay",          "codigo_iso": "UY", "nivel_riesgo": "low"},
    {"id": "J04", "pais": "Panama",           "codigo_iso": "PA", "nivel_riesgo": "high"},
    {"id": "J05", "pais": "Islas Cayman",     "codigo_iso": "KY", "nivel_riesgo": "high"},
    {"id": "J06", "pais": "Estados Unidos",   "codigo_iso": "US", "nivel_riesgo": "low"},
    {"id": "J07", "pais": "Suiza",            "codigo_iso": "CH", "nivel_riesgo": "low"},
    {"id": "J08", "pais": "Iran",             "codigo_iso": "IR", "nivel_riesgo": "blacklist"},
    {"id": "J09", "pais": "Corea del Norte",  "codigo_iso": "KP", "nivel_riesgo": "blacklist"},
    {"id": "J10", "pais": "Venezuela",        "codigo_iso": "VE", "nivel_riesgo": "high"},
]

LISTAS_SANCIONES = [
    {"id": "LS01", "nombre": "OFAC_SDN",  "fecha_actualizacion": "2024-03-15"},
    {"id": "LS02", "nombre": "ONU",       "fecha_actualizacion": "2024-02-28"},
    {"id": "LS03", "nombre": "UE",        "fecha_actualizacion": "2024-04-01"},
    {"id": "LS04", "nombre": "GAFI",      "fecha_actualizacion": "2024-01-10"},
    {"id": "LS05", "nombre": "INTERPOL",  "fecha_actualizacion": "2024-03-22"},
]

TOKENS = [
    {"id": "TK01", "simbolo": "REAT",  "nombre": "Real Estate Token AR",   "emisor": "INV001", "tipo": "security",  "red": "Ethereum",  "jurisdiccion_id": "J01"},
    {"id": "TK02", "simbolo": "AGROT", "nombre": "Agro Token Brasil",       "emisor": "INV005", "tipo": "security",  "red": "Avalanche", "jurisdiccion_id": "J02"},
    {"id": "TK03", "simbolo": "INFT",  "nombre": "Infrastructure Fund",     "emisor": "INV010", "tipo": "security",  "red": "Polygon",   "jurisdiccion_id": "J06"},
    {"id": "TK04", "simbolo": "CAYT",  "nombre": "Cayman Hedge Token",      "emisor": "INV015", "tipo": "utility",   "red": "Ethereum",  "jurisdiccion_id": "J05"},
    {"id": "TK05", "simbolo": "URUST", "nombre": "Uruguay Real Estate",     "emisor": "INV020", "tipo": "security",  "red": "Avalanche", "jurisdiccion_id": "J03"},
]

NOMBRES = [
    "Carlos Mendez", "Maria Rodriguez", "Juan Perez", "Ana Garcia", "Luis Torres",
    "Sofia Alvarez", "Diego Martinez", "Laura Gomez", "Pablo Sanchez", "Valentina Lopez",
    "Roberto Fernandez", "Camila Ruiz", "Fernando Morales", "Isabella Diaz", "Andres Herrera",
    "Daniela Castro", "Marcos Jimenez", "Natalia Reyes", "Alejandro Vargas", "Patricia Flores",
    "Ricardo Mendoza", "Gabriela Romero", "Eduardo Soto", "Monica Guerrero", "Sebastian Medina",
    "Claudia Rojas", "Javier Ortiz", "Valeria Silva", "Nicolas Cardenas", "Elena Ramos",
    "Miguel Estrada", "Lucia Vasquez", "Oscar Delgado", "Rosa Paredes", "Alberto Fuentes",
    "Carmen Ibarra", "Ernesto Pena", "Adriana Suarez", "Hector Gutierrez", "Teresa Aguilar",
    "Felipe Rios", "Sandra Castillo", "Raul Cervantes", "Alicia Navarro", "Jorge Pacheco",
    "Silvia Vega", "Manuel Campos", "Pilar Maldonado", "Ignacio Serrano", "Beatriz Espinoza",
]

EMPRESAS = [
    "Meridian Holdings SA", "Apex Capital Group", "Sunrise Ventures LLC", "Delta Finance Corp",
    "Pacific Trust Funds", "Andean Investment SA", "Caribbean Assets Ltd", "Euro Wealth Group",
    "Quantum Capital SRL", "Nexus Trading Co", "Atlas Holding Group", "Summit Real Estate",
    "Oceanic Investments", "Sterling Finance SA", "Pinnacle Capital", "Vortex Fund Ltd",
    "Horizon Ventures", "Nexus Capital SRL", "Titan Holdings", "Meridian Trust",
    "Pacific Growth Fund", "Andean Capital SA", "Sunrise Realty", "Delta Holdings",
    "Apex Ventures Ltd", "Caribbean Capital", "Euro Assets Group", "Quantum Trust SRL",
    "Atlas Finance Co", "Summit Capital Ltd",
]

TIPOS_EMPRESA = ["empresa", "fondo", "trust", "holding"]
REDES = ["Ethereum", "Avalanche", "Polygon", "Binance Smart Chain"]


def gen_address(red):
    prefix = "0x" if red in ["Ethereum", "Polygon", "Binance Smart Chain"] else "0x"
    return prefix + "".join(random.choices("0123456789abcdef", k=40))


def build_data():
    """Build the base graph dict (jurisdicciones J01–J10, sin datos masivos de catálogos)."""
    # ── Inversores ──────────────────────────────────────────────────────────────
    inversores = []
    for i, nombre in enumerate(NOMBRES, start=1):
        inv_id = f"INV{i:03d}"
        jur = random.choice(JURISDICCIONES)
        inversores.append({
            "id": inv_id,
            "nombre": nombre,
            "tipo": random.choice(["individual", "institucional"]),
            "jurisdiccion_id": jur["id"],
            "estado_kyc": random.choices(["verified", "pending", "rejected"], weights=[70, 20, 10])[0],
            "nivel_riesgo": random.choices(["low", "medium", "high"], weights=[50, 35, 15])[0],
            "fecha_registro": rand_date(2018, 2023),
        })

    # ── Entidades legales ────────────────────────────────────────────────────────
    entidades = []
    for i, nombre in enumerate(EMPRESAS, start=1):
        ent_id = f"ENT{i:03d}"
        jur = random.choice(JURISDICCIONES)
        entidades.append({
            "id": ent_id,
            "nombre": nombre,
            "tipo": random.choice(TIPOS_EMPRESA),
            "jurisdiccion_id": jur["id"],
            "fecha_constitucion": rand_date(2000, 2020),
        })

    # ── Wallets ──────────────────────────────────────────────────────────────────
    wallets = []
    for i in range(1, 81):
        red = random.choice(REDES)
        wallets.append({
            "id": f"W{i:03d}",
            "direccion": gen_address(red),
            "red": red,
            "fecha_creacion": rand_date(2019, 2024),
            "estado": random.choices(["active", "inactive", "flagged"], weights=[75, 15, 10])[0],
        })

    # ── Transacciones ────────────────────────────────────────────────────────────
    transacciones = []
    for i in range(1, 101):
        transacciones.append({
            "id": f"TR{i:03d}",
            "monto": round(random.uniform(1000, 5_000_000), 2),
            "moneda": random.choice(["USD", "USDC", "USDT", "ETH"]),
            "fecha": rand_date(2022, 2024),
            "estado": random.choices(["completed", "pending", "failed"], weights=[80, 15, 5])[0],
            "tipo": random.choices(["transfer", "mint", "burn"], weights=[70, 20, 10])[0],
        })

    # ────────────────────────────────────────────────────────────────────────────
    # Relaciones
    # ────────────────────────────────────────────────────────────────────────────

    # CONTROLA: inversor → entidad
    controla = []
    used_ent = set()
    for i in range(1, 21):
        inv_id = f"INV{i:03d}"
        ent_id = f"ENT{i:03d}"
        used_ent.add(ent_id)
        controla.append({
            "inversor_id": inv_id,
            "entidad_id": ent_id,
            "porcentaje_control": round(random.uniform(51, 100), 2),
            "desde_fecha": rand_date(2015, 2020),
        })
    # extra controlling relationships
    for i in range(21, 31):
        inv_id = f"INV{random.randint(1,50):03d}"
        ent_id = f"ENT{i:03d}"
        controla.append({
            "inversor_id": inv_id,
            "entidad_id": ent_id,
            "porcentaje_control": round(random.uniform(51, 100), 2),
            "desde_fecha": rand_date(2015, 2020),
        })

    # ES_SUBSIDIARIA_DE: entidad_hija → entidad_padre
    # Carefully crafted chains for Query 3:
    #   Chain A (2 levels):  ENT021 -> ENT001
    #   Chain B (3 levels):  ENT022 -> ENT011 -> ENT002
    #   Chain C (4 levels):  ENT023 -> ENT013 -> ENT003  ← ENT023 will be sanctioned
    #                        ENT013 → ENT003
    #   Chain D (4 levels):  ENT024 -> ENT014 -> ENT004
    #                        actually let's do:
    #                        ENT025 -> ENT015 -> ENT005 -> ENT001  (so ENT001 is 3 hops from INV001)
    # Let's be more explicit:
    # INV001 controls ENT001
    # ENT011 is subsidiary of ENT001 (1 hop)
    # ENT021 is subsidiary of ENT011 (2 hops from ENT001)
    # ENT026 is subsidiary of ENT021 (3 hops from ENT001) ← sanctioned

    subsidiarias = [
        # Chain A: 2 levels  (INV001->ENT001->ENT011->ENT021)
        {"entidad_hija_id": "ENT011", "entidad_padre_id": "ENT001", "porcentaje_participacion": 100.0},
        {"entidad_hija_id": "ENT021", "entidad_padre_id": "ENT011", "porcentaje_participacion": 80.0},
        # Chain B: 3 levels  (INV002->ENT002->ENT012->ENT022->ENT027)
        {"entidad_hija_id": "ENT012", "entidad_padre_id": "ENT002", "porcentaje_participacion": 75.0},
        {"entidad_hija_id": "ENT022", "entidad_padre_id": "ENT012", "porcentaje_participacion": 60.0},
        {"entidad_hija_id": "ENT027", "entidad_padre_id": "ENT022", "porcentaje_participacion": 55.0},
        # Chain C: 4 levels (INV003->ENT003->ENT013->ENT023->ENT028->ENT030) ← ENT030 sanctioned
        {"entidad_hija_id": "ENT013", "entidad_padre_id": "ENT003", "porcentaje_participacion": 90.0},
        {"entidad_hija_id": "ENT023", "entidad_padre_id": "ENT013", "porcentaje_participacion": 70.0},
        {"entidad_hija_id": "ENT028", "entidad_padre_id": "ENT023", "porcentaje_participacion": 65.0},
        {"entidad_hija_id": "ENT030", "entidad_padre_id": "ENT028", "porcentaje_participacion": 51.0},
        # Chain D: independent chain
        {"entidad_hija_id": "ENT014", "entidad_padre_id": "ENT004", "porcentaje_participacion": 100.0},
        {"entidad_hija_id": "ENT024", "entidad_padre_id": "ENT014", "porcentaje_participacion": 80.0},
        # Some extra subsidiaries
        {"entidad_hija_id": "ENT015", "entidad_padre_id": "ENT005", "porcentaje_participacion": 60.0},
        {"entidad_hija_id": "ENT025", "entidad_padre_id": "ENT015", "porcentaje_participacion": 55.0},
        {"entidad_hija_id": "ENT029", "entidad_padre_id": "ENT025", "porcentaje_participacion": 51.0},
    ]

    # ES_BENEFICIARIO_DE: inversor → entidad
    beneficiario_de = []
    for i in range(21, 31):
        inv_id = f"INV{i:03d}"
        ent_id = f"ENT{random.randint(1,30):03d}"
        beneficiario_de.append({
            "inversor_id": inv_id,
            "entidad_id": ent_id,
            "porcentaje_beneficio": round(random.uniform(5, 49), 2),
        })

    # POSEE_WALLET: inversor → wallet (wallets 1-60 belong to investors)
    posee_wallet = []
    wallet_idx = 1
    for i in range(1, 51):
        inv_id = f"INV{i:03d}"
        num_wallets = random.randint(1, 2)
        for _ in range(num_wallets):
            if wallet_idx <= 60:
                posee_wallet.append({
                    "inversor_id": inv_id,
                    "wallet_id": f"W{wallet_idx:03d}",
                    "verificada": random.choice([True, False]),
                })
                wallet_idx += 1

    # WALLET_DE_ENTIDAD: entidad → wallet (wallets 61-80)
    wallet_de_entidad = []
    for i in range(1, 21):
        ent_id = f"ENT{i:03d}"
        w_idx = 60 + i
        wallet_de_entidad.append({
            "entidad_id": ent_id,
            "wallet_id": f"W{w_idx:03d}",
            "verificada": random.choice([True, False]),
        })

    # Build wallet→owner lookup for transactions
    wallet_owner = {}
    for r in posee_wallet:
        wallet_owner[r["wallet_id"]] = ("inversor", r["inversor_id"])
    for r in wallet_de_entidad:
        wallet_owner[r["wallet_id"]] = ("entidad", r["entidad_id"])

    # REALIZÓ_TRANSACCION + RECIBIÓ_FONDOS_DE: wallet_origen → tx → wallet_destino
    realizo_transaccion = []
    recibio_fondos_de = []
    involucra_token = []

    all_wallet_ids = [f"W{i:03d}" for i in range(1, 81)]

    for i in range(1, 101):
        tr_id = f"TR{i:03d}"
        origen = random.choice(all_wallet_ids)
        destino = random.choice([w for w in all_wallet_ids if w != origen])
        realizo_transaccion.append({"wallet_id": origen, "transaccion_id": tr_id})
        recibio_fondos_de.append({"transaccion_id": tr_id, "wallet_id": destino})
        involucra_token.append({
            "transaccion_id": tr_id,
            "token_id": random.choice([t["id"] for t in TOKENS]),
            "cantidad": round(random.uniform(0.1, 10000), 4),
        })

    # APARECE_EN: inversor → lista_sanciones
    # Sanctioned investors: INV005, INV012, INV025, INV038, INV047
    SANCTIONED_INVERSORES = ["INV005", "INV012", "INV025", "INV038", "INV047"]
    aparece_en = []
    for inv_id in SANCTIONED_INVERSORES:
        lista = random.choice(LISTAS_SANCIONES)
        aparece_en.append({
            "inversor_id": inv_id,
            "lista_id": lista["id"],
            "fecha_inclusion": rand_date(2019, 2023),
            "motivo": random.choice(["Financiamiento terrorismo", "Lavado de activos", "Evasion fiscal", "Fraude financiero"]),
        })

    # ENTIDAD_APARECE_EN: entidad → lista_sanciones
    # Sanctioned entities: ENT026 (chain A end), ENT027 (chain B end), ENT030 (chain C end - 4 hops)
    # Also ENT008 directly
    SANCTIONED_ENTIDADES = ["ENT026", "ENT027", "ENT030", "ENT008"]
    entidad_aparece_en = []
    for ent_id in SANCTIONED_ENTIDADES:
        lista = random.choice(LISTAS_SANCIONES)
        entidad_aparece_en.append({
            "entidad_id": ent_id,
            "lista_id": lista["id"],
            "fecha_inclusion": rand_date(2019, 2023),
            "motivo": random.choice(["Financiamiento terrorismo", "Lavado de activos", "Evasion fiscal"]),
        })

    # OPERA_EN: inversor → jurisdiccion
    opera_en = [{"inversor_id": inv["id"], "jurisdiccion_id": inv["jurisdiccion_id"]} for inv in inversores]

    # REGISTRADA_EN: entidad → jurisdiccion
    registrada_en = [{"entidad_id": ent["id"], "jurisdiccion_id": ent["jurisdiccion_id"]} for ent in entidades]

    # EMITIDO_EN: token → jurisdiccion
    emitido_en = [{"token_id": t["id"], "jurisdiccion_id": t["jurisdiccion_id"]} for t in TOKENS]

    return {
        "jurisdicciones": JURISDICCIONES,
        "listas_sanciones": LISTAS_SANCIONES,
        "tokens": TOKENS,
        "inversores": inversores,
        "entidades_legales": entidades,
        "wallets": wallets,
        "transacciones": transacciones,
        "relaciones": {
            "controla": controla,
            "es_subsidiaria_de": subsidiarias,
            "es_beneficiario_de": beneficiario_de,
            "posee_wallet": posee_wallet,
            "wallet_de_entidad": wallet_de_entidad,
            "realizo_transaccion": realizo_transaccion,
            "recibio_fondos_de": recibio_fondos_de,
            "involucra_token": involucra_token,
            "aparece_en": aparece_en,
            "entidad_aparece_en": entidad_aparece_en,
            "opera_en": opera_en,
            "registrada_en": registrada_en,
            "emitido_en": emitido_en,
        },
        "meta": {
            "sanctioned_inversores": SANCTIONED_INVERSORES,
            "sanctioned_entidades": SANCTIONED_ENTIDADES,
            "subsidiary_chains": {
                "chain_A_2_levels": "INV001 -> ENT001 -> ENT011 -> ENT021",
                "chain_B_3_levels": "INV002 -> ENT002 -> ENT012 -> ENT022 -> ENT027 (sanctioned)",
                "chain_C_4_levels": "INV003 -> ENT003 -> ENT013 -> ENT023 -> ENT028 -> ENT030 (sanctioned)",
            },
        },
    }
if __name__ == "__main__":
    data = build_data()
    output_path = Path(__file__).resolve().parent / "synthetic_data.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Data generated: {output_path!s}")
    print(f"  Inversores:      {len(data['inversores'])}")
    print(f"  Entidades:       {len(data['entidades_legales'])}")
    print(f"  Wallets:         {len(data['wallets'])}")
    print(f"  Transacciones:   {len(data['transacciones'])}")
    print(f"  Tokens:          {len(data['tokens'])}")
    print(f"  Jurisdicciones:  {len(data['jurisdicciones'])}")
    print(f"  ListaSanciones:  {len(data['listas_sanciones'])}")
    print(f"\nSanctioned investors: {data['meta']['sanctioned_inversores']}")
    print(f"Sanctioned entities:  {data['meta']['sanctioned_entidades']}")
