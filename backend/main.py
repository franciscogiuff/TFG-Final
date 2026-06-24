from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os

from database.neo4j_client import neo4j_driver, run_neo4j
from database.mysql_client import close_pool, mysql_pool, run_mysql
from database.queries import QUERIES
from routers import consultas

# Warm-up params: se corre cada query con cada set de params para cubrir
# tanto los casos CASO (usados en el frontend) como los inversores large.
_WARMUP_PARAM_SETS = [
    {"inversor_id": "CASO_A_INV_00",      "wallet_id": "CASO_A_WAL_00"},
    {"inversor_id": "CASO_A_INV_FACHADA", "wallet_id": "CASO_A_WAL_LIMPIA"},
    {"inversor_id": "LF0010",             "wallet_id": "LW_F0010"},
]


def _warmup():
    """
    Run each query once against both databases at startup so that
    Neo4j compiles its Cypher plans and loads the relevant page-cache
    entries before any user-triggered benchmark measurement.
    Results are discarded; timings are printed for reference.
    """
    print("[warmup] Calentando planes de query en Neo4j y MySQL...", flush=True)
    for qid, q in QUERIES.items():
        for warmup_params in _WARMUP_PARAM_SETS:
            params = {p: warmup_params[p] for p in q["params"] if p in warmup_params}
            if len(params) < len(q["params"]):
                continue  # este set no cubre todos los params requeridos

            try:
                _, neo4j_ms = run_neo4j(q["neo4j"], params)
            except Exception as e:
                neo4j_ms = f"ERR({e})"

            try:
                mysql_p = tuple(params[k] for k in q["mysql_param_order"])
                _, mysql_ms = run_mysql(q["mysql"], mysql_p)
            except Exception as e:
                mysql_ms = f"ERR({e})"

            inv = params.get("inversor_id") or params.get("wallet_id") or "global"
            print(f"[warmup] Q{qid} ({inv}) — neo4j: {neo4j_ms} ms  mysql: {mysql_ms} ms", flush=True)
    print("[warmup] Listo. Benchmark operativo.", flush=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    _warmup()
    yield
    neo4j_driver.close()
    close_pool()


app = FastAPI(title="Compliance POC — Neo4j vs MySQL", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:3000"), "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(consultas.router, prefix="/api")


@app.get("/api/health")
def health():
    neo4j_ok = False
    mysql_ok = False

    try:
        with neo4j_driver.session() as session:
            session.run("RETURN 1")
        neo4j_ok = True
    except Exception as e:
        neo4j_ok = str(e)

    try:
        conn = mysql_pool.get_connection()
        conn.close()
        mysql_ok = True
    except Exception as e:
        mysql_ok = str(e)

    return {"neo4j": neo4j_ok, "mysql": mysql_ok}
