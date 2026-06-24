"""
All 5 compliance queries, each expressed in both Cypher (Neo4j) and SQL (MySQL).
Each query entry:
  name         — display name
  description  — what it checks
  params       — list of parameter names the caller must supply
  neo4j        — Cypher string (uses $param_name notation)
  mysql        — SQL string (uses %s positional notation; order matches neo4j_param_order)
  neo4j_param_order — maps positional %s to param names
"""

QUERIES: dict[int, dict] = {

    # ──────────────────────────────────────────────────────────────────────
    1: {
        "name": "Sanciones directas del inversor",
        "description": "¿El inversor aparece directamente en alguna lista de sanciones?",
        "params": ["inversor_id"],
        "neo4j": """
MATCH (i:Inversor {id: $inversor_id})-[r:APARECE_EN]->(l:ListaSanciones)
RETURN i.nombre AS inversor, l.nombre AS lista,
       l.fecha_actualizacion AS fecha_actualizacion, r.motivo AS motivo
""",
        "mysql": """
SELECT i.nombre AS inversor,
       ls.nombre AS lista,
       ls.fecha_actualizacion,
       isa.motivo
FROM inversores i
JOIN inversor_sanciones isa ON i.id = isa.inversor_id
JOIN listas_sanciones ls    ON isa.lista_id = ls.id
WHERE i.id = %s
""",
        "mysql_param_order": ["inversor_id"],
    },

    # ──────────────────────────────────────────────────────────────────────
    2: {
        "name": "Sanciones indirectas (entidades controladas)",
        "description": "¿El inversor controla alguna entidad que figure en una lista de sanciones?",
        "params": ["inversor_id"],
        "neo4j": """
MATCH (i:Inversor {id: $inversor_id})-[:CONTROLA]->(e:EntidadLegal)-[:ENTIDAD_APARECE_EN]->(l:ListaSanciones)
RETURN i.nombre AS inversor, e.nombre AS entidad,
       l.nombre AS lista, e.jurisdiccion_id AS jurisdiccion
""",
        "mysql": """
SELECT i.nombre AS inversor,
       el.nombre AS entidad,
       ls.nombre AS lista,
       el.jurisdiccion_id AS jurisdiccion
FROM inversores i
JOIN inversor_entidades ie   ON i.id  = ie.inversor_id
JOIN entidades_legales el    ON ie.entidad_id = el.id
JOIN entidad_sanciones es    ON el.id = es.entidad_id
JOIN listas_sanciones ls     ON es.lista_id = ls.id
WHERE i.id = %s
""",
        "mysql_param_order": ["inversor_id"],
    },

    # ──────────────────────────────────────────────────────────────────────
    3: {
        "name": "Cadena de subsidiarias (hasta 4 niveles) ⭐",
        "description": (
            "¿Existe algún inversor sancionado como UBO real detrás del inversor registrado, "
            "subiendo hasta 4 niveles en la cadena corporativa?"
        ),
        "params": ["inversor_id"],
        "neo4j": """
MATCH path = (i:Inversor {id: $inversor_id})
             -[:CONTROLA|ES_BENEFICIARIO_DE]->
             (entidad:EntidadLegal)
             -[:ES_SUBSIDIARIA_DE*0..4]->
             (ancestro:EntidadLegal)
             <-[:CONTROLA]-
             (ubo:Inversor)
             -[:APARECE_EN]->(l:ListaSanciones)
WHERE ubo <> i
RETURN i.nombre          AS inversor,
       entidad.nombre    AS entidad_raiz,
       ancestro.nombre   AS entidad_ancestro,
       ubo.nombre        AS ubo_sancionado,
       l.nombre          AS lista,
       length(path) - 3  AS saltos
ORDER BY saltos
""",
        "mysql": """
WITH RECURSIVE cadena AS (
    SELECT el.id,
           el.nombre,
           1 AS nivel,
           el.id   AS raiz_id,
           el.nombre AS raiz_nombre
    FROM entidades_legales el
    JOIN inversor_entidades ie ON el.id = ie.entidad_id
    WHERE ie.inversor_id = %s

    UNION ALL

    SELECT el2.id,
           el2.nombre,
           c.nivel + 1,
           c.raiz_id,
           c.raiz_nombre
    FROM entidades_legales el2
    JOIN subsidiarias s ON s.entidad_padre_id = el2.id
    JOIN cadena c       ON s.entidad_hija_id  = c.id
    WHERE c.nivel < 5
)
SELECT inv.nombre        AS inversor,
       c.raiz_nombre     AS entidad_raiz,
       c.nombre          AS entidad_ancestro,
       ubo.nombre        AS ubo_sancionado,
       ls.nombre         AS lista,
       (c.nivel - 1)     AS saltos
FROM cadena c
JOIN inversor_entidades ie_ubo ON ie_ubo.entidad_id = c.id
JOIN inversores ubo            ON ubo.id = ie_ubo.inversor_id
JOIN inversor_sanciones isa    ON isa.inversor_id = ubo.id
JOIN listas_sanciones ls       ON ls.id = isa.lista_id
JOIN inversores inv            ON inv.id = %s
WHERE ubo.id != %s
ORDER BY saltos
""",
        "mysql_param_order": ["inversor_id", "inversor_id", "inversor_id"],
    },

    # ──────────────────────────────────────────────────────────────────────
    4: {
        "name": "Riesgo de wallet por transacciones",
        "description": "¿La wallet recibió fondos de una wallet vinculada a un inversor sancionado?",
        "params": ["wallet_id"],
        "neo4j": """
MATCH (w:Wallet {id: $wallet_id})<-[:RECIBIO_FONDOS_DE]-(t:Transaccion)
      <-[:REALIZO_TRANSACCION]-(origen:Wallet)
      <-[:POSEE_WALLET]-(i:Inversor)-[:APARECE_EN]->(l:ListaSanciones)
RETURN w.direccion   AS wallet_destino,
       origen.id     AS wallet_origen,
       i.nombre      AS inversor_sancionado,
       l.nombre      AS lista,
       t.monto       AS monto,
       t.fecha       AS fecha
""",
        "mysql": """
SELECT w.direccion           AS wallet_destino,
       origen.id             AS wallet_origen,
       i.nombre              AS inversor_sancionado,
       ls.nombre             AS lista,
       tr.monto              AS monto,
       tr.fecha              AS fecha
FROM wallets w
JOIN transaccion_destino td  ON w.id = td.wallet_id
JOIN transacciones tr        ON td.transaccion_id = tr.id
JOIN transaccion_origen  to2 ON tr.id = to2.transaccion_id
JOIN wallets origen          ON to2.wallet_id = origen.id
JOIN inversor_wallets iw     ON origen.id = iw.wallet_id
JOIN inversores i            ON iw.inversor_id = i.id
JOIN inversor_sanciones isa  ON i.id = isa.inversor_id
JOIN listas_sanciones ls     ON isa.lista_id = ls.id
WHERE w.id = %s
""",
        "mysql_param_order": ["wallet_id"],
    },

    # ──────────────────────────────────────────────────────────────────────
    5: {
        "name": "Validación completa de operación",
        "description": (
            "¿Puede el inversor operar? Verifica KYC + sanciones directas "
            "+ sanciones indirectas hasta 3 niveles de subsidiarias."
        ),
        "params": ["inversor_id"],
        "neo4j": """
MATCH (i:Inversor {id: $inversor_id})

// KYC status
WITH i, i.estado_kyc AS kyc_status, i.nivel_riesgo AS nivel_riesgo

// Direct sanctions
OPTIONAL MATCH (i)-[r1:APARECE_EN]->(l1:ListaSanciones)

// Indirect via controlled entities
OPTIONAL MATCH (i)-[:CONTROLA]->(e1:EntidadLegal)-[:ENTIDAD_APARECE_EN]->(l2:ListaSanciones)

// Deep chain (up to 5 levels)
OPTIONAL MATCH (i)-[:CONTROLA|ES_BENEFICIARIO_DE]->(raiz:EntidadLegal)
               <-[:ES_SUBSIDIARIA_DE*1..5]-(sub:EntidadLegal)
               -[:ENTIDAD_APARECE_EN]->(l3:ListaSanciones)

RETURN i.nombre                             AS inversor,
       kyc_status,
       nivel_riesgo,
       collect(DISTINCT l1.nombre)          AS sanciones_directas,
       collect(DISTINCT l2.nombre)          AS sanciones_via_entidades,
       collect(DISTINCT sub.nombre + ' (' + l3.nombre + ')') AS sanciones_cadena,
       CASE
         WHEN kyc_status <> 'verified' THEN 'BLOQUEADO_KYC'
         WHEN l1 IS NOT NULL            THEN 'BLOQUEADO_SANCION_DIRECTA'
         WHEN l2 IS NOT NULL            THEN 'BLOQUEADO_SANCION_INDIRECTA'
         WHEN l3 IS NOT NULL            THEN 'BLOQUEADO_SANCION_CADENA'
         ELSE 'APROBADO'
       END AS resultado
""",
        "mysql": """
SELECT
    i.nombre                                            AS inversor,
    i.estado_kyc                                        AS kyc_status,
    i.nivel_riesgo,
    GROUP_CONCAT(DISTINCT sd.lista_nombre SEPARATOR ', ') AS sanciones_directas,
    GROUP_CONCAT(DISTINCT si.lista_nombre SEPARATOR ', ') AS sanciones_via_entidades,
    GROUP_CONCAT(DISTINCT sc.entidad_sancionada SEPARATOR ', ') AS sanciones_cadena,
    CASE
      WHEN i.estado_kyc <> 'verified' THEN 'BLOQUEADO_KYC'
      WHEN sd.lista_nombre IS NOT NULL THEN 'BLOQUEADO_SANCION_DIRECTA'
      WHEN si.lista_nombre IS NOT NULL THEN 'BLOQUEADO_SANCION_INDIRECTA'
      WHEN sc.entidad_sancionada IS NOT NULL THEN 'BLOQUEADO_SANCION_CADENA'
      ELSE 'APROBADO'
    END AS resultado
FROM inversores i
LEFT JOIN (
    SELECT isa.inversor_id, ls.nombre AS lista_nombre
    FROM inversor_sanciones isa
    JOIN listas_sanciones ls ON isa.lista_id = ls.id
) sd ON i.id = sd.inversor_id
LEFT JOIN (
    SELECT ie.inversor_id, ls.nombre AS lista_nombre
    FROM inversor_entidades ie
    JOIN entidad_sanciones es ON ie.entidad_id = es.entidad_id
    JOIN listas_sanciones ls ON es.lista_id = ls.id
) si ON i.id = si.inversor_id
    LEFT JOIN (
    WITH RECURSIVE cadena3 AS (
        SELECT el.id, el.nombre, 1 AS nivel
        FROM entidades_legales el
        JOIN inversor_entidades ie ON el.id = ie.entidad_id
        WHERE ie.inversor_id = %s
        UNION ALL
        SELECT el2.id, el2.nombre, c.nivel + 1
        FROM entidades_legales el2
        JOIN subsidiarias s ON el2.id = s.entidad_hija_id
        JOIN cadena3 c ON s.entidad_padre_id = c.id
        WHERE c.nivel < 5
    )
    SELECT ie2.inversor_id,
           CONCAT(c3.nombre, ' (', ls.nombre, ')') AS entidad_sancionada
    FROM cadena3 c3
    JOIN entidad_sanciones es ON c3.id = es.entidad_id
    JOIN listas_sanciones ls ON es.lista_id = ls.id
    JOIN inversor_entidades ie2 ON ie2.inversor_id = %s
) sc ON i.id = sc.inversor_id
WHERE i.id = %s
GROUP BY i.id, i.nombre, i.estado_kyc, i.nivel_riesgo,
         sd.lista_nombre, si.lista_nombre, sc.entidad_sancionada,
         resultado
LIMIT 1
""",
        "mysql_param_order": ["inversor_id", "inversor_id", "inversor_id"],
    },

    # ──────────────────────────────────────────────────────────────────────
    6: {
        "name": "Auditoría global — todos los inversores expuestos a UBO sancionado ⭐⭐",
        "description": (
            "Sin filtro: detecta TODOS los inversores con exposición indirecta a un UBO sancionado "
            "a través de hasta 4 niveles de subsidiarias. Escanea el grafo completo."
        ),
        "params": [],
        "neo4j": """
MATCH (ubo:Inversor)-[:APARECE_EN]->(l:ListaSanciones)
MATCH (ubo)-[:CONTROLA]->(raiz:EntidadLegal)
MATCH (i:Inversor)-[:CONTROLA|ES_BENEFICIARIO_DE]->(hoja:EntidadLegal)
      -[:ES_SUBSIDIARIA_DE*1..4]->(raiz)
WHERE i <> ubo
RETURN i.id                  AS inversor_id,
       i.nombre               AS inversor,
       ubo.nombre             AS ubo_sancionado,
       l.nombre               AS lista,
       count(DISTINCT raiz)   AS cadenas_expuestas
ORDER BY cadenas_expuestas DESC
LIMIT 100
""",
        "mysql": """
WITH RECURSIVE cadena AS (
    SELECT el.id          AS id,
           ie.inversor_id AS fachada_id,
           1              AS nivel
    FROM entidades_legales el
    JOIN inversor_entidades ie ON el.id = ie.entidad_id

    UNION ALL

    SELECT padre.id,
           c.fachada_id,
           c.nivel + 1
    FROM entidades_legales padre
    JOIN subsidiarias s ON s.entidad_padre_id = padre.id
    JOIN cadena       c ON s.entidad_hija_id  = c.id
    WHERE c.nivel < 5
)
SELECT
    inv.id               AS inversor_id,
    inv.nombre           AS inversor,
    ubo.nombre           AS ubo_sancionado,
    ls.nombre            AS lista,
    COUNT(DISTINCT c.id) AS cadenas_expuestas
FROM cadena c
JOIN inversor_entidades ie_ubo ON ie_ubo.entidad_id = c.id
JOIN inversores         ubo    ON ubo.id = ie_ubo.inversor_id
JOIN inversor_sanciones isa    ON isa.inversor_id   = ubo.id
JOIN listas_sanciones   ls     ON ls.id             = isa.lista_id
JOIN inversores         inv    ON inv.id             = c.fachada_id
WHERE ubo.id != c.fachada_id
GROUP BY inv.id, inv.nombre, ubo.nombre, ls.nombre
ORDER BY cadenas_expuestas DESC
LIMIT 100
""",
        "mysql_param_order": [],
    },

    # ──────────────────────────────────────────────────────────────────────
    7: {
        "name": "Árbol de personas en cadena corporativa ⭐⭐",
        "description": (
            "Para el inversor dado, recorre toda la cadena de subsidiarias y, "
            "en CADA entidad, despliega TODAS las personas involucradas (socios, "
            "accionistas) verificando si alguna tiene sanciones. "
            "Modela la revisión real de compliance: no solo el UBO sino todos los partícipes."
        ),
        "params": ["inversor_id"],
        "neo4j": """
MATCH (i:Inversor {id: $inversor_id})-[:CONTROLA|ES_BENEFICIARIO_DE]->(entidad:EntidadLegal)
      -[:ES_SUBSIDIARIA_DE*0..4]->(ancestro:EntidadLegal)
MATCH (persona:Inversor)-[:CONTROLA|ES_BENEFICIARIO_DE]->(ancestro)
OPTIONAL MATCH (persona)-[:APARECE_EN]->(l:ListaSanciones)
RETURN DISTINCT
    ancestro.nombre   AS entidad_en_cadena,
    persona.id        AS persona_id,
    persona.nombre    AS persona,
    l.nombre          AS sancion
ORDER BY entidad_en_cadena, persona.nombre
""",
        "mysql": """
WITH RECURSIVE cadena AS (
    SELECT el.id, el.nombre, 1 AS nivel
    FROM entidades_legales el
    JOIN inversor_entidades ie ON el.id = ie.entidad_id
    WHERE ie.inversor_id = %s

    UNION ALL

    SELECT el2.id, el2.nombre, c.nivel + 1
    FROM entidades_legales el2
    JOIN subsidiarias s ON s.entidad_padre_id = el2.id
    JOIN cadena       c ON s.entidad_hija_id  = c.id
    WHERE c.nivel < 5
)
SELECT DISTINCT
    c.nombre                 AS entidad_en_cadena,
    p.id                     AS persona_id,
    p.nombre                 AS persona,
    ls.nombre                AS sancion
FROM cadena c
JOIN inversor_entidades ie_all ON ie_all.entidad_id  = c.id
JOIN inversores         p      ON p.id               = ie_all.inversor_id
LEFT JOIN inversor_sanciones isa ON isa.inversor_id  = p.id
LEFT JOIN listas_sanciones   ls  ON ls.id            = isa.lista_id
ORDER BY entidad_en_cadena, persona
""",
        "mysql_param_order": ["inversor_id"],
    },

    # ──────────────────────────────────────────────────────────────────────
    8: {
        "name": "Auditoría global — inversores expuestos a entidades sancionadas ⭐⭐",
        "description": (
            "Sin filtro: detecta TODOS los inversores cuyo subárbol corporativo "
            "(hasta 4 niveles de subsidiarias) contiene alguna entidad en lista de sanciones. "
            "Escanea el grafo completo partiendo de las ~50k entidades sancionadas."
        ),
        "params": [],
        "neo4j": """
MATCH (i:Inversor)-[:CONTROLA|ES_BENEFICIARIO_DE]->(raiz:EntidadLegal)
MATCH (sancionada:EntidadLegal)-[:ES_SUBSIDIARIA_DE*0..4]->(raiz)
MATCH (sancionada)-[:ENTIDAD_APARECE_EN]->(l:ListaSanciones)
RETURN i.id                              AS inversor_id,
       i.nombre                          AS inversor,
       count(DISTINCT sancionada)        AS entidades_expuestas,
       collect(DISTINCT l.nombre)[0..4] AS listas
ORDER BY entidades_expuestas DESC
LIMIT 100
""",
        "mysql": """
WITH RECURSIVE descendientes AS (
    SELECT ie.inversor_id,
           ie.entidad_id AS current_id,
           0             AS nivel
    FROM inversor_entidades ie

    UNION ALL

    SELECT d.inversor_id,
           s.entidad_hija_id AS current_id,
           d.nivel + 1
    FROM descendientes d
    JOIN subsidiarias s ON s.entidad_padre_id = d.current_id
    WHERE d.nivel < 4
)
SELECT i.id         AS inversor_id,
       i.nombre     AS inversor,
       COUNT(DISTINCT es.entidad_id)                    AS entidades_expuestas,
       GROUP_CONCAT(DISTINCT ls.nombre SEPARATOR ', ')  AS listas
FROM descendientes d
JOIN entidad_sanciones es ON es.entidad_id = d.current_id
JOIN listas_sanciones   ls ON ls.id        = es.lista_id
JOIN inversores         i  ON i.id         = d.inversor_id
GROUP BY i.id, i.nombre
ORDER BY entidades_expuestas DESC
LIMIT 100
""",
        "mysql_param_order": [],
    },
}
