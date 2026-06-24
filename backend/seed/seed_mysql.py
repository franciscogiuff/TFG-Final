"""
Seeds MySQL from data/synthetic_data.json.
Run inside backend container: python seed/seed_mysql.py
"""

import json
import os

import mysql.connector

import sys

sys.path.insert(0, os.path.dirname(__file__))
from bulk_data import run_mysql_bulk

DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/synthetic_data.json")
DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")

conn = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST", "localhost"),
    port=int(os.getenv("MYSQL_PORT", 3306)),
    database=os.getenv("MYSQL_DATABASE", "compliance_db"),
    user=os.getenv("MYSQL_USER", "compliance_user"),
    password=os.getenv("MYSQL_PASSWORD", "compliance123"),
)
cur = conn.cursor()

DDL = """
DROP TABLE IF EXISTS wallet_servicio;
DROP TABLE IF EXISTS inversor_familiares;
DROP TABLE IF EXISTS inversor_cargos;
DROP TABLE IF EXISTS servicios;
DROP TABLE IF EXISTS cargos_politicos;
DROP TABLE IF EXISTS emitido_en;
DROP TABLE IF EXISTS registrada_en;
DROP TABLE IF EXISTS opera_en;
DROP TABLE IF EXISTS entidad_sanciones;
DROP TABLE IF EXISTS inversor_sanciones;
DROP TABLE IF EXISTS involucra_token;
DROP TABLE IF EXISTS transaccion_destino;
DROP TABLE IF EXISTS transaccion_origen;
DROP TABLE IF EXISTS inversor_wallets;
DROP TABLE IF EXISTS wallet_entidad;
DROP TABLE IF EXISTS subsidiarias;
DROP TABLE IF EXISTS inversor_entidades;
DROP TABLE IF EXISTS transacciones;
DROP TABLE IF EXISTS wallets;
DROP TABLE IF EXISTS tokens;
DROP TABLE IF EXISTS entidades_legales;
DROP TABLE IF EXISTS inversores;
DROP TABLE IF EXISTS listas_sanciones;
DROP TABLE IF EXISTS jurisdicciones;

CREATE TABLE jurisdicciones (
    id            VARCHAR(20)  PRIMARY KEY,
    pais          VARCHAR(200) NOT NULL,
    codigo_iso    CHAR(2)      NOT NULL,
    nivel_riesgo  ENUM('low','medium','high','blacklist') NOT NULL
);

CREATE TABLE listas_sanciones (
    id                  VARCHAR(10)  PRIMARY KEY,
    nombre              VARCHAR(50)  NOT NULL,
    fecha_actualizacion DATE         NOT NULL
);

CREATE TABLE cargos_politicos (
    id           VARCHAR(50)  PRIMARY KEY,
    titulo       VARCHAR(255) NOT NULL,
    pais         VARCHAR(200) NOT NULL,
    fecha_inicio DATE,
    fecha_fin    DATE,
    tipo         VARCHAR(50)  NOT NULL
);

CREATE TABLE servicios (
    id             VARCHAR(20) PRIMARY KEY,
    nombre         VARCHAR(120) NOT NULL,
    tipo           VARCHAR(50)  NOT NULL,
    tiene_kyc      TINYINT(1)  NOT NULL,
    esta_bloqueado TINYINT(1)  NOT NULL
);

CREATE TABLE entidades_legales (
    id                 VARCHAR(50)  PRIMARY KEY,
    nombre             VARCHAR(255) NOT NULL,
    tipo               ENUM('empresa','fondo','trust','holding') NOT NULL,
    jurisdiccion_id    VARCHAR(20),
    fecha_constitucion DATE,
    FOREIGN KEY (jurisdiccion_id) REFERENCES jurisdicciones(id),
    INDEX idx_ent_jur (jurisdiccion_id)
);

CREATE TABLE inversores (
    id              VARCHAR(50)  PRIMARY KEY,
    nombre          VARCHAR(255) NOT NULL,
    tipo            ENUM('individual','institucional') NOT NULL,
    jurisdiccion_id VARCHAR(20),
    estado_kyc      ENUM('verified','pending','rejected') NOT NULL,
    nivel_riesgo    ENUM('low','medium','high') NOT NULL,
    fecha_registro  DATE,
    FOREIGN KEY (jurisdiccion_id) REFERENCES jurisdicciones(id),
    INDEX idx_inv_jur (jurisdiccion_id),
    INDEX idx_inv_kyc (estado_kyc)
);

CREATE TABLE inversor_cargos (
    inversor_id VARCHAR(50) NOT NULL,
    cargo_id   VARCHAR(50) NOT NULL,
    PRIMARY KEY (inversor_id, cargo_id),
    FOREIGN KEY (inversor_id) REFERENCES inversores(id) ON DELETE CASCADE,
    FOREIGN KEY (cargo_id)   REFERENCES cargos_politicos(id) ON DELETE CASCADE
);

CREATE TABLE inversor_familiares (
    inversor_id VARCHAR(50) NOT NULL,
    familiar_id VARCHAR(50) NOT NULL,
    parentesco VARCHAR(50)  NOT NULL,
    PRIMARY KEY (inversor_id, familiar_id),
    FOREIGN KEY (inversor_id) REFERENCES inversores(id) ON DELETE CASCADE,
    FOREIGN KEY (familiar_id) REFERENCES inversores(id) ON DELETE CASCADE
);

CREATE TABLE tokens (
    id              VARCHAR(20)  PRIMARY KEY,
    simbolo         VARCHAR(20)  NOT NULL,
    nombre          VARCHAR(100) NOT NULL,
    emisor          VARCHAR(50),
    tipo            ENUM('security','utility') NOT NULL,
    red             VARCHAR(50)  NOT NULL,
    jurisdiccion_id VARCHAR(20),
    FOREIGN KEY (emisor)          REFERENCES inversores(id),
    FOREIGN KEY (jurisdiccion_id) REFERENCES jurisdicciones(id),
    INDEX idx_tok_emisor (emisor),
    INDEX idx_tok_jur    (jurisdiccion_id)
);

CREATE TABLE wallets (
    id             VARCHAR(50)   PRIMARY KEY,
    direccion      VARCHAR(80)   NOT NULL,
    red            VARCHAR(50)   NOT NULL,
    fecha_creacion DATE,
    estado         ENUM('active','inactive','flagged') NOT NULL,
    INDEX idx_wal_estado (estado)
);

CREATE TABLE transacciones (
    id      VARCHAR(20)  PRIMARY KEY,
    monto   DECIMAL(18,4) NOT NULL,
    moneda  VARCHAR(10)  NOT NULL,
    fecha   DATE         NOT NULL,
    estado  ENUM('completed','pending','failed') NOT NULL,
    tipo    ENUM('transfer','mint','burn') NOT NULL,
    INDEX idx_tx_fecha (fecha)
);

CREATE TABLE inversor_entidades (
    inversor_id          VARCHAR(50) NOT NULL,
    entidad_id           VARCHAR(50) NOT NULL,
    porcentaje_control   DECIMAL(5,2),
    desde_fecha          DATE,
    PRIMARY KEY (inversor_id, entidad_id),
    FOREIGN KEY (inversor_id) REFERENCES inversores(id) ON DELETE CASCADE,
    FOREIGN KEY (entidad_id)  REFERENCES entidades_legales(id) ON DELETE CASCADE,
    INDEX idx_ie_ent (entidad_id),
    INDEX idx_ie_inv (inversor_id)
);

CREATE TABLE subsidiarias (
    entidad_hija_id          VARCHAR(50) NOT NULL,
    entidad_padre_id         VARCHAR(50) NOT NULL,
    porcentaje_participacion DECIMAL(5,2),
    PRIMARY KEY (entidad_hija_id, entidad_padre_id),
    FOREIGN KEY (entidad_hija_id)  REFERENCES entidades_legales(id) ON DELETE CASCADE,
    FOREIGN KEY (entidad_padre_id) REFERENCES entidades_legales(id) ON DELETE CASCADE,
    INDEX idx_sub_padre (entidad_padre_id),
    INDEX idx_sub_hija  (entidad_hija_id)
);

CREATE TABLE inversor_wallets (
    inversor_id VARCHAR(50) NOT NULL,
    wallet_id   VARCHAR(50) NOT NULL,
    verificada  TINYINT(1)  NOT NULL DEFAULT 0,
    PRIMARY KEY (inversor_id, wallet_id),
    FOREIGN KEY (inversor_id) REFERENCES inversores(id) ON DELETE CASCADE,
    FOREIGN KEY (wallet_id)   REFERENCES wallets(id) ON DELETE CASCADE,
    INDEX idx_iw_wallet   (wallet_id),
    INDEX idx_iw_inversor (inversor_id)
);

CREATE TABLE wallet_entidad (
    entidad_id VARCHAR(50) NOT NULL,
    wallet_id  VARCHAR(50) NOT NULL,
    verificada TINYINT(1)  NOT NULL DEFAULT 0,
    PRIMARY KEY (entidad_id, wallet_id),
    FOREIGN KEY (entidad_id) REFERENCES entidades_legales(id) ON DELETE CASCADE,
    FOREIGN KEY (wallet_id)  REFERENCES wallets(id) ON DELETE CASCADE,
    INDEX idx_we_wallet  (wallet_id),
    INDEX idx_we_entidad (entidad_id)
);

CREATE TABLE transaccion_origen (
    transaccion_id VARCHAR(20) NOT NULL,
    wallet_id      VARCHAR(50) NOT NULL,
    PRIMARY KEY (transaccion_id),
    FOREIGN KEY (transaccion_id) REFERENCES transacciones(id) ON DELETE CASCADE,
    FOREIGN KEY (wallet_id)      REFERENCES wallets(id) ON DELETE CASCADE,
    INDEX idx_to_wallet (wallet_id)
);

CREATE TABLE transaccion_destino (
    transaccion_id VARCHAR(20) NOT NULL,
    wallet_id      VARCHAR(50) NOT NULL,
    PRIMARY KEY (transaccion_id),
    FOREIGN KEY (transaccion_id) REFERENCES transacciones(id) ON DELETE CASCADE,
    FOREIGN KEY (wallet_id)      REFERENCES wallets(id) ON DELETE CASCADE,
    INDEX idx_td_wallet (wallet_id)
);

CREATE TABLE involucra_token (
    transaccion_id VARCHAR(20)   NOT NULL,
    token_id       VARCHAR(20)   NOT NULL,
    cantidad       DECIMAL(18,4),
    PRIMARY KEY (transaccion_id, token_id),
    FOREIGN KEY (transaccion_id) REFERENCES transacciones(id) ON DELETE CASCADE,
    FOREIGN KEY (token_id)       REFERENCES tokens(id) ON DELETE CASCADE,
    INDEX idx_it_token (token_id)
);

CREATE TABLE inversor_sanciones (
    inversor_id     VARCHAR(50) NOT NULL,
    lista_id        VARCHAR(10) NOT NULL,
    fecha_inclusion DATE,
    motivo          VARCHAR(200),
    PRIMARY KEY (inversor_id, lista_id),
    FOREIGN KEY (inversor_id) REFERENCES inversores(id) ON DELETE CASCADE,
    FOREIGN KEY (lista_id)    REFERENCES listas_sanciones(id),
    INDEX idx_is_lista (lista_id),
    INDEX idx_is_inv   (inversor_id)
);

CREATE TABLE entidad_sanciones (
    entidad_id      VARCHAR(50) NOT NULL,
    lista_id        VARCHAR(10) NOT NULL,
    fecha_inclusion DATE,
    motivo          VARCHAR(200),
    PRIMARY KEY (entidad_id, lista_id),
    FOREIGN KEY (entidad_id) REFERENCES entidades_legales(id) ON DELETE CASCADE,
    FOREIGN KEY (lista_id)   REFERENCES listas_sanciones(id),
    INDEX idx_es_lista (lista_id),
    INDEX idx_es_ent   (entidad_id)
);

CREATE TABLE opera_en (
    inversor_id     VARCHAR(50) NOT NULL,
    jurisdiccion_id VARCHAR(20) NOT NULL,
    PRIMARY KEY (inversor_id, jurisdiccion_id),
    FOREIGN KEY (inversor_id)     REFERENCES inversores(id) ON DELETE CASCADE,
    FOREIGN KEY (jurisdiccion_id) REFERENCES jurisdicciones(id) ON DELETE CASCADE,
    INDEX idx_oe_inv (inversor_id),
    INDEX idx_oe_jur (jurisdiccion_id)
);

CREATE TABLE registrada_en (
    entidad_id      VARCHAR(50) NOT NULL,
    jurisdiccion_id VARCHAR(20) NOT NULL,
    PRIMARY KEY (entidad_id, jurisdiccion_id),
    FOREIGN KEY (entidad_id)      REFERENCES entidades_legales(id) ON DELETE CASCADE,
    FOREIGN KEY (jurisdiccion_id) REFERENCES jurisdicciones(id) ON DELETE CASCADE,
    INDEX idx_re_ent (entidad_id),
    INDEX idx_re_jur (jurisdiccion_id)
);

CREATE TABLE emitido_en (
    token_id        VARCHAR(20) NOT NULL,
    jurisdiccion_id VARCHAR(20) NOT NULL,
    PRIMARY KEY (token_id, jurisdiccion_id),
    FOREIGN KEY (token_id)        REFERENCES tokens(id) ON DELETE CASCADE,
    FOREIGN KEY (jurisdiccion_id) REFERENCES jurisdicciones(id) ON DELETE CASCADE,
    INDEX idx_ee_tok (token_id),
    INDEX idx_ee_jur (jurisdiccion_id)
);

CREATE TABLE wallet_servicio (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    wallet_id     VARCHAR(50) NOT NULL,
    servicio_id   VARCHAR(20) NOT NULL,
    fecha         DATE,
    monto         DECIMAL(18,4),
    tipo_operacion VARCHAR(40),
    FOREIGN KEY (wallet_id)   REFERENCES wallets(id) ON DELETE CASCADE,
    FOREIGN KEY (servicio_id) REFERENCES servicios(id) ON DELETE CASCADE,
    INDEX idx_ws_w (wallet_id),
    INDEX idx_ws_s (servicio_id)
);
"""


