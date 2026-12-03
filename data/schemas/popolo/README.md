# Perfil de intercambio Popolo

Esquemas oficiales descargados del [repositorio Popolo](https://github.com/popolo-project/popolo-spec),
revisión `f4b5fb78c035e0eddb11c868e1cfe5945ae09caf`, el 30/10/2026.
`manifest.json` conserva las URLs canónicas y los SHA-256. No se modificaron los
esquemas originales. Sus referencias se resuelven localmente: validar no descarga
recursos de Internet. Se usa JSON Schema Draft 3, la versión declarada por Popolo,
con comprobación explícita de formatos URI y fecha/hora.

## Alcance de conformidad

Los objetos de `results` en `GET /api/v1/feeds/popolo/{entity}` se validan contra
su esquema oficial antes de responder. El envoltorio `meta/results` es propio de
esta API. La API operativa usada por la interfaz y las exportaciones CSV/JSON de
`/export` son vistas locales, no se presentan como serializaciones Popolo.

Colecciones: `people`, `organizations`, `areas`, `posts`, `memberships`, `events`,
`motions`, `vote-events`, `votes`, `counts` y `speeches`. Los IDs se conservan;
Popolo admite IDs de tipo cadena y no exige que sean URLs. Los prefijos históricos
`demo-` no convierten un registro documental en un ejemplo.

La auditoría también comprueba las referencias entre entidades, las asociaciones
de cada bloque a su sesión, la conservación de todos los bloques y las fechas de
calendario. Los feeds rechazan con HTTP 422 los registros que no se puedan
serializar conforme al perfil.

## Adaptaciones sin pérdida de información

- Fotografías: los paths locales se convierten a URLs absolutas usando
  `FRONTEND_URL`. Configurar esa variable con el dominio real al publicar.
- Marcas técnicas `created_at/updated_at`: los timestamps generados en UTC se
  serializan con offset explícito; SQLite los almacenaba sin información de zona.
- `Post.other_label` y `Person.pronouns`: se exportan como arrays; una cadena local
  se conserva como un elemento y la etiqueta alternativa desconocida se omite.
- `Event.attendees`: se exportan objetos Person referenciados por `id`.
- `Speech.speaker_id`: se publica como `creator_id`, el término de Popolo.
- `VoteEvent.counts`: se exporta un array de objetos `{option, value}`.
- Cada fuente de los órdenes tiene `url: urn:sha256:...`, que identifica el JSON
  original por su contenido. Es una URI de procedencia, no una descarga HTTP.
- Las fechas parciales se admiten sin completar días o meses. Las fechas de solo
  día o año que no caben en campos oficiales de formato `date-time` se conservan
  en `extensions.legislative.date_values`. No se inventan hora ni zona horaria.
- Las 22 ordenanzas tienen resúmenes editoriales. No se exportan como `Motion.text`
  porque ese campo significa texto de la moción. La síntesis y la fecha del
  documento se conservan en `extensions.legislative.document_summary` y
  `document_date`; los PDFs siguen identificados en `sources`. Esa fecha no se
  afirma como fecha de presentación del proyecto.
- Los atributos locales sin equivalente, incluidos los estados de trámite,
  slugs, grabaciones y quórums, se conservan en `extensions.legislative`.

## Órdenes y otras extensiones

Popolo permite términos adicionales donde su vocabulario no alcanza. Los órdenes,
expedientes, despachos, fragmentos, estado de cotejo y procedencia de imágenes no
son clases Popolo. Se incluyen en
`Event.extensions.legislative.order_items`, con las tres categorías originales:
`session_order`, `agenda` y `unclassified`. No se convierten automáticamente en
mociones, votaciones o actas. Se validan con
[`legislative-extensions.json`](../legislative-extensions.json).

El esquema permite metadata adicional en los objetos `sources` y `links`; se
conservan las referencias a documentos, hashes y notas de procedencia. Los períodos
de banca informados por año siguen en las fuentes de las membresías: no se asumen
como fechas de ejercicio de la presidencia o vicepresidencia.

Las actas, asistencias, notas ciudadanas y demás funciones administrativas son
extensiones operativas. No se las denomina clases Popolo ni se las incluye en
colecciones estándar ficticias.

## Verificación reproducible

Desde `api/`:

```bash
python -m app.database.audit_popolo
python -m pytest tests/test_popolo_conformance.py tests/test_export_feeds.py -q
```

La auditoría es de lectura. `data/reports/popolo-audit.json` registra el resultado sobre la
base local. Conformidad de estructura y vocabulario no acredita exactitud de OCR,
exhaustividad documental, validez jurídica ni una certificación externa.
