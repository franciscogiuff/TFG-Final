"""
Large-scale data generator for performance benchmarking.

Genera dos tipos de cadenas + wallets/transacciones para cada inversor:

1. Cadenas de VOLUMEN (patrón DOWN):
   Árbol de subsidiarias profundo. El inversor controla la raíz,
   que tiene `branching_factor` hijos por nivel hasta `depth` niveles.
   Propósito: llenar las tablas entidades_legales y subsidiarias para
   que los JOINs de MySQL trabajen más duro.

2. Cadenas de FACHADA (patrón UP — benchmark Q3 y Q4):
   Inversor sancionado controla la raíz. Fachada limpia controla la hoja.
   La hoja está conectada a la raíz por `depth` niveles lineales.
   Cuando Q3 se corre para el inversor fachada, sube por la cadena
   y encuentra al UBO sancionado.
   Cuando Q4 se corre para la wallet de la fachada, detecta que recibió
   fondos de la wallet del UBO sancionado.

   LS{c} (sancionado) → CONTROLA → ROOT
                                       ↑ ES_SUBSIDIARIA_DE
                                      L1 ...
                                    LEAF ← CONTROLA ← LF{c} (fachada)

   LW_S{c} (flagged) ──REALIZO_TRANSACCION──► LT_{c} ──RECIBIO_FONDOS_DE──► LW_F{c}
"""
import os
import random


