# Datos del Concejo Deliberante de Paso de los Libres

Desde el 30/10/2026, `python -m app.database.seed_demo` carga únicamente información
pública. Los escenarios simulados descritos más abajo se conservan como fixtures
de tests y no se agregan desde ese comando. `seed_admin` crea solo el administrador.
Para retirar una carga anterior de ejemplos, ejecutar
`python -m app.database.remove_demo`; genera un respaldo antes de limpiar.
Se conservan los concejales, instituciones, noticias, ordenanzas y órdenes reales,
incluidos sus IDs y rutas históricos. Tras la limpieza no hay actas, asistencias,
votos, notas, plantillas o discursos ficticios visibles en la aplicación.

Información consultada el **9 de octubre de 2026**. Esta carga permite recorrer
la aplicación local y no reemplaza los registros oficiales del Concejo.

Los datos de los 13 concejales están reunidos en [concejales_2026.json](concejales_2026.json): nombres, profesiones, cargos, fotos originales y locales, afiliaciones políticas, comisiones y períodos. Conserva la procedencia institucional, los datos aportados por el usuario y la fuente provincial de los mandatos. Los dos títulos sin confirmar se representan con `profession: null`.

## Carga

Desde `api/`, con las dependencias y `.env` configurados:

```bash
.venv/bin/python -m app.database.seed_admin
.venv/bin/python -m app.database.seed_demo
.venv/bin/python -m app.database.import_session_news
.venv/bin/python -m app.database.import_ordinances_2026
```

Requiere `ENVIRONMENT=development` y SQLite. La carga utiliza una sola transacción,
no descarga datos al ejecutarse y usa IDs con prefijo `demo-`. Puede repetirse:
solo agrega los IDs faltantes y conserva las ediciones de registros ya existentes.
No elimina registros ni cambia usuarios. Los usuarios de prueba se crean con
el comando separado `seed_admin`, documentado en el README de la API.

El último comando sustituye las mociones DEMO por las ordenanzas publicadas de
2026, con respaldo previo. Consultar el [alcance del reemplazo y los PDF](ORDENANZAS.md).

## Actualización de concejales

Editar únicamente [concejales_2026.json](concejales_2026.json) y ejecutar desde `api/`:

```bash
.venv/bin/python -m app.database.import_concejales
```

El importador único actualiza perfiles, fotos, cargos, afiliaciones, comisiones y períodos. Valida los 13 registros y sus PNG antes de modificar la base. Mantiene los IDs y slugs existentes, contactos, fechas exactas verificadas y membresías manuales. Retira las afiliaciones gestionadas por esta carga que ya no figuren en el JSON y las asignaciones de comisión que se quiten. No cambia sesiones, ordenanzas ni usuarios.

`seed_demo` utiliza este mismo importador para agregar únicamente registros faltantes, sin reemplazar las ediciones existentes. La actualización explícita es idempotente y funciona sin conexión. Los antiguos importadores de fotos y períodos, el CSV y el JSON separado de mandatos fueron reemplazados.

La identificación política distingue partido, bloque, alianza e identificación adicional. Se conserva el matiz de Vischi «identificado también con ECO». El prefijo refleja la profesión y el resumen contiene solo el cargo. Las comisiones se muestran en su propia sección.

