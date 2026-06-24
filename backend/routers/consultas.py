from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any
import time

from database.neo4j_client import run_neo4j
from database.mysql_client import run_mysql
from database.queries import QUERIES

router = APIRouter()

# In-memory history (resets on restart — fine for a POC)
_history: list[dict] = []


class ConsultaRequest(BaseModel):
    tipo_consulta: int
    params: dict[str, str]


def _normalize_rows(rows: list[dict]) -> list[dict]:
    """Convert non-serializable types (date, Decimal, etc.) to str."""
    import datetime
    from decimal import Decimal

    def conv(v):
        if isinstance(v, (datetime.date, datetime.datetime)):
            return v.isoformat()
        if isinstance(v, Decimal):
            return float(v)
        if isinstance(v, list):
            return [conv(x) for x in v]
        return v

    return [{k: conv(v) for k, v in row.items()} for row in rows]


def _rows_equal(a: list[dict], b: list[dict]) -> bool:
    def sort_key(row):
        return sorted(str(v) for v in row.values())

    return sorted(a, key=sort_key) == sorted(b, key=sort_key)


@router.post("/consulta")
def ejecutar_consulta(req: ConsultaRequest):
    q = QUERIES.get(req.tipo_consulta)
    if q is None:
        raise HTTPException(status_code=400, detail="Tipo de consulta inválido")

    missing = [p for p in q["params"] if p not in req.params]
    if missing:
        raise HTTPException(status_code=400, detail=f"Parámetros faltantes: {missing}")

    # ── Neo4j ────────────────────────────────────────────────────────────
    try:
        neo4j_rows, neo4j_ms = run_neo4j(q["neo4j"], req.params)
        neo4j_rows = _normalize_rows(neo4j_rows)
        neo4j_error = None
    except Exception as e:
        neo4j_rows, neo4j_ms, neo4j_error = [], 0, str(e)

    # ── MySQL ────────────────────────────────────────────────────────────
    try:
        mysql_params = tuple(req.params[k] for k in q["mysql_param_order"])
        mysql_rows, mysql_ms = run_mysql(q["mysql"], mysql_params)
        mysql_rows = _normalize_rows(mysql_rows)
        mysql_error = None
    except Exception as e:
        mysql_rows, mysql_ms, mysql_error = [], 0, str(e)

    consistentes = _rows_equal(neo4j_rows, mysql_rows) if not neo4j_error and not mysql_error else False

    entry = {
        "id": len(_history) + 1,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "consulta_nombre": q["name"],
        "tipo_consulta": req.tipo_consulta,
        "params": req.params,
        "neo4j_ms": neo4j_ms,
        "mysql_ms": mysql_ms,
        "consistentes": consistentes,
        "neo4j_resultados": neo4j_rows,
        "mysql_resultados": mysql_rows,
    }
    _history.append(entry)

    return {
        "neo4j": {
            "resultados": neo4j_rows,
            "tiempo_ms": neo4j_ms,
            "query": q["neo4j"].strip(),
            "error": neo4j_error,
        },
        "mysql": {
            "resultados": mysql_rows,
            "tiempo_ms": mysql_ms,
            "query": q["mysql"].strip(),
            "error": mysql_error,
        },
        "consistentes": consistentes,
        "consulta_nombre": q["name"],
    }


@router.get("/historial")
def historial():
    return {"historial": list(reversed(_history))}


@router.get("/inversores")
def listar_inversores():
    from database.neo4j_client import neo4j_driver
    with neo4j_driver.session() as session:
        result = session.run("MATCH (i:Inversor) WHERE i.id STARTS WITH 'CASO' OR i.id = 'LF0010' RETURN i.id AS id, i.nombre AS nombre, i.estado_kyc AS estado_kyc ORDER BY i.nombre")
        return {"inversores": [dict(r) for r in result]}


@router.get("/wallets")
def listar_wallets():
    from database.neo4j_client import neo4j_driver
    with neo4j_driver.session() as session:
        result = session.run("MATCH (w:Wallet) WHERE w.id STARTS WITH 'CASO' OR w.id = 'LW_F0010' RETURN w.id AS id, w.direccion AS direccion, w.red AS red, w.estado AS estado ORDER BY w.id")
        return {"wallets": [dict(r) for r in result]}


@router.get("/entidades")
def listar_entidades():
    from database.neo4j_client import neo4j_driver
    with neo4j_driver.session() as session:
        result = session.run("MATCH (e:EntidadLegal) RETURN e.id AS id, e.nombre AS nombre, e.tipo AS tipo ORDER BY e.nombre")
        return {"entidades": [dict(r) for r in result]}


@router.get("/consultas/info")
def info_consultas():
    return {
        str(k): {
            "name": v["name"],
            "description": v["description"],
            "params": v["params"],
        }
        for k, v in QUERIES.items()
    }
