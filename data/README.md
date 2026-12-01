# Datos del proyecto

Esta carpeta reúne las fuentes, documentos, imágenes, esquemas, base local,
respaldos y reportes. Los importadores y la API resuelven sus ubicaciones mediante
`api/app/data_paths.py`, sin depender del directorio desde el que se ejecutan.

| Carpeta | Contenido |
|---|---|
| `sources/` | JSON y CSV originales de concejales, noticias, sesiones y ordenanzas. |
| `public/` | PDFs, fotos de concejales y archivos estáticos distribuidos por Vite. |
| `schemas/` | Esquemas oficiales Popolo, manifest de integridad y extensiones locales. |
| `database/` | Base SQLite de trabajo: `legislative_standard.db`. |
| `backups/` | Respaldos SQLite previos a importaciones, limpiezas y traslados. |
| `reports/` | Resultado reproducible de la auditoría Popolo. |
| `static/uploads/` | Archivos cargados desde la API. |

## Uso

Los comandos de importación siguen ejecutándose desde `api/`:

```bash
python -m app.database.import_concejales
python -m app.database.import_session_news
python -m app.database.import_ordinances_2026
python -m app.database.import_session_orders_2026
python -m app.database.audit_popolo
```

La auditoría escribe por defecto `data/reports/popolo-audit.json` y no modifica la
base. `DATABASE_URL` puede configurar otra base; su valor predeterminado apunta a
esta carpeta mediante una ruta absoluta calculada desde el repositorio. El `.env`
local fue actualizado al trasladar la base existente. Las bases y sus respaldos
no se versionan en Git.

Vite publica únicamente `data/public/`; los archivos subidos siguen disponibles
por la API en `/static/uploads/...`. Las fuentes, la base y los respaldos no se
exponen como archivos públicos. Los enlaces existentes a fotos y PDFs se conservan.
Los archivos generados por el build en `front/dist/` son copias de distribución.

El traslado conserva los bytes de las fuentes, sus hashes, los IDs y las URLs de
los registros. Algunos metadatos históricos mencionan la antigua ubicación de un
archivo; se mantienen como procedencia de la importación original. Los paths
usados por el código y la documentación apuntan a esta carpeta.

Más información: [fuentes](sources/README.md), [ordenanzas](sources/ORDENANZAS.md)
y [perfil Popolo](schemas/popolo/README.md).
