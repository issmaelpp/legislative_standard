# Popolo Legislative Standard API

API REST que implementa la especificacion [Popolo Project](https://www.popoloproject.com/) para datos legislativos abiertos, construida con [FastAPI](https://fastapi.tiangolo.com/).

## Inicio Rapido

```bash
# 1. Crear entorno virtual
python -m venv .venv

# 2. Activar entorno
.venv\Scripts\activate    # Windows
source .venv/bin/activate  # Linux/macOS

# 3. Instalar dependencias
python -m pip install -r requirements.txt

# 4. Crear admin inicial (la DB se crea automaticamente en SQLite)
python -m app.database.seed_admin

# 5. (Opcional) Poblar con la información pública del Concejo
python -m app.database.seed_demo

# 6. Iniciar servidor
uvicorn app.main:app --reload
```

API: `http://localhost:8000`
Swagger: `http://localhost:8000/docs`
ReDoc: `http://localhost:8000/redoc`

El comando de carga incluye únicamente información pública del Concejo.
Los ejemplos operativos están reservados para los fixtures de tests.
Consultar [alcance y fuentes](../data/sources/README.md).
El comando requiere SQLite y `ENVIRONMENT=development`; agrega registros faltantes
sin borrar ni sobrescribir datos. El seeder anterior `app.database.seed` se conserva
como fixture de los tests existentes.

Para retirar ejemplos cargados anteriormente, ejecutar desde `api/`:

```bash
python -m app.database.remove_demo
```

La limpieza crea un respaldo en `data/backups/`, elimina registros simulados y
cuentas de prueba identificadas por su nombre y correo originales, conserva al
administrador y los registros documentales, y comprueba las claves foráneas.
No elimina datos reales por tener un ID histórico con prefijo `demo-`.
Retira también los quórums ficticios y las referencias a datos simulados.
Las pestañas de sesiones permanecen disponibles y muestran su estado vacío
cuando no hay registros reales. Los comandos `seed_admin` y `seed_demo` ya no
crean cuentas ni registros de ejemplo al ejecutarlos desde la línea de comandos.

### Órdenes de sesiones de 2026

Desde `api/`, ejecutar `python -m app.database.import_session_orders_2026`.
Requiere SQLite local, `ENVIRONMENT=development` y la institución del Concejo
ya cargada. Usa `ordenes_2026.json` y contrasta los 740 bloques con el CSV de
`data/sources/` antes de escribir. Crea un respaldo en `data/backups/` y carga 27 sesiones
(III a XXIX), conservando las fichas, noticias y relaciones existentes.

Los bloques se guardan en `session_order_item` y se consultan en
`GET /api/v1/events/{event_id}/order-items`. Se distinguen orden de sesión,
orden del día y bloques sin sección identificada; se preservan texto OCR,
fragmentos, expedientes, despachos, comisiones y referencias a imágenes.
No se deducen votaciones, aprobaciones ni asistencia a partir de un orden.
Las imágenes originales no están incluidas en estos archivos.

La importación se puede repetir sin duplicar registros. La VI sesión usa
2026-05-05 según los archivos; la fecha anterior (2026-05-06) se conserva como
discrepancia en sus fuentes. Las sesiones I y II no tienen órdenes en el conjunto.

## Credenciales

| Rol | Email | Password |
|-----|-------|----------|
| Administrador | `admin@legislative.org` | `Admin123!` |

## Endpoints

### Autenticacion y Usuarios

| Metodo | Endpoint | Descripcion | Auth |
|--------|----------|-------------|:---:|
| `POST` | `/api/v1/auth/register` | Registro | Publico |
| `POST` | `/api/v1/auth/login` | Login (cookies HttpOnly) | Publico |
| `POST` | `/api/v1/auth/refresh` | Renovar access token | Cookie |
| `POST` | `/api/v1/auth/logout` | Cerrar sesion | Cookie |
| `GET` | `/api/v1/auth/me` | Perfil del usuario actual | Cookie/Bearer |
| `POST` | `/api/v1/auth/forgot-password` | Solicitar reset de password | Publico |
| `POST` | `/api/v1/auth/reset-password` | Resetear password con token | Publico |
| `GET` | `/api/v1/users/` | Listar usuarios | Admin |
| `GET` | `/api/v1/users/{id}` | Ver usuario | Admin |
| `PUT` | `/api/v1/users/{id}` | Actualizar usuario | Admin |
| `DELETE` | `/api/v1/users/{id}` | Eliminar usuario | Admin |
| `POST` | `/api/v1/users/{id}/deactivate` | Desactivar usuario | Admin |

### OAuth

| Metodo | Endpoint | Descripcion |
|--------|----------|-------------|
| `GET` | `/api/v1/oauth/providers` | Listar proveedores OAuth habilitados |
| `GET` | `/api/v1/oauth/google` | Iniciar login con Google |
| `GET` | `/api/v1/oauth/google/callback` | Callback Google |
| `GET` | `/api/v1/oauth/facebook` | Iniciar login con Facebook |
| `GET` | `/api/v1/oauth/facebook/callback` | Callback Facebook |
| `GET` | `/api/v1/oauth/instagram` | Iniciar login con Instagram |
| `GET` | `/api/v1/oauth/instagram/callback` | Callback Instagram |

> **Nota:** Instagram esta deshabilitado por defecto (`OAUTH_INSTAGRAM_ENABLED=false` en `.env`). Requiere configurar las credenciales y activar el flag explicitamente. Google y Facebook se habilitan automaticamente al configurar sus `CLIENT_ID` y `CLIENT_SECRET`.

### Personas, Organizaciones, Areas, Cargos, Membresias

Todos los modelos Popolo con CRUD completo. Escritura requiere rol con permiso correspondiente. Lectura publica.

| Metodo | Endpoint | Auth (write) |
|--------|----------|:---:|
| `GET/POST/PUT/DELETE` | `/api/v1/people` | CREATE/UPDATE/DELETE |
| `GET/POST/PUT/DELETE` | `/api/v1/organizations` | CREATE/UPDATE/DELETE |
| `GET/POST/PUT/DELETE` | `/api/v1/areas` | CREATE/UPDATE/DELETE |
| `GET/POST/PUT/DELETE` | `/api/v1/posts` | CREATE/UPDATE/DELETE |
| `GET/POST/PUT/DELETE` | `/api/v1/memberships` | CREATE/UPDATE/DELETE |

### Votaciones, Eventos, Mociones y Extensiones Legislativas

| Metodo | Endpoint | Auth (write) |
|--------|----------|:---:|
| `GET/POST/PUT/DELETE` | `/api/v1/motions` | CREATE/UPDATE/DELETE |
| `GET/POST/PUT/DELETE` | `/api/v1/events` | CREATE/UPDATE/DELETE |
| `GET/POST/PUT/DELETE` | `/api/v1/vote-events` | CREATE/UPDATE/DELETE |
| `GET` | `/api/v1/vote-events/{id}/votes/` | Publico |
| `POST` | `/api/v1/vote-events/{id}/close` | UPDATE |
| `POST` | `/api/v1/vote-events/{id}/president-tiebreak` | UPDATE |
| `GET/POST/PUT/DELETE` | `/api/v1/speeches` | CREATE/UPDATE/DELETE |
| `GET/POST/PUT/DELETE` | `/api/v1/legislative-stages` | CREATE/UPDATE/DELETE |
| `GET/POST/PUT/DELETE` | `/api/v1/committee-reports` | CREATE/UPDATE/DELETE |
| `GET/POST/PUT/DELETE` | `/api/v1/agenda-items` | CREATE/UPDATE/DELETE |
| `GET/POST/PUT/DELETE` | `/api/v1/attendance` | CREATE/UPDATE/DELETE |
| `GET` | `/api/v1/attendance/notable-absences` | Staff |
| `GET/POST/PUT/DELETE` | `/api/v1/minutes` | CREATE/UPDATE/DELETE |
| `POST` | `/api/v1/minutes/{id}/sign` | UPDATE |
| `POST` | `/api/v1/minutes/{id}/countersign` | UPDATE |
| `GET` | `/api/v1/minutes/{id}/versions` | Staff |

### Notas Ciudadanas y Plantillas

| Metodo | Endpoint | Descripcion | Auth |
|--------|----------|-------------|:---:|
| `GET/POST` | `/api/v1/notas/` | Listar/crear notas | Staff (list), CREATE (write) |
| `GET/PUT/PATCH/DELETE` | `/api/v1/notas/{id}` | CRUD nota | Staff |
| `GET` | `/api/v1/notas/tracking/{n}` | Seguimiento publico | Publico |
| `GET/POST/PUT/DELETE` | `/api/v1/templates/` | CRUD plantillas | Staff |
| `POST` | `/api/v1/templates/{id}/render` | Renderizar con nota o mocion | Staff |
| `POST` | `/api/v1/templates/{id}/render-pdf` | Generar PDF | Staff |
| `GET` | `/api/v1/templates/generated-documents/` | Listar documentos generados | Staff |
| `GET` | `/api/v1/templates/generated-documents/{id}` | Ver documento generado | Staff |

### Datos Abiertos

Los objetos publicados en `/api/v1/feeds/popolo/{entity}` se validan contra los
esquemas oficiales Popolo, incluidos sus formatos y referencias anidadas.
Los órdenes de sesión y del día se conservan como extensiones de `Event`.
Consultar el [perfil de conformidad y sus límites](../data/schemas/popolo/README.md).
La API operativa y las exportaciones CSV/JSON son vistas locales distintas.

Para verificar toda la base sin modificarla:

```bash
python -m app.database.audit_popolo
```

| Metodo | Endpoint | Descripcion | Auth |
|--------|----------|-------------|:---:|
| `GET` | `/api/v1/export/{collection}?format=csv\|json` | Exportar coleccion (8 colecciones) | Publico |
| `GET` | `/api/v1/feeds/popolo/{entity}` | Feed Popolo (11 entidades, incluidos votos y conteos) | Publico |

### Comunicaciones al DEM

| Metodo | Endpoint | Descripcion | Auth |
|--------|----------|-------------|:---:|
| `GET/POST/PUT/DELETE` | `/api/v1/communications/` | CRUD comunicaciones | Staff |
| `POST` | `/api/v1/communications/{id}/mark-sent` | Marcar como enviada | UPDATE |
| `POST` | `/api/v1/communications/{id}/acknowledge` | Registrar acuse de recibo | UPDATE |
| `POST` | `/api/v1/communications/from-motion/{id}` | Crear desde mocion | CREATE |
| `POST` | `/api/v1/communications/from-note/{id}` | Crear desde nota | CREATE |

## Autenticacion

### Roles y Permisos

| Rol | Permisos |
|-----|----------|
| `administrador` | create, read, update, delete, manage_users |
| `legislador` | create, read, update |
| `editor` | create, read, update |
| `ciudadano` | read |

### Flujo de Auth

1. `POST /auth/login` setea cookies HttpOnly (`access_token` 30 min, `refresh_token` 7 dias)
2. Requests subsiguientes envian la cookie automaticamente (`withCredentials: true`)
3. Al expirar el access token, el interceptor llama `POST /auth/refresh` (cookie auto-enviado)
4. `POST /auth/logout` borra ambas cookies y revoca el refresh token

Mobile/native clients pueden usar Bearer token como fallback.

## Seguridad (OWASP Hardening)

- **[x] SECRET_KEY**: 64+ chars aleatorios, validator en `config.py` rechaza placeholders
- **[x] Security Headers**: HSTS, X-Content-Type-Options, X-Frame-Options, CSP, Referrer-Policy
- **[x] CSRF**: Middleware valida `X-Requested-With: XMLHttpRequest` en POST/PUT/DELETE (exento: `/auth/*`, `/oauth/*`)
- **[x] Rate Limiting**: `/login` 10/min, `/register` 3/hora, `/refresh` 20/min, `/forgot-password` 3/hora, tracking publico 10/min, lecturas publicas 120/min, exportaciones 10/min
- **[x] Password Policy**: Min 8 caracteres, 1 mayuscula, 1 digito
- **[x] Account Lockout**: 5 intentos fallidos = 15 minutos de bloqueo (HTTP 423)
- **[x] Refresh Token Rotation**: Token viejo revocado al emitir nuevo
- **[x] Google OAuth**: Verificacion criptografica con `google-auth` library
- **[x] Security Logging**: Login, permisos denegados, acciones admin

## Base de Datos

### Desarrollo (SQLite)

Creada automaticamente al iniciar. Archivo: `data/database/legislative_standard.db`, en la raíz del repositorio

### Produccion (PostgreSQL)

Editar `.env`:
```
DATABASE_URL=postgresql://usuario:password@localhost:5432/legislative_standard
```

Para migraciones en produccion usar Alembic:
```bash
alembic upgrade head
```

## Tests

```bash
# Backend (275 tests)
python -m pytest tests/ -v

# Frontend (8 tests)
cd front && npm test
```

## Estructura del Proyecto

```
api/
├── app/
│   ├── config.py              # Settings con validators (SECRET_KEY, etc.)
│   ├── db.py                  # Engine SQLModel + session
│   ├── main.py                # FastAPI app + middlewares (CORS, CSRF, headers, rate limit)
│   ├── core/
│   │   ├── auth.py            # AuthService: register, login, refresh, lockout, rotation, reset
│   │   ├── security.py        # bcrypt hashing, JWT, password policy
│   │   ├── oauth.py           # OAuthService: Google/Facebook/Instagram
│   │   ├── rbac.py            # RBACService: permission checking + logging
│   │   └── limiter.py         # slowapi Limiter compartido
│   ├── dependencies/
│   │   └── auth.py            # get_current_user, get_current_user_unified, require_permission
│   ├── models/                # SQLModel: 25 tablas (Popolo + User + Token + OAuth + Notas + Documentos)
│   ├── routes/                # 24 routers (people, organizations, areas, posts, memberships, motions,
│   │                          #   events, vote-events, speeches, legislative-stages, committee-reports,
│   │                          #   agenda-items, attendance, minutes, citizen-notes, document-templates,
│   │                          #   auth, users, oauth, upload, web, export, feeds, communications)
│   ├── services/              # Logica de negocio (scrutiny, legislative_rules, attendance_analysis,
│   │                          #   templates, documents, integrity)
│   ├── database/
│   │   ├── seed.py            # Datos de prueba con Faker
│   │   └── seed_admin.py      # Bootstrap admin
│   ├── templates/             # Jinja2 (legacy, Fase 4)
│   └── static/                # Archivos estaticos
├── alembic/                   # Migraciones para produccion
├── tests/                     # 50 tests pytest (SQLite en memoria)
├── .env                       # Variables de entorno
├── requirements.txt           # Dependencias
└── pytest.ini
```

## Hoja de Ruta

- [x] **Fase 1**: API nucleo (Person, Organization, Membership, Post, Area)
- [x] **Fase 2**: Modulo de votaciones (Motion, VoteEvent, Vote, Speech, Event, Count)
- [x] **Fase 3**: Autenticacion JWT + OAuth (Google, Facebook, Instagram) + Roles
- [x] **Fase 4**: Frontend Jinja2 (legacy)
- [x] **Fase 5**: Frontend React + TypeScript SPA
- [x] **Fase 6**: Fix Auth Flow (cookies HttpOnly, unified auth)
- [x] **Fase 7**: OWASP Security Hardening (headers, CSRF, rate limiting, SECRET_KEY)
- [x] **Fase 8**: Auth Infrastructure (password reset, lockout, rotation, logging)
- [x] **Fase 9**: Production Readiness (CORS, timeouts, GET optional auth)
- [x] **Fase 10**: Tests frontend (Vitest) + Deploy config
- [x] **Fase 11**: Runtime Fixes (DB migration, refresh 422)
- [x] **Fase 12**: Completitud del Sistema (14 brechas cerradas, Ago 2026) — ver `.kiro/specs/completitud-sistema/`

## Equivalencias Laravel -> FastAPI

| Laravel | FastAPI |
|---------|---------|
| `composer install` | `python -m pip install -r requirements.txt` |
| `php artisan migrate` | `alembic upgrade head` |
| `php artisan db:seed` | `python -m app.database.seed` |
| `php artisan serve` | `uvicorn app.main:app --reload` |
| Form Request (`rules()`) | Pydantic `*Create` models |
| Eloquent Model | SQLModel Table class |
| Controller method | Route function |
| API Resource | `*Read` Pydantic model |
| `Route::apiResource()` | `app.include_router()` |
| `.env` | `.env` (identico) |
| Spatie Permissions | `require_permission(Permission)` + `Depends()` |
| Laravel Socialite | `OAuthService` (Google/Facebook/Instagram) |
| Middleware | `@app.middleware("http")` |
