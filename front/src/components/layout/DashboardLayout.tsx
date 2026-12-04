import { Suspense } from 'react'
import { useState } from 'react'
import { Link, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '@/hooks'
import { cn } from '@/lib/utils'
import LoadingSpinner from '@/components/shared/LoadingSpinner'

const sidebarItems = [
  { category: 'Principal', items: [
    { to: '/admin', label: 'Panel', icon: 'Gauge' },
  ]},
  { category: 'Personas y Org.', items: [
    { to: '/admin/usuarios', label: 'Usuarios', icon: 'Users' },
    { to: '/admin/personas', label: 'Personas', icon: 'UserRound' },
    { to: '/admin/organizaciones', label: 'Organizaciones', icon: 'Building2' },
    { to: '/admin/cargos', label: 'Cargos', icon: 'Briefcase' },
  ]},
  { category: 'Geografia', items: [
    { to: '/admin/areas', label: 'Areas', icon: 'MapPin' },
  ]},
  { category: 'Legislativo', items: [
    { to: '/admin/membresias', label: 'Membresias', icon: 'Link' },
    { to: '/admin/mociones', label: 'Mociones', icon: 'FileText' },
    { to: '/admin/sesiones', label: 'Sesiones', icon: 'Calendar' },
    { to: '/admin/votaciones', label: 'Votaciones', icon: 'Vote' },
    { to: '/admin/discursos', label: 'Discursos', icon: 'MessageSquare' },
  ]},
  { category: 'Concejo', items: [
    { to: '/admin/etapas', label: 'Etapas Legislativas', icon: 'Layers' },
    { to: '/admin/dictamenes', label: 'Dictámenes', icon: 'ClipboardList' },
    { to: '/admin/orden-del-dia', label: 'Orden del Día', icon: 'ListOrdered' },
    { to: '/admin/asistencia', label: 'Asistencia', icon: 'CheckSquare' },
    { to: '/admin/actas', label: 'Actas', icon: 'BookOpen' },
    { to: '/admin/notas', label: 'Notas Ciudadanas', icon: 'NotepadText' },
    { to: '/admin/plantillas', label: 'Plantillas', icon: 'FileEdit' },
  ]},
]

export default function DashboardLayout() {
  const { user, logout } = useAuth()
  const location = useLocation()
  const [collapsed, setCollapsed] = useState(false)

  return (
    <div className="flex min-h-screen">
      <aside
        className={cn(
          'flex flex-col border-r border-gray-200 bg-gray-50 transition-all duration-200',
          collapsed ? 'w-16' : 'w-64'
        )}
      >
        <div className="flex h-16 items-center justify-between border-b border-gray-200 px-4">
          {!collapsed && (
            <Link to="/admin" className="text-lg font-bold text-gray-900">
              Panel de Administración
            </Link>
          )}
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="rounded-md p-1.5 text-gray-400 hover:bg-gray-200 hover:text-gray-600"
          >
            <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d={collapsed ? "M13 5l7 7-7 7M5 5l7 7-7 7" : "M11 19l-7-7 7-7m8 14l-7-7 7-7"} />
            </svg>
          </button>
        </div>

        <nav className="flex-1 space-y-4 overflow-y-auto p-2">
          {sidebarItems.map((group) => (
            <div key={group.category}>
              {!collapsed && (
                <h3 className="mb-1 px-3 text-xs font-semibold uppercase tracking-wider text-gray-400">
                  {group.category}
                </h3>
              )}
              <div className="space-y-0.5">
                {group.items.map((item) => (
                  <Link
                    key={item.to}
                    to={item.to}
                    className={cn(
                      'flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors',
                      location.pathname === item.to
                        ? 'bg-gray-200 text-gray-900'
                        : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                    )}
                    title={collapsed ? item.label : undefined}
                  >
                    <span className="flex h-5 w-5 items-center justify-center text-lg">
                      {iconMap[item.icon]}
                    </span>
                    {!collapsed && item.label}
                  </Link>
                ))}
              </div>
            </div>
          ))}
        </nav>

        <div className="border-t border-gray-200 p-2">
          <Link
            to="/"
            className="flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium text-gray-500 hover:bg-gray-100"
          >
            <span className="text-lg">&larr;</span>
            {!collapsed && 'Volver al sitio'}
          </Link>
        </div>
      </aside>

      <div className="flex flex-1 flex-col">
        <header className="flex h-16 items-center justify-between border-b border-gray-200 bg-white px-6">
          <div className="text-sm text-gray-500">
            {location.pathname
              .split('/')
              .filter(Boolean)
              .map((s) => {
                const labels: Record<string, string> = {
                  admin: 'Administración',
                  users: 'Usuarios',
                  usuarios: 'Usuarios',
                  people: 'Personas',
                  personas: 'Personas',
                  organizations: 'Organizaciones',
                  organizaciones: 'Organizaciones',
                  posts: 'Cargos',
                  cargos: 'Cargos',
                  areas: 'Áreas',
                  memberships: 'Membresías',
                  membresias: 'Membresías',
                  motions: 'Mociones',
                  mociones: 'Mociones',
                  events: 'Sesiones',
                  eventos: 'Sesiones',
                  'vote-events': 'Votaciones',
                  votaciones: 'Votaciones',
                  speeches: 'Discursos',
                  discursos: 'Discursos',
                  'legislative-stages': 'Etapas Legislativas',
                  etapas: 'Etapas Legislativas',
                  'committee-reports': 'Dictámenes',
                  dictamenes: 'Dictámenes',
                  'agenda-items': 'Orden del Día',
                  'orden-del-dia': 'Orden del Día',
                  attendance: 'Asistencia',
                  asistencia: 'Asistencia',
                  minutes: 'Actas',
                  actas: 'Actas',
                  notas: 'Notas Ciudadanas',
                  plantillas: 'Plantillas',
                  nueva: 'Nueva',
                  editar: 'Editar',
                  sessions: 'Sesiones',
                  sesiones: 'Sesiones',
                  concejales: 'Concejales',
                  ordenanzas: 'Ordenanzas',
                  seguimiento: 'Seguimiento',
                  login: 'Iniciar Sesión',
                  ingresar: 'Iniciar Sesión',
                  register: 'Registrarse',
                  registrarse: 'Registrarse',
                }
                return labels[s] || s.charAt(0).toUpperCase() + s.slice(1)
              })
              .join(' / ')}
          </div>
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-600">{user?.email}</span>
            <button
              onClick={logout}
              className="rounded-md px-3 py-1.5 text-sm font-medium text-gray-600 transition-colors hover:bg-gray-100"
            >
              Salir
            </button>
          </div>
        </header>

        <main className="flex-1 bg-gray-50/50 p-6">
          <Suspense fallback={<LoadingSpinner />}>
            <Outlet />
          </Suspense>
        </main>
      </div>
    </div>
  )
}

const iconMap: Record<string, React.ReactNode> = {
  Gauge: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" /></svg>,
  Users: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" /></svg>,
  UserRound: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" /></svg>,
  Building2: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" /></svg>,
  Vote: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>,
  Briefcase: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2 2v2m4 6h.01M5 20h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" /></svg>,
  MapPin: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" /></svg>,
  Link: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" /></svg>,
  FileText: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>,
  Calendar: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" /></svg>,
  MessageSquare: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" /></svg>,
  Layers: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" /></svg>,
  ClipboardList: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01" /></svg>,
  ListOrdered: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 4h14M7 10h14M7 16h14M7 22h14M4 4v18" /></svg>,
  CheckSquare: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" /></svg>,
  BookOpen: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" /></svg>,
  NotepadText: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 2v4h4" /></svg>,
  FileEdit: <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" /></svg>,
}