def run_ddl():
    for stmt in DDL.strip().split(";"):
        stmt = stmt.strip()
        if stmt:
            cur.execute(stmt)
    conn.commit()
    print("  Schema created")


def seed(data):
    # Orden: juris -> listas -> cargos, servicios -> inversores/entidades -> ...
    cur.executemany(
        "INSERT INTO jurisdicciones VALUES (%s,%s,%s,%s)",
        [(j["id"], j["pais"], j["codigo_iso"], j["nivel_riesgo"]) for j in data["jurisdicciones"]],
    )
    print(f"  jurisdicciones: {cur.rowcount}")

    cur.executemany(
        "INSERT INTO listas_sanciones VALUES (%s,%s,%s)",
        [(ls["id"], ls["nombre"], ls["fecha_actualizacion"]) for ls in data["listas_sanciones"]],
    )
    print(f"  listas_sanciones: {cur.rowcount}")

    cps = data.get("cargos_politicos") or []
    if cps:
        cur.executemany(
            "INSERT INTO cargos_politicos (id, titulo, pais, fecha_inicio, fecha_fin, tipo) VALUES (%s,%s,%s,%s,%s,%s)",
            [
                (
                    c["id"],
                    c["titulo"],
                    c["pais"],
                    c.get("fecha_inicio"),
                    c.get("fecha_fin"),
                    c["tipo"],
                )
                for c in cps
            ],
        )
        print(f"  cargos_politicos: {cur.rowcount}")

    svs = data.get("servicios") or []
    if svs:
        cur.executemany(
            "INSERT INTO servicios (id, nombre, tipo, tiene_kyc, esta_bloqueado) VALUES (%s,%s,%s,%s,%s)",
            [
                (s["id"], s["nombre"], s["tipo"], 1 if s.get("tiene_kyc") else 0, 1 if s.get("esta_bloqueado") else 0)
                for s in svs
            ],
        )
        print(f"  servicios: {cur.rowcount}")

    cur.executemany(
        "INSERT INTO inversores VALUES (%s,%s,%s,%s,%s,%s,%s)",
        [
            (i["id"], i["nombre"], i["tipo"], i["jurisdiccion_id"], i["estado_kyc"], i["nivel_riesgo"], i["fecha_registro"])
            for i in data["inversores"]
        ],
    )
    print(f"  inversores: {cur.rowcount}")

    cur.executemany(
        "INSERT INTO entidades_legales VALUES (%s,%s,%s,%s,%s)",
        [
            (e["id"], e["nombre"], e["tipo"], e["jurisdiccion_id"], e.get("fecha_constitucion"))
            for e in data["entidades_legales"]
        ],
    )
    print(f"  entidades_legales: {cur.rowcount}")

    cur.executemany(
        "INSERT INTO tokens VALUES (%s,%s,%s,%s,%s,%s,%s)",
        [
            (t["id"], t["simbolo"], t["nombre"], t["emisor"], t["tipo"], t["red"], t["jurisdiccion_id"])
            for t in data["tokens"]
        ],
    )
    print(f"  tokens: {cur.rowcount}")

    cur.executemany(
        "INSERT INTO wallets VALUES (%s,%s,%s,%s,%s)",
        [(w["id"], w["direccion"], w["red"], w["fecha_creacion"], w["estado"]) for w in data["wallets"]],
    )
    print(f"  wallets: {cur.rowcount}")

    cur.executemany(
        "INSERT INTO transacciones VALUES (%s,%s,%s,%s,%s,%s)",
        [(t["id"], t["monto"], t["moneda"], t["fecha"], t["estado"], t["tipo"]) for t in data["transacciones"]],
    )
    print(f"  transacciones: {cur.rowcount}")

    rels = data.get("relaciones") or {}

    def rows(key):
        return rels.get(key) or []

    cur.executemany(
        "INSERT IGNORE INTO inversor_entidades VALUES (%s,%s,%s,%s)",
        [(r["inversor_id"], r["entidad_id"], r.get("porcentaje_control"), r.get("desde_fecha")) for r in rows("controla")]
        + [(r["inversor_id"], r["entidad_id"], r.get("porcentaje_beneficio"), None) for r in rows("es_beneficiario_de")],
    )
    print(f"  inversor_entidades: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO subsidiarias VALUES (%s,%s,%s)",
        [
            (r["entidad_hija_id"], r["entidad_padre_id"], r.get("porcentaje_participacion"))
            for r in rows("es_subsidiaria_de")
        ],
    )
    print(f"  subsidiarias: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO inversor_wallets VALUES (%s,%s,%s)",
        [(r["inversor_id"], r["wallet_id"], 1 if r.get("verificada") else 0) for r in rows("posee_wallet")],
    )
    print(f"  inversor_wallets: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO wallet_entidad VALUES (%s,%s,%s)",
        [(r["entidad_id"], r["wallet_id"], 1 if r.get("verificada") else 0) for r in rows("wallet_de_entidad")],
    )
    print(f"  wallet_entidad: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO transaccion_origen VALUES (%s,%s)",
        [(r["transaccion_id"], r["wallet_id"]) for r in rows("realizo_transaccion")],
    )
    print(f"  transaccion_origen: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO transaccion_destino VALUES (%s,%s)",
        [(r["transaccion_id"], r["wallet_id"]) for r in rows("recibio_fondos_de")],
    )
    print(f"  transaccion_destino: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO involucra_token VALUES (%s,%s,%s)",
        [(r["transaccion_id"], r["token_id"], r.get("cantidad")) for r in rows("involucra_token")],
    )
    print(f"  involucra_token: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO inversor_sanciones VALUES (%s,%s,%s,%s)",
        [
            (r["inversor_id"], r["lista_id"], r.get("fecha_inclusion"), r.get("motivo"))
            for r in rows("aparece_en")
        ],
    )
    print(f"  inversor_sanciones: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO entidad_sanciones VALUES (%s,%s,%s,%s)",
        [
            (r["entidad_id"], r["lista_id"], r.get("fecha_inclusion"), r.get("motivo"))
            for r in rows("entidad_aparece_en")
        ],
    )
    print(f"  entidad_sanciones: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO opera_en VALUES (%s,%s)",
        [(r["inversor_id"], r["jurisdiccion_id"]) for r in rows("opera_en")],
    )
    print(f"  opera_en: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO registrada_en VALUES (%s,%s)",
        [(r["entidad_id"], r["jurisdiccion_id"]) for r in rows("registrada_en")],
    )
    print(f"  registrada_en: {cur.rowcount}")

    cur.executemany(
        "INSERT IGNORE INTO emitido_en VALUES (%s,%s)",
        [(r["token_id"], r["jurisdiccion_id"]) for r in rows("emitido_en")],
    )
    print(f"  emitido_en: {cur.rowcount}")

    tcar = rows("tiene_cargo")
    if tcar:
        cur.executemany(
            "INSERT INTO inversor_cargos (inversor_id, cargo_id) VALUES (%s,%s)",
            [(r["inversor_id"], r["cargo_id"]) for r in tcar],
        )
        print(f"  inversor_cargos: {cur.rowcount}")

    fam = rows("es_familiar_de")
    if fam:
        cur.executemany(
            "INSERT INTO inversor_familiares (inversor_id, familiar_id, parentesco) VALUES (%s,%s,%s)",
            [(r["inversor_id"], r["familiar_id"], r["parentesco"]) for r in fam],
        )
        print(f"  inversor_familiares: {cur.rowcount}")

    ws = rows("wallet_servicio")
    if ws:
        cur.executemany(
            "INSERT INTO wallet_servicio (wallet_id, servicio_id, fecha, monto, tipo_operacion) VALUES (%s,%s,%s,%s,%s)",
            [
                (r["wallet_id"], r["servicio_id"], r.get("fecha"), r.get("monto"), r.get("tipo_operacion"))
                for r in ws
            ],
        )
        print(f"  wallet_servicio: {cur.rowcount}")

    conn.commit()


def main():
    with open(DATA_PATH, encoding="utf-8") as f:
        data = json.load(f)

    print("Creating schema...")
    run_ddl()
    print("Seeding data (JSON)...")
    seed(data)
    print("Seeding bulk (personas/empresas)...")
    run_mysql_bulk(cur, conn, DATA_DIR)
    cur.close()
    conn.close()
    print("\nMySQL seed complete.")


if __name__ == "__main__":
    main()
