# Data sintética

## Build completo (recomendado)

`build_synthetic_data.py` genera `synthetic_data.json` con:

- grafo del `generate_data.py` (base);
- `jurisdicciones` sustituidas por **el catálogo entero** de [jurisdicciones_completas.json](jurisdicciones_completas.json) (no se añaden juris sueltas tipo J11–J19 de los viejos scripts);
- capa `extend_data` (PEP, servicios, relaciones, TR101–103);
- capa `extend_casos` (casos A/B) con **ids de jurisdicción** alineados a ese catálogo (p. ej. BVI = `J240`).

Listados masivos **no** se incrustan en el JSON: [personas.json](personas.json) y [empresas.json](empresas.json) se leen en el **seed** de MySQL y Neo4j (límites vía `BULK_PERSONAS_MAX` / `BULK_EMPRESAS_MAX` en `.env`).

## Generador base

**Archivo:** [generate_data.py](generate_data.py)

**Dependencias:** solo la biblioteca estándar de Python: `json`, `random`, `datetime` (incl. `timedelta`) y `pathlib` para la ruta de salida. La semilla `random.seed(42)` hace el resultado reproducible. Las direcciones tipo wallet se generan con hex fijo (sin Faker u otras librerías).

**Salida:** [synthetic_data.json](synthetic_data.json), siempre en el directorio `data/` respecto a este repositorio (independientemente del directorio de trabajo actual).

**Contenido a alto nivel:** jurisdicciones, listas de sanciones, tokens, 50 inversores (nombres fijos + muestreo de KYC/riesgo), 30 entidades legales, 80 wallets, 100 transacciones, relaciones en grafo (`controla`, cadenas explícitas de `es_subsidiaria_de` para pruebas de profundidad, sanciones, flujos de transacción, etc.) y un bloque `meta` con IDs sancionados e indicaciones de cadenas de subsidiarias.

## Orquestación (Docker)

En `docker compose up`, el servicio **seed** (imagen del backend) ejecuta en orden: `data/build_synthetic_data.py` y `seed/run_all.py` (MySQL + Neo4j + carga masiva desde `personas.json` / `empresas.json` según `.env`). El **backend** arranca solo cuando el seed termina con éxito.

`make seed` vuelve a ejecutar solo el contenedor de seed (con las BDs ya levantadas). `make build-json` genera el JSON en local sin Docker.

## Módulos de extensión (importados por el build)

[extend_data.py](../scripts/extend_data.py) y [extend_casos.py](../scripts/extend_casos.py) definen `apply_extend_data` y `apply_extend_casos`; el ensamblado lo hace [build_synthetic_data.py](build_synthetic_data.py) (jurisdicciones vienen solo de `jurisdicciones_completas.json`, sin duplicar filas de juris de los guiones antiguos).

## Diagrama

```mermaid
flowchart LR
  build["build_synthetic_data.py"]
  json_file["synthetic_data.json"]
  bulk["personas/empresas.json"]
  seed_mysql["seed_mysql + bulk_data"]
  seed_neo4j["seed_neo4j + bulk_data"]
  build --> json_file
  json_file --> seed_mysql
  json_file --> seed_neo4j
  bulk --> seed_mysql
  bulk --> seed_neo4j
```
