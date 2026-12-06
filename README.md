# Legislative Standard

Plataforma web para organizar, consultar y publicar información legislativa de forma estructurada. El proyecto combina una API REST basada en [Popolo](https://www.popoloproject.com/) con una aplicación web para consultar y gestionar los datos del Concejo Deliberante.

## Funcionalidades

- Gestión de personas, organizaciones, cargos, áreas y membresías.
- Registro de eventos legislativos, mociones, votaciones, asistencias y discursos.
- Autenticación, roles y permisos para las operaciones de gestión.
- Consulta y exportación de datos legislativos, incluidos feeds compatibles con Popolo.
- Gestión de notas ciudadanas, plantillas y documentos.

## Tecnologías

| Componente | Tecnologías principales |
|---|---|
| API | Python, FastAPI, SQLModel, Pydantic |
| Base de datos | SQLite para desarrollo; PostgreSQL configurable |
| Migraciones | Alembic |
| Aplicación web | React, TypeScript, Vite |
| Pruebas frontend | Vitest, React Testing Library |
| Pruebas API | pytest |

## Requisitos

- Python 3.10 o posterior.
- Node.js y npm compatibles con la versión de Vite declarada en
  [`front/package.json`](front/package.json).
- Git.

## Puesta en marcha local

### 1. Clonar el repositorio

```bash
git clone https://github.com/issmaelpp/legislative_standard.git
cd legislative_standard
```

### 2. Instalar y configurar la API

```bash
cd api
python -m venv .venv
```

Activar el entorno virtual:

```bash
# Linux/macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

La API requiere una clave secreta propia. Generá una con:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Creá `api/.env` con la clave generada:

```dotenv
SECRET_KEY=REEMPLAZAR_POR_LA_CLAVE_GENERADA
ENVIRONMENT=development
```

Reemplazá el valor de ejemplo por la clave generada antes de iniciar la API y no publiques el archivo `.env`. La base SQLite de desarrollo se inicializa al iniciar la API.

Iniciar el servidor desde `api/`:

```bash
uvicorn app.main:app --reload
```

La API queda disponible en `http://localhost:8000`. La documentación interactiva está en [`/docs`](http://localhost:8000/docs) y ReDoc en [`/redoc`](http://localhost:8000/redoc).

### 3. Cargar los datos legislativos locales

La base se crea al iniciar la API, pero comienza sin el catálogo legislativo.
Para cargar los datos locales de desarrollo, ejecutá estos comandos desde `api/`, con el entorno virtual activado y `ENVIRONMENT=development` y SQLite configurados en `api/.env`:

```bash
# Institución y perfiles públicos; requisito para las importaciones siguientes
python -m app.database.seed_demo

# Noticias de sesiones, ordenanzas y órdenes del día de 2026
python -m app.database.import_session_news
python -m app.database.import_ordinances_2026
python -m app.database.import_session_orders_2026

# Verificar los datos exportados y generar el informe de auditoría
python -m app.database.audit_popolo
```

Aunque el comando se llama `seed_demo`, ejecutado desde la terminal carga la información pública disponible y no agrega registros operativos ficticios.
`seed_demo` debe ejecutarse antes de importar noticias, ordenanzas u órdenes.
Las importaciones de ordenanzas y órdenes guardan un respaldo previo en `data/backups/`. La auditoría no modifica la base y genera `data/reports/popolo-audit.json`. Estos comandos están destinados al entorno local de desarrollo; no los ejecutes contra una base de producción.

### 4. Instalar y ejecutar la aplicación web

En otra terminal, desde la raíz del repositorio:

```bash
cd front
npm install
npm run dev
```

Abrí `http://localhost:5173`. Durante el desarrollo, Vite redirige las solicitudes `/api` a `http://localhost:8000`; podés cambiar el destino con la variable `API_PROXY_TARGET`.

## Pruebas y verificaciones

Ejecutá los comandos desde el directorio correspondiente.

API:

```bash
cd api
source .venv/bin/activate  # En Windows: .venv\Scripts\Activate.ps1
python -m pytest
```

Aplicación web:

```bash
cd front
npm test
npm run lint
npm run build
```

## Estructura del repositorio

```text
api/       API FastAPI, modelos, rutas, migraciones y pruebas
front/     Aplicación web React y TypeScript
data/      Fuentes, esquemas, archivos públicos y datos locales
deploy/    Archivos de configuración de servicios
```

## Documentación adicional

- [API: instalación, endpoints y operación](api/README.md)
- [Frontend: scripts y arquitectura](front/README.md)
- [Datos y fuentes del proyecto](data/README.md)
- [Comandos prácticos](docs/comandos_practicos.md)
- [Esquemas y perfil Popolo](data/schemas/popolo/README.md)

## Seguridad y configuración

No subas claves, credenciales, archivos `.env`, bases de datos locales ni datos personales a Git. Para producción, configurá una `SECRET_KEY` aleatoria, credenciales y una base de datos propias, y revisá los orígenes permitidos y las opciones de cookies en la configuración de la API.
