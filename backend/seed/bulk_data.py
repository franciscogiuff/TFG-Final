"""
Carga masiva desde data/personas.json y data/empresas.json hacia MySQL y Neo4j.
Control: BULK_PERSONAS_MAX y BULK_EMPRESAS_MAX (all, -1 o 0 = todo el archivo; por defecto 10_000 c/u).
"""
import json
import os
import random
from datetime import date, timedelta

random.seed(1234)


def _juris_list(data_dir):
    p = os.path.join(data_dir, "jurisdicciones_completas.json")
    with open(p, encoding="utf-8") as f:
        j = json.load(f)
    return [x["id"] for x in j], j


def _cap(env_key, default):
    v = os.getenv(env_key, str(default))
    if v.lower() in ("", "all", "-1"):
        return None
    if v == "0":
        return 0
    return int(v)


def _rand_day(sy, ey):
    a = date(sy, 1, 1)
    b = date(ey, 12, 31)
    return a + timedelta(days=random.randint(0, (b - a).days))


def _rand_kyc_riesgo():
    k = random.choices(["verified", "pending", "rejected"], weights=[70, 20, 10])[0]
    r = random.choices(["low", "medium", "high"], weights=[50, 35, 15])[0]
    t = random.choice(["individual", "institucional"])
    return k, r, t


def run_mysql_bulk(cur, conn, data_dir):
    max_p = _cap("BULK_PERSONAS_MAX", 10_000)
    max_e = _cap("BULK_EMPRESAS_MAX", 10_000)

    jur_ids, _jrows = _juris_list(data_dir)

    personas_path = os.path.join(data_dir, "personas.json")
    empresas_path = os.path.join(data_dir, "empresas.json")

    if not os.path.isfile(personas_path) or not os.path.isfile(empresas_path):
        print("  (bulk) Sin personas.json / empresas.json — se omite.")
        return 0, 0

    with open(personas_path, encoding="utf-8") as f:
        personas = json.load(f)
    with open(empresas_path, encoding="utf-8") as f:
        empresas = json.load(f)

    n_p = min(len(personas), max_p) if max_p is not None else len(personas)
    n_e = min(len(empresas), max_e) if max_e is not None else len(empresas)
    n_p = max(0, n_p)
    n_e = max(0, n_e)
    if n_p == 0 and n_e == 0:
        return 0, 0

    n_ins = 0
    n_ent = 0

    if n_p:
        ins = []
        op = []
        for k in range(n_p):
            jid = jur_ids[k % len(jur_ids)]
            nm = (personas[k] or "?")[:255]
            kyc, nr, tp = _rand_kyc_riesgo()
            inv_id = f"IB{k+1:06d}"
            ins.append((inv_id, nm, tp, jid, kyc, nr, str(_rand_day(2018, 2023))))
            op.append((inv_id, jid))
        for chunk in (ins[i : i + 5000] for i in range(0, len(ins), 5000)):
            cur.executemany(
                "INSERT INTO inversores (id, nombre, tipo, jurisdiccion_id, estado_kyc, nivel_riesgo, fecha_registro) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                chunk,
            )
        for chunk in (op[i : i + 5000] for i in range(0, len(op), 5000)):
            cur.executemany("INSERT IGNORE INTO opera_en (inversor_id, jurisdiccion_id) VALUES (%s,%s)", chunk)
        print(f"  bulk inversores:   {n_p} (hasta {ins[-1][0]})")
        n_ins = n_p

    if n_e:
        en = []
        re = []
        tps = ["empresa", "fondo", "trust", "holding"]
        for k in range(n_e):
            j = jur_ids[(k * 3) % len(jur_ids)]
            nm = (empresas[k] or "?")[:255]
            eid = f"EB{k+1:05d}"
            en.append((eid, nm, random.choice(tps), j, str(_rand_day(2000, 2020))))
            re.append((eid, j))
        for chunk in (en[i : i + 5000] for i in range(0, len(en), 5000)):
            cur.executemany(
                "INSERT INTO entidades_legales (id, nombre, tipo, jurisdiccion_id, fecha_constitucion) VALUES (%s,%s,%s,%s,%s)",
                chunk,
            )
        for chunk in (re[i : i + 5000] for i in range(0, len(re), 5000)):
            cur.executemany(
                "INSERT IGNORE INTO registrada_en (entidad_id, jurisdiccion_id) VALUES (%s,%s)", chunk
            )
        print(f"  bulk entidades:   {n_e} (hasta {en[-1][0]})")
        n_ent = n_e

    conn.commit()
    return n_ins, n_ent


