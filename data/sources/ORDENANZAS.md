# Ordenanzas publicadas de 2026

Fuente consultada el 12 de octubre de 2026:
[archivo institucional de ordenanzas](https://www.concejodeliberantelibres.gob.ar/ordenanzas.html)
y su carpeta pública de Google Drive. El índice devolvió 23 PDF, correspondientes
a 22 ordenanzas distintas, numeradas del 1681 al 1702. La ordenanza 1684 tiene
dos copias; se conserva un único registro con ambos documentos.

Los documentos originales se conservan sin modificación en
`data/public/ordenanzas/2026/`. El catálogo `ordinances_2026.json` registra
identificadores, fechas del encabezado, títulos y resúmenes propios, enlaces
originales, rutas locales y hashes SHA-256. Los PDF son escaneos: se revisaron con
OCR en español y se comprobó visualmente la numeración ambigua y el duplicado.
El texto de la aplicación es un resumen de consulta; el PDF contiene la norma
completa y sus anexos. Las fechas corresponden a los documentos, no a las fechas
de escaneo ni necesariamente a la noticia de sesión.

No se deducen autores individuales, promulgaciones ni votos nominales. El estado
se registra como aprobado por el Concejo, sin afirmar vigencia o promulgación.
Para la 1693/26 se conserva el veto informado por la noticia del 29 de julio de
2026, incluida como fuente adicional.

## Importación y reemplazo

Desde `api/`, sobre SQLite en desarrollo:

```bash
.venv/bin/python -m app.database.import_ordinances_2026
```

El comando valida todos los PDF antes de cambiar datos, crea un respaldo local
en `data/backups/` y realiza la sustitución en una transacción:

- Inserta o actualiza los 22 registros `official-ordinance-2026-*`.
- Elimina las mociones `demo-motion-*` que tienen identificadores `DEMO-*`.
- Retira sus dictámenes, etapas, votaciones nominales y conteos simulados.
- Conserva notas ciudadanas, documentos generados, comunicaciones y puntos de
  agenda; elimina únicamente sus referencias a las mociones retiradas.
- Conserva perfiles, organizaciones, sesiones, asistencia y actas.

La carga puede repetirse sin duplicar ordenanzas. El seeder demo no vuelve a
generar las mociones ficticias cuando ya existe este catálogo oficial.
La carpeta de respaldo contiene datos locales de la aplicación; no es pública
y sus archivos `.db` están excluidos del control de versiones.

## Verificación

```bash
.venv/bin/python -m pytest tests/test_import_ordinances_2026.py -q
```

La prueba comprueba sustitución, unicidad, conservación de relaciones externas,
ausencia de claves foráneas rotas e idempotencia. `/ordenanzas` enlaza cada ficha
y sus PDF locales; las fichas incluyen también la fuente original.
