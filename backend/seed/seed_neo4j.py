"""
Seeds Neo4j from data/synthetic_data.json.
Run inside backend container: python seed/seed_neo4j.py
"""

import json
import os
import sys

from neo4j import GraphDatabase

sys.path.insert(0, os.path.dirname(__file__))
from bulk_data import run_neo4j_bulk

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/synthetic_data.json")
DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")

driver = GraphDatabase.driver(
    os.getenv("NEO4J_URI", "bolt://localhost:7687"),
    auth=(os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD", "compliance123")),
)


def clear(session):
    session.run("MATCH (n) DETACH DELETE n")
    print("  Cleared existing data")


def create_constraints(session):
    constraints = [
        "CREATE CONSTRAINT inv_id IF NOT EXISTS FOR (n:Inversor) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT ent_id IF NOT EXISTS FOR (n:EntidadLegal) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT wal_id IF NOT EXISTS FOR (n:Wallet) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT tx_id  IF NOT EXISTS FOR (n:Transaccion) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT tok_id IF NOT EXISTS FOR (n:Token) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT jur_id IF NOT EXISTS FOR (n:Jurisdiccion) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT ls_id  IF NOT EXISTS FOR (n:ListaSanciones) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT cp_id IF NOT EXISTS FOR (n:CargoPolitico) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT sv_id IF NOT EXISTS FOR (n:Servicio) REQUIRE n.id IS UNIQUE",
    ]
    for c in constraints:
        session.run(c)
    print("  Constraints created")


def seed_nodes(session, data):
    for j in data["jurisdicciones"]:
        session.run("MERGE (j:Jurisdiccion {id: $id}) SET j += $props", id=j["id"], props=j)
    print(f"  Jurisdicciones: {len(data['jurisdicciones'])}")

    for ls in data["listas_sanciones"]:
        session.run("MERGE (l:ListaSanciones {id: $id}) SET l += $props", id=ls["id"], props=ls)
    print(f"  ListaSanciones: {len(data['listas_sanciones'])}")

    for c in data.get("cargos_politicos") or []:
        session.run("MERGE (x:CargoPolitico {id: $id}) SET x += $props", id=c["id"], props=c)
    ncp = len(data.get("cargos_politicos") or [])
    if ncp:
        print(f"  CargoPolitico: {ncp}")

    for s in data.get("servicios") or []:
        session.run("MERGE (x:Servicio {id: $id}) SET x += $props", id=s["id"], props=s)
    nsv = len(data.get("servicios") or [])
    if nsv:
        print(f"  Servicios: {nsv}")

    for t in data["tokens"]:
        session.run("MERGE (t:Token {id: $id}) SET t += $props", id=t["id"], props=t)
    print(f"  Tokens: {len(data['tokens'])}")

    for inv in data["inversores"]:
        session.run("MERGE (i:Inversor {id: $id}) SET i += $props", id=inv["id"], props=inv)
    print(f"  Inversores: {len(data['inversores'])}")

    for ent in data["entidades_legales"]:
        session.run("MERGE (e:EntidadLegal {id: $id}) SET e += $props", id=ent["id"], props=ent)
    print(f"  EntidadesLegales: {len(data['entidades_legales'])}")

    for w in data["wallets"]:
        session.run("MERGE (w:Wallet {id: $id}) SET w += $props", id=w["id"], props=w)
    print(f"  Wallets: {len(data['wallets'])}")

    for tx in data["transacciones"]:
        session.run("MERGE (t:Transaccion {id: $id}) SET t += $props", id=tx["id"], props=tx)
    print(f"  Transacciones: {len(data['transacciones'])}")


def seed_relationships(session, rels):
    rels = rels or {}

    def g(key, default=()):
        return rels.get(key) or list(default)

    for r in g("controla"):
        session.run(
            "MATCH (i:Inversor {id: $inv}), (e:EntidadLegal {id: $ent}) "
            "MERGE (i)-[:CONTROLA {porcentaje_control: $pct, desde_fecha: $fecha}]->(e)",
            inv=r["inversor_id"],
            ent=r["entidad_id"],
            pct=r["porcentaje_control"],
            fecha=r.get("desde_fecha"),
        )
    print(f"  CONTROLA: {len(g('controla'))}")

    for r in g("es_subsidiaria_de"):
        session.run(
            "MATCH (hija:EntidadLegal {id: $hija}), (padre:EntidadLegal {id: $padre}) "
            "MERGE (hija)-[:ES_SUBSIDIARIA_DE {porcentaje_participacion: $pct}]->(padre)",
            hija=r["entidad_hija_id"],
            padre=r["entidad_padre_id"],
            pct=r["porcentaje_participacion"],
        )
    print(f"  ES_SUBSIDIARIA_DE: {len(g('es_subsidiaria_de'))}")

    for r in g("es_beneficiario_de"):
        session.run(
            "MATCH (i:Inversor {id: $inv}), (e:EntidadLegal {id: $ent}) "
            "MERGE (i)-[:ES_BENEFICIARIO_DE {porcentaje_beneficio: $pct}]->(e)",
            inv=r["inversor_id"],
            ent=r["entidad_id"],
            pct=r["porcentaje_beneficio"],
        )
    print(f"  ES_BENEFICIARIO_DE: {len(g('es_beneficiario_de'))}")

    for r in g("posee_wallet"):
        session.run(
            "MATCH (i:Inversor {id: $inv}), (w:Wallet {id: $wal}) "
            "MERGE (i)-[:POSEE_WALLET {verificada: $ver}]->(w)",
            inv=r["inversor_id"],
            wal=r["wallet_id"],
            ver=r["verificada"],
        )
    print(f"  POSEE_WALLET: {len(g('posee_wallet'))}")

    for r in g("wallet_de_entidad"):
        session.run(
            "MATCH (e:EntidadLegal {id: $ent}), (w:Wallet {id: $wal}) "
            "MERGE (e)-[:WALLET_DE_ENTIDAD {verificada: $ver}]->(w)",
            ent=r["entidad_id"],
            wal=r["wallet_id"],
            ver=r["verificada"],
        )
    print(f"  WALLET_DE_ENTIDAD: {len(g('wallet_de_entidad'))}")

    for r in g("realizo_transaccion"):
        session.run(
            "MATCH (w:Wallet {id: $wal}), (t:Transaccion {id: $tx}) " "MERGE (w)-[:REALIZO_TRANSACCION]->(t)",
            wal=r["wallet_id"],
            tx=r["transaccion_id"],
        )
    print(f"  REALIZO_TRANSACCION: {len(g('realizo_transaccion'))}")

    for r in g("recibio_fondos_de"):
        session.run(
            "MATCH (t:Transaccion {id: $tx}), (w:Wallet {id: $wal}) " "MERGE (t)-[:RECIBIO_FONDOS_DE]->(w)",
            tx=r["transaccion_id"],
            wal=r["wallet_id"],
        )
    print(f"  RECIBIO_FONDOS_DE: {len(g('recibio_fondos_de'))}")

    for r in g("involucra_token"):
        session.run(
            "MATCH (t:Transaccion {id: $tx}), (tok:Token {id: $tok}) "
            "MERGE (t)-[:INVOLUCRA_TOKEN {cantidad: $cant}]->(tok)",
            tx=r["transaccion_id"],
            tok=r["token_id"],
            cant=r["cantidad"],
        )
    print(f"  INVOLUCRA_TOKEN: {len(g('involucra_token'))}")

    for r in g("aparece_en"):
        session.run(
            "MATCH (i:Inversor {id: $inv}), (l:ListaSanciones {id: $ls}) "
            "MERGE (i)-[:APARECE_EN {fecha_inclusion: $fecha, motivo: $motivo}]->(l)",
            inv=r["inversor_id"],
            ls=r["lista_id"],
            fecha=r.get("fecha_inclusion"),
            motivo=r.get("motivo"),
        )
    print(f"  APARECE_EN: {len(g('aparece_en'))}")

    for r in g("entidad_aparece_en"):
        session.run(
            "MATCH (e:EntidadLegal {id: $ent}), (l:ListaSanciones {id: $ls}) "
            "MERGE (e)-[:ENTIDAD_APARECE_EN {fecha_inclusion: $fecha, motivo: $motivo}]->(l)",
            ent=r["entidad_id"],
            ls=r["lista_id"],
            fecha=r.get("fecha_inclusion"),
            motivo=r.get("motivo"),
        )
    print(f"  ENTIDAD_APARECE_EN: {len(g('entidad_aparece_en'))}")

    for r in g("opera_en"):
        session.run(
            "MATCH (i:Inversor {id: $inv}), (j:Jurisdiccion {id: $jur}) " "MERGE (i)-[:OPERA_EN]->(j)",
            inv=r["inversor_id"],
            jur=r["jurisdiccion_id"],
        )
    print(f"  OPERA_EN: {len(g('opera_en'))}")

    for r in g("registrada_en"):
        session.run(
            "MATCH (e:EntidadLegal {id: $ent}), (j:Jurisdiccion {id: $jur}) " "MERGE (e)-[:REGISTRADA_EN]->(j)",
            ent=r["entidad_id"],
            jur=r["jurisdiccion_id"],
        )
    print(f"  REGISTRADA_EN: {len(g('registrada_en'))}")

    for r in g("emitido_en"):
        session.run(
            "MATCH (t:Token {id: $tok}), (j:Jurisdiccion {id: $jur}) " "MERGE (t)-[:EMITIDO_EN]->(j)",
            tok=r["token_id"],
            jur=r["jurisdiccion_id"],
        )
    print(f"  EMITIDO_EN: {len(g('emitido_en'))}")

    for r in g("tiene_cargo"):
        session.run(
            "MATCH (i:Inversor {id: $inv}), (c:CargoPolitico {id: $c}) " "MERGE (i)-[:TIENE_CARGO]->(c)",
            inv=r["inversor_id"],
            c=r["cargo_id"],
        )
    print(f"  TIENE_CARGO: {len(g('tiene_cargo'))}")

    for r in g("es_familiar_de"):
        session.run(
            "MATCH (i:Inversor {id: $inv}), (f:Inversor {id: $fid}) "
            "MERGE (i)-[:ES_FAMILIAR_DE {parentesco: $p}]->(f)",
            inv=r["inversor_id"],
            fid=r["familiar_id"],
            p=r["parentesco"],
        )
    print(f"  ES_FAMILIAR_DE: {len(g('es_familiar_de'))}")

    for r in g("wallet_servicio"):
        session.run(
            "MATCH (w:Wallet {id: $w}), (s:Servicio {id: $sid}) "
            "CREATE (w)-[:USO_SERVICIO {fecha: $f, monto: $m, tipo_operacion: $t}]->(s)",
            w=r["wallet_id"],
            sid=r["servicio_id"],
            f=str(r.get("fecha")) if r.get("fecha") is not None else None,
            m=r.get("monto"),
            t=r.get("tipo_operacion"),
        )
    print(f"  USO_SERVICIO: {len(g('wallet_servicio'))}")


def main():
    with open(DATA_PATH, encoding="utf-8") as f:
        data = json.load(f)

    with driver.session() as session:
        print("Clearing...")
        clear(session)
        print("Creating constraints...")
        create_constraints(session)
        print("Seeding nodes...")
        seed_nodes(session, data)
        rels = data.get("relaciones") or {}
        print("Seeding relationships...")
        seed_relationships(session, rels)
        print("Seeding bulk (personas/empresas)...")
        run_neo4j_bulk(session, DATA_DIR)

    driver.close()
    print("\nNeo4j seed complete.")


if __name__ == "__main__":
    main()
