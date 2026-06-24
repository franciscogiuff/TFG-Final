import os
from neo4j import GraphDatabase

neo4j_driver = GraphDatabase.driver(
    os.getenv("NEO4J_URI", "bolt://localhost:7687"),
    auth=(
        os.getenv("NEO4J_USER", "neo4j"),
        os.getenv("NEO4J_PASSWORD", "compliance123"),
    ),
)


def run_neo4j(cypher: str, params: dict) -> tuple[list[dict], float]:
    """Returns (rows, elapsed_ms). Time covers only query execution."""
    import time

    with neo4j_driver.session() as session:
        start = time.perf_counter()
        result = session.run(cypher, params)
        rows = [dict(r) for r in result]
        elapsed_ms = (time.perf_counter() - start) * 1000

    return rows, round(elapsed_ms, 3)