def generate_large_chains(
    num_chains: int = 100,
    branching_factor: int = 4,
    depth: int = 4,
    sanction_rate: float = 0.15,
    seed: int = 42,
) -> dict:
    rng = random.Random(seed)

    jurisdicciones = [f"J{i:02d}" for i in range(1, 20)]
    redes = ["Ethereum", "Polygon", "Avalanche", "BSC"]
    monedas = ["USDT", "USDC", "ETH"]
    tipos = ["holding", "empresa", "fondo", "trust"]

    inversores = []
    entidades = []
    wallets = []
    transacciones = []
    controla = []
    es_subsidiaria_de = []
    entidad_aparece_en = []
    aparece_en = []
    opera_en = []
    registrada_en = []
    posee_wallet = []
    realizo_transaccion = []
    recibio_fondos_de = []

    node_seq = 0

    # ── PARTE 1: Cadenas de volumen (patrón DOWN) ─────────────────────────
    for c in range(num_chains):
        inv_id = f"LI{c:04d}"
        jur = rng.choice(jurisdicciones)
        inversores.append({
            "id": inv_id,
            "nombre": f"Large Investor {c:04d}",
            "tipo": "institucional",
            "jurisdiccion_id": jur,
            "estado_kyc": "verified",
            "nivel_riesgo": rng.choice(["low", "medium", "high"]),
            "fecha_registro": "2020-01-01",
        })
        opera_en.append({"inversor_id": inv_id, "jurisdiccion_id": jur})

        root_id = f"LE{node_seq:06d}"
        node_seq += 1
        root_jur = rng.choice(jurisdicciones)
        entidades.append({
            "id": root_id,
            "nombre": f"Root Corp {c:04d}",
            "tipo": rng.choice(tipos),
            "jurisdiccion_id": root_jur,
            "fecha_constitucion": "2018-01-01",
        })
        registrada_en.append({"entidad_id": root_id, "jurisdiccion_id": root_jur})
        controla.append({
            "inversor_id": inv_id,
            "entidad_id": root_id,
            "porcentaje_control": 100.0,
            "desde_fecha": "2018-01-01",
        })

        level_nodes = [root_id]
        for level in range(1, depth + 1):
            next_level = []
            for parent_id in level_nodes:
                for _ in range(branching_factor):
                    child_id = f"LE{node_seq:06d}"
                    node_seq += 1
                    child_jur = rng.choice(jurisdicciones)
                    entidades.append({
                        "id": child_id,
                        "nombre": f"Entity {node_seq:06d}",
                        "tipo": rng.choice(tipos),
                        "jurisdiccion_id": child_jur,
                        "fecha_constitucion": "2019-01-01",
                    })
                    registrada_en.append({"entidad_id": child_id, "jurisdiccion_id": child_jur})
                    es_subsidiaria_de.append({
                        "entidad_hija_id": child_id,
                        "entidad_padre_id": parent_id,
                        "porcentaje_participacion": round(rng.uniform(20.0, 100.0), 1),
                    })
                    next_level.append(child_id)
            level_nodes = next_level

        for ent_id in level_nodes:
            if rng.random() < sanction_rate:
                entidad_aparece_en.append({
                    "entidad_id": ent_id,
                    "lista_id": "LS01",
                    "fecha_inclusion": "2022-01-01",
                    "motivo": f"Sanción benchmark cadena {c:04d}",
                })

    # ── PARTE 2: Cadenas de fachada (patrón UP — benchmark Q3) ───────────
    # Cada cadena: LS{c} (sancionado) → ROOT → L1 → L2 → L3 → LEAF ← LF{c} (fachada)
    for c in range(num_chains):
        san_id = f"LS{c:04d}"
        fac_id = f"LF{c:04d}"

        jur_san = rng.choice(jurisdicciones[:5])  # jurisdicciones de mayor riesgo
        jur_fac = rng.choice(jurisdicciones)

        inversores.append({
            "id": san_id,
            "nombre": f"Sanctioned UBO {c:04d}",
            "tipo": "individual",
            "jurisdiccion_id": jur_san,
            "estado_kyc": "verified",
            "nivel_riesgo": "high",
            "fecha_registro": "2019-01-01",
        })
        opera_en.append({"inversor_id": san_id, "jurisdiccion_id": jur_san})
        aparece_en.append({
            "inversor_id": san_id,
            "lista_id": "LS01",
            "fecha_inclusion": "2022-01-01",
            "motivo": f"Benchmark UBO sancionado {c:04d}",
        })

        inversores.append({
            "id": fac_id,
            "nombre": f"Facade Investor {c:04d}",
            "tipo": "institucional",
            "jurisdiccion_id": jur_fac,
            "estado_kyc": "verified",
            "nivel_riesgo": "low",
            "fecha_registro": "2021-01-01",
        })
        opera_en.append({"inversor_id": fac_id, "jurisdiccion_id": jur_fac})

        # Cadena lineal de depth+1 nodos: índice 0 = ROOT (arriba), índice depth = LEAF (abajo)
        chain = []
        for level in range(depth + 1):
            ent_id = f"LE{node_seq:06d}"
            node_seq += 1
            ent_jur = rng.choice(jurisdicciones)
            entidades.append({
                "id": ent_id,
                "nombre": f"Q3Chain {c:04d} L{level}",
                "tipo": rng.choice(tipos),
                "jurisdiccion_id": ent_jur,
                "fecha_constitucion": "2019-01-01",
            })
            registrada_en.append({"entidad_id": ent_id, "jurisdiccion_id": ent_jur})
            chain.append(ent_id)

        # Relaciones ES_SUBSIDIARIA_DE: cada nodo apunta a su padre (el nivel superior)
        # chain[1] es hijo de chain[0], chain[2] es hijo de chain[1], etc.
        for i in range(1, len(chain)):
            es_subsidiaria_de.append({
                "entidad_hija_id": chain[i],
                "entidad_padre_id": chain[i - 1],
                "porcentaje_participacion": round(rng.uniform(40.0, 100.0), 1),
            })

        # LS{c} controla la raíz (chain[0]); LF{c} controla la hoja (chain[-1])
        controla.append({
            "inversor_id": san_id,
            "entidad_id": chain[0],
            "porcentaje_control": 60.0,
            "desde_fecha": "2019-01-01",
        })
        controla.append({
            "inversor_id": fac_id,
            "entidad_id": chain[-1],
            "porcentaje_control": 100.0,
            "desde_fecha": "2021-01-01",
        })

        # ── Co-inversores en nodos intermedios (árbol de personas) ──────────
        # Modela la realidad: cada entidad tiene varios socios/accionistas.
        # Para cada nodo intermedio (ni raíz ni hoja), se agregan 2 co-inversores:
        #   - Siempre uno "limpio" (LI) con participación minoritaria
        #   - 1 de cada 5 cadenas: un LS sancionado como socio minoritario
        #     → escenario de "riesgo oculto" que Q7 detecta pero Q3 no
        for level in range(1, len(chain)):          # nodos del medio + raíz para LF: chain[1..depth]
            ent_id = chain[level]
            # Socio limpio: LI distinto al principal, elegido de forma determinista
            clean_idx = (c * 7 + level * 13) % num_chains
            controla.append({
                "inversor_id": f"LI{clean_idx:04d}",
                "entidad_id": ent_id,
                "porcentaje_control": 25.0,
                "desde_fecha": "2020-06-01",
            })
            # Socio sancionado: 1 de cada 5 cadenas tiene un LS como accionista minoritario
            if c % 5 == 0 and c > 0:
                tainted_idx = (c // 5) % num_chains
                if f"LS{tainted_idx:04d}" != san_id:   # no duplicar al UBO principal
                    controla.append({
                        "inversor_id": f"LS{tainted_idx:04d}",
                        "entidad_id": ent_id,
                        "porcentaje_control": 15.0,
                        "desde_fecha": "2021-03-01",
                    })

    # ── PARTE 3: Wallets y transacciones ──────────────────────────────────
    # Wallet para cada inversor de volumen (LI)
    for c in range(num_chains):
        wid = f"LW_I{c:04d}"
        wallets.append({
            "id": wid,
            "direccion": f"0xaaaa{c:036x}",
            "red": rng.choice(redes),
            "fecha_creacion": "2020-06-01",
            "estado": "active",
        })
        posee_wallet.append({"inversor_id": f"LI{c:04d}", "wallet_id": wid, "verificada": True})

    # Wallets para cadenas de fachada: LS (flagged) y LF (activa)
    # Transaccion LW_S → LW_F para benchmark Q4
    for c in range(num_chains):
        ws_id = f"LW_S{c:04d}"
        wf_id = f"LW_F{c:04d}"
        tx_id = f"LT_{c:04d}"

        wallets.append({
            "id": ws_id,
            "direccion": f"0xbbbb{c:036x}",
            "red": "Ethereum",
            "fecha_creacion": "2020-01-01",
            "estado": "flagged",
        })
        posee_wallet.append({"inversor_id": f"LS{c:04d}", "wallet_id": ws_id, "verificada": False})

        wallets.append({
            "id": wf_id,
            "direccion": f"0xcccc{c:036x}",
            "red": rng.choice(redes),
            "fecha_creacion": "2021-01-01",
            "estado": "active",
        })
        posee_wallet.append({"inversor_id": f"LF{c:04d}", "wallet_id": wf_id, "verificada": True})

        transacciones.append({
            "id": tx_id,
            "monto": round(rng.uniform(10_000, 5_000_000), 2),
            "moneda": rng.choice(monedas),
            "fecha": "2022-06-01",
            "estado": "completed",
            "tipo": "transfer",
        })
        realizo_transaccion.append({"wallet_id": ws_id, "transaccion_id": tx_id})
        recibio_fondos_de.append({"transaccion_id": tx_id, "wallet_id": wf_id})

    return {
        "inversores": inversores,
        "entidades_legales": entidades,
        "wallets": wallets,
        "transacciones": transacciones,
        "relaciones": {
            "controla": controla,
            "es_subsidiaria_de": es_subsidiaria_de,
            "entidad_aparece_en": entidad_aparece_en,
            "aparece_en": aparece_en,
            "opera_en": opera_en,
            "registrada_en": registrada_en,
            "posee_wallet": posee_wallet,
            "realizo_transaccion": realizo_transaccion,
            "recibio_fondos_de": recibio_fondos_de,
        },
    }


def _generate_bulk_sanctions(entity_ids: list, target_records: int, seed: int = 99) -> list:
    """
    Generate bulk entidad_aparece_en records for benchmarking.

    Each selected entity is assigned to all 5 sanction lists.
    Target = n_entities × 5, so n_entities = target_records // 5.
    This models real-world sanctioned entities that appear on every major list
    (OFAC, ONU, UE, GAFI, INTERPOL simultaneously).
    """
    rng = random.Random(seed)
    listas = ["LS01", "LS02", "LS03", "LS04", "LS05"]
    n_entities = target_records // len(listas)
    selected = rng.sample(entity_ids, min(n_entities, len(entity_ids)))
    records = []
    for ent_id in selected:
        for lista_id in listas:
            records.append({
                "entidad_id": ent_id,
                "lista_id": lista_id,
                "fecha_inclusion": "2023-06-01",
                "motivo": "Benchmark bulk sanction — multi-list",
            })
    return records


def apply_large_data(d: dict) -> None:
    """Merge large-scale chains into an existing dataset dict in-place."""
    num_chains    = int(os.getenv("LARGE_NUM_CHAINS",     "100"))
    branching     = int(os.getenv("LARGE_BRANCHING",       "4"))
    depth         = int(os.getenv("LARGE_DEPTH",           "4"))
    sanction_rate = float(os.getenv("LARGE_SANCTION_RATE", "0.15"))
    bulk_sanctions = int(os.getenv("LARGE_BULK_SANCTIONS", "0"))

    large = generate_large_chains(num_chains, branching, depth, sanction_rate)

    d["inversores"]        = list(d.get("inversores")        or []) + large["inversores"]
    d["entidades_legales"] = list(d.get("entidades_legales") or []) + large["entidades_legales"]
    d["wallets"]           = list(d.get("wallets")           or []) + large["wallets"]
    d["transacciones"]     = list(d.get("transacciones")     or []) + large["transacciones"]

    rels = d["relaciones"]
    for key, val in large["relaciones"].items():
        rels[key] = list(rels.get(key) or []) + val

    if bulk_sanctions > 0:
        all_entity_ids = [e["id"] for e in d["entidades_legales"]]
        bulk = _generate_bulk_sanctions(all_entity_ids, bulk_sanctions)
        rels["entidad_aparece_en"] = list(rels.get("entidad_aparece_en") or []) + bulk

    total_ent = len(d["entidades_legales"])
    total_sub = len(rels["es_subsidiaria_de"])
    total_san_ent = len(rels.get("entidad_aparece_en", []))
    total_san_inv = len(rels.get("aparece_en", []))
    total_wal = len(d["wallets"])
    total_tx  = len(d["transacciones"])
    print(f"  [large] chains={num_chains}  branching={branching}  depth={depth}")
    print(f"  [large] entidades_legales  total: {total_ent}")
    print(f"  [large] es_subsidiaria_de  total: {total_sub}")
    print(f"  [large] wallets            total: {total_wal}")
    print(f"  [large] transacciones      total: {total_tx}")
    print(f"  [large] entidad_aparece_en total: {total_san_ent}  (entidades sancionadas)")
    print(f"  [large] aparece_en         total: {total_san_inv}  (inversores sancionados UBO)")
    if bulk_sanctions > 0:
        print(f"  [large] bulk sanctions     target: {bulk_sanctions}  (10k entidades × 5 listas)")
    print(f"  [large] Para Q3: usar LF0000–LF{num_chains - 1:04d} como inversor_id")
    print(f"  [large] Para Q4: usar LW_F0000–LW_F{num_chains - 1:04d} como wallet_id")