def run_neo4j_bulk(session, data_dir):
    max_p = _cap("BULK_PERSONAS_MAX", 10_000)
    max_e = _cap("BULK_EMPRESAS_MAX", 10_000)
    jur_ids, _ = _juris_list(data_dir)
    personas_path = os.path.join(data_dir, "personas.json")
    empresas_path = os.path.join(data_dir, "empresas.json")
    if not os.path.isfile(personas_path) or not os.path.isfile(empresas_path):
        print("  (bulk neo4j) Sin archivos — se omite.")
        return 0, 0
    with open(personas_path, encoding="utf-8") as f:
        personas = json.load(f)
    with open(empresas_path, encoding="utf-8") as f:
        empresas = json.load(f)
    n_p = min(len(personas), max_p) if max_p is not None else len(personas)
    n_e = min(len(empresas), max_e) if max_e is not None else len(empresas)
    n_p = max(0, n_p)
    n_e = max(0, n_e)

    def batch_inv(chunk):
        session.run(
            """
            UNWIND $rows AS row
            MERGE (i:Inversor {id: row.id})
            SET i.nombre = row.nombre, i.tipo = row.tipo, i.jurisdiccion_id = row.jurisdiccion_id,
                i.estado_kyc = row.estado_kyc, i.nivel_riesgo = row.nivel_riesgo, i.fecha_registro = row.fecha_registro
            """,
            rows=chunk,
        )

    def batch_oe(chunk):
        session.run(
            """
            UNWIND $rows AS row
            MATCH (i:Inversor {id: row.inv})
            MATCH (j:Jurisdiccion {id: row.jur})
            MERGE (i)-[:OPERA_EN]->(j)
            """,
            rows=chunk,
        )

    def batch_ent(chunk):
        session.run(
            """
            UNWIND $rows AS row
            MERGE (e:EntidadLegal {id: row.id})
            SET e.nombre = row.nombre, e.tipo = row.tipo, e.jurisdiccion_id = row.jurisdiccion_id, e.fecha_constitucion = row.fecha
            """,
            rows=chunk,
        )

    def batch_re(chunk):
        session.run(
            """
            UNWIND $rows AS row
            MATCH (e:EntidadLegal {id: row.ent})
            MATCH (j:Jurisdiccion {id: row.jur})
            MERGE (e)-[:REGISTRADA_EN]->(j)
            """,
            rows=chunk,
        )

    np = 0
    if n_p:
        pack = []
        oep = []
        for k in range(n_p):
            jid = jur_ids[k % len(jur_ids)]
            kyc, nr, tp = _rand_kyc_riesgo()
            iid = f"IB{k+1:06d}"
            pack.append(
                {
                    "id": iid,
                    "nombre": (personas[k] or "?")[:255],
                    "tipo": tp,
                    "jurisdiccion_id": jid,
                    "estado_kyc": kyc,
                    "nivel_riesgo": nr,
                    "fecha_registro": str(_rand_day(2018, 2023)),
                }
            )
            oep.append({"inv": iid, "jur": jid})
        for i in range(0, len(pack), 2000):
            batch_inv(pack[i : i + 2000])
            batch_oe(oep[i : i + 2000])
        print(f"  (neo4j bulk) inversores: {n_p}")
        np = n_p
    ne = 0
    if n_e:
        pack = []
        rer = []
        tps = ["empresa", "fondo", "trust", "holding"]
        for k in range(n_e):
            j = jur_ids[(k * 3) % len(jur_ids)]
            eid = f"EB{k+1:05d}"
            fd = str(_rand_day(2000, 2020))
            pack.append(
                {
                    "id": eid,
                    "nombre": (empresas[k] or "?")[:255],
                    "tipo": random.choice(tps),
                    "jurisdiccion_id": j,
                    "fecha": fd,
                }
            )
            rer.append({"ent": eid, "jur": j})
        for i in range(0, len(pack), 2000):
            batch_ent(pack[i : i + 2000])
            batch_re(rer[i : i + 2000])
        print(f"  (neo4j bulk) entidades: {n_e}")
        ne = n_e
    return np, ne