Los períodos 2023–2027 y 2025–2029 provienen de [Munired, Gobierno de Corrientes](https://munired.mcypcorrientes.gob.ar/municipios-de-corrientes/paso-de-los-libres), consultado el 12/10/2026. Se registran como fuente `official_council_term` en la membresía del Concejo y el sitio muestra solamente el período. La fuente publica años; no se fabrican días ni meses. El período de la banca no equivale al de presidencia o vicepresidencia.

## Información pública

La carga `import_session_news` incorpora **46 noticias de sesiones de 2024, 2025
y 2026**, consultadas el 12 de octubre de 2026, a partir del
[blog institucional](https://www.concejodeliberantelibres.gob.ar/blog.html).
Actualiza las 22 sesiones de 2026 existentes y agrega 24 sesiones anteriores,
incluida una preparatoria y la primera reunión del Concejo de la Juventud.
El archivo [session_news.json](session_news.json) guarda resúmenes propios,
244 temas, fechas, tipos de sesión y fuentes, sin reproducir íntegramente las noticias.
Las fichas de `/sesiones` muestran los temas y un enlace a cada publicación.

Se conserva la fecha de publicación como referencia cuando no se detalla otra.
La preparatoria publicada el 12 de diciembre de 2024 se fecha el 10 de diciembre,
corroborado por la noticia posterior del día 20. La cuarta ordinaria publicada
el 23 de abril de 2024 indica que ocurrió el día anterior y se fecha el 22.
Estas diferencias se explican en las fichas. No se reconstruyen sesiones sin
noticia propia a partir de menciones a actas anteriores.

El quórum queda como **No informado** cuando no hay confirmación suficiente.
Solo se cargan cantidades de presentes expresamente indicadas en las noticias.
Las noticias no se convierten en actas oficiales ni votos nominales. Los datos
operativos simulados que ya estaban vinculados a las sesiones de 2026 se
conservan, con una aclaración visible en las fichas. Para las sesiones agregadas
no se fabrican actas, asistencias, votos ni discursos. La sesión futura de práctica
permanece identificada como `[DEMO]`.

El importador se puede repetir sin duplicar sesiones y preserva los slugs,
grabaciones, transmisiones y relaciones existentes. Funciona sin conexión;
utiliza el archivo JSON preparado a partir de las fuentes consultadas.

- Los nombres, cargos e imágenes de los 13 ediles de la página de
  [concejales](https://www.concejodeliberantelibres.gob.ar/concejales).
- Fechas y títulos de 22 sesiones publicadas entre el 1 de abril y el 23 de
  septiembre de 2026, con resúmenes propios de sus temas.
- 31 proyectos representados mediante resúmenes, con enlaces a las noticias
  que documentan su tratamiento. Los estados reflejan esas noticias, no una
  certificación de su situación actual. Por ejemplo, el banco de medicamentos
  registra la aprobación de junio y el veto comunicado en julio; el leasing
  incluye lecturas en julio y agosto; la reforma municipal llega a primera lectura.

Fuentes principales: [sitio institucional](https://www.concejodeliberantelibres.gob.ar/),
[noticias](https://www.concejodeliberantelibres.gob.ar/blog) y las noticias individuales.
Cada sesión y proyecto incluye en `sources` el recurso público
`https://www.concejodeliberantelibres.gob.ar/blog/data/FECHA.json` que utiliza el sitio
para mostrar la noticia. Las fechas, fuentes y resúmenes están versionados en
[concejo_2026.json](concejo_2026.json).

No se completan sesiones ausentes del material consultado: la numeración publicada
salta de XXI a XXIV. Tampoco se inventan correos, DNI, género, fechas de nacimiento,
afiliaciones partidarias ni autorías de proyectos.

## Escenarios simulados

Los códigos `DEMO-2026-*` no son números oficiales de ordenanzas o expedientes.
Los proyectos son resúmenes, no textos normativos. Su tipificación en los enums de
la aplicación, exigencias de mayoría y asignaciones a comisiones son adaptaciones
operativas cuando las noticias no ofrecen el detalle necesario.

Son ejemplos: quórum operativo, 286 asistencias,
votos nominales, conteos, dictámenes, etapas operativas, orden del día, actas sin
firmas y narración de debate sin atribuir palabras a un concejal. Las 22 sesiones
históricas simulan 13 presentes y votos afirmativos para mantener consistencia;
esto no demuestra asistencia real ni el sentido del voto individual. Las actas,
asistencias y dictámenes llevan `[DEMO]`; votos y conteos tienen fuentes que
explican su carácter simulado. Las etapas se vinculan a esas votaciones demo.

Además se cargan:

- Una sesión ficticia programada para el 14 de octubre de 2026, sin acta ni asistencia.
- 11 notas ficticias, en diferentes estados, con historial cronológico y sin datos
  personales de ciudadanos reales. Seguimiento de ejemplo: `DEMO-2026-0009`.
- 3 comunicaciones: borrador, enviada y recibida.
- 5 plantillas que muestran `SIN VALIDEZ OFICIAL` al renderizarse.

Las 13 fotografías se descargaron de la página de
[concejales](https://www.concejodeliberantelibres.gob.ar/concejales.html) y se conservan
sin modificaciones en `data/public/demo/concejales/`. El listado y las fichas
muestran esas copias locales; funcionan sin acceso al sitio externo.

Las fotos se vinculan con el mismo comando `import_concejales`; no requieren otro importador. En el JSON, `image.url` conserva el origen y `image.local` indica el PNG servido por el frontend.

## Verificación

```bash
.venv/bin/python -m pytest tests/test_seed_demo.py tests/test_import_concejales.py -q
.venv/bin/python -m pytest tests/test_import_session_news.py -q
```

Se comprueban conservación de datos al repetir la carga, fuentes y etiquetas,
integridad referencial, consistencia entre votos, conteos y asistencia, lecturas
legislativas, cronología de notas y resolución de variables de las plantillas.

