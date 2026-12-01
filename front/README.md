# Frontend - React SPA

Single Page Application para la plataforma Legislative Standard. Construida con React 19, TypeScript, y Vite 8.

## Stack

| Capa | Tecnologia |
|------|-----------|
| Build | Vite 8 |
| UI | React 19 + TypeScript |
| Routing | React Router 7 |
| Estilos | Tailwind CSS v4 |
| HTTP | Axios (con refresh interceptor) |
| Formularios | React Hook Form + Zod |
| Datos | TanStack React Query |
| Toasts | Sonner |
| Iconos | Lucide React |

## Scripts

```bash
npm install          # Instalar dependencias
npm run dev          # Dev server en http://localhost:5173
npm run build        # Build de produccion
npm run preview      # Previsualizar build
npm test             # Tests (Vitest)
npm run test:watch   # Tests en modo watch
npm run lint         # Linting (oxlint)
```

## Inicio automático en Linux (systemd)

Para mantener Vite activo sin depender de una terminal e iniciarlo al entrar
a la sesión de usuario, ejecutar desde la raíz del repositorio:

```bash
mkdir -p ~/.config/systemd/user
cp deploy/systemd/legislative-front.service ~/.config/systemd/user/
cp deploy/systemd/legislative-api.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now legislative-api.service legislative-front.service
```

La unidad supone que el repositorio está en `~/proyectos/legislative_standard`
y npm en `/usr/bin/npm`; ajustar `WorkingDirectory` y `ExecStart` si cambian.
El frontend queda en `http://localhost:5173`; estas unidades inician la API en
`127.0.0.1:8001` y configuran el proxy de Vite hacia ese puerto para evitar
conflictos con otra aplicación en 8000. Requieren las dependencias instaladas en
`front/node_modules` y `api/.venv`, y la configuración local de `api/.env`.
Los servicios se reinician si fallan y se inician al entrar a la sesión de usuario.

```bash
systemctl --user status legislative-front.service
journalctl --user -u legislative-front.service -n 50
systemctl --user restart legislative-front.service
systemctl --user disable --now legislative-front.service  # Desactivar
systemctl --user disable --now legislative-api.service
```

## Variable de Entorno

Crear `front/.env`:
```
VITE_API_URL=http://localhost:8000/api/v1
```

Si se omite, el default es `/api/v1` y el proxy de Vite redirige a `localhost:8000`.

## Arquitectura

```
front/src/
├── components/
│   ├── layout/
│   │   ├── PublicLayout.tsx       # Navbar + Footer (rutas publicas)
│   │   ├── DashboardLayout.tsx    # Sidebar + TopBar + Breadcrumbs (/admin/*)
│   │   ├── Navbar.tsx
│   │   └── Footer.tsx
│   ├── shared/                    # LoadingSpinner, EmptyState, ErrorBoundary
│   ├── ProtectedRoute.tsx         # Requiere autenticacion
│   └── AdminRoute.tsx             # Requiere rol administrador
├── pages/
│   ├── Home.tsx                   # Landing publica
│   ├── Login.tsx / Register.tsx   # Auth con OAuth buttons
│   ├── NotFound.tsx               # Pagina 404
│   ├── people/                    # Lista + Detalle
│   ├── organizations/             # Lista + Detalle
│   ├── vote-events/               # Lista + Detalle
│   └── admin/                     # Dashboard, Users, CRUDs
├── hooks/                         # useAuth, usePermission
├── lib/                           # api.ts (Axios), auth.ts, utils.ts
├── types/                         # Modelos Popolo + Auth
└── __tests__/                     # Tests (Vitest + React Testing Library)
```

## Auth Flow

1. App monta -> `AuthProvider` llama `GET /auth/me`
2. Si hay cookie valida -> usuario autenticado
3. Si el access token expiro -> interceptor Axios llama `POST /auth/refresh` (cookie auto-enviado)
4. Sin cookie / refresh falla -> usuario no autenticado -> redirige a `/login`
5. Rutas admin (`/admin/*`) requieren rol `administrador`

Los tokens JWT se almacenan en cookies **HttpOnly** (inaccesibles desde JavaScript). El frontend nunca manipula tokens manualmente. Todas las requests usan `withCredentials: true` para enviar cookies automaticamente.

## Layouts

- **PublicLayout**: Navbar sticky con links + auth buttons, contenido centrado, footer. Para rutas: `/`, `/login`, `/register`, `/people`, `/organizations`, `/vote-events`
- **DashboardLayout**: Sidebar colapsable con iconos, TopBar con breadcrumbs. Exclusivo para `/admin/*`

## Modulos

| Modulo | Ruta publica | Ruta admin | Funcionalidad |
|--------|-------------|------------|---------------|
| Home | `/` | - | Landing page |
| Auth | `/login`, `/register` | - | Login, registro, OAuth |
| Legisladores | `/people`, `/people/:id` | `/admin/people` | Lista, detalle, CRUD |
| Organizaciones | `/organizations`, `/organizations/:id` | `/admin/organizations` | Lista, detalle, CRUD |
| Votaciones | `/vote-events`, `/vote-events/:id` | `/admin/vote-events` | Lista, detalle, CRUD |
| Mociones | - | `/admin/motions` | CRUD |
| Eventos | - | `/admin/events` | CRUD |
| Dashboard | - | `/admin` | Stats |
| Usuarios | - | `/admin/users` | CRUD, activar/desactivar |

## Tests

```bash
npm test              # 4 tests (Login component + useAuth hook)
npm run test:watch    # Modo watch
```

Framework: Vitest + React Testing Library + jsdom.

## Build de Produccion

```bash
npm run build         # Output en dist/
npm run preview       # Previsualizar localmente
```

Configurar `VITE_API_URL` a la URL real del backend en produccion.
