import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '@/hooks'
import { cn } from '@/lib/utils'

const publicLinks = [
  { to: '/sesiones', label: 'Sesiones' },
  { to: '/concejales', label: 'Concejales' },
  { to: '/ordenanzas', label: 'Ordenanzas' },
  { to: '/organizaciones', label: 'Organizaciones' },
  { to: '/votaciones', label: 'Votaciones' },
  { to: '/seguimiento', label: 'Seguimiento' },
]

const moreLinks = [
  { to: '/mociones', label: 'Mociones' },
  { to: '/areas', label: 'Areas' },
  { to: '/cargos', label: 'Cargos' },
]

export default function Navbar() {
  const { isAuthenticated, user, logout } = useAuth()
  const location = useLocation()

  return (
    <nav className="sticky top-0 z-50 border-b border-gray-200 bg-white/80 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4">
        <div className="flex items-center gap-8">
          <Link to="/" className="text-base font-bold text-gray-900 sm:text-xl">
            Concejo Deliberante
          </Link>
          <div className="hidden gap-6 md:flex">
            {publicLinks.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className={cn(
                  'text-sm font-medium transition-colors hover:text-gray-900',
                  location.pathname.startsWith(link.to)
                    ? 'text-gray-900'
                    : 'text-gray-500'
                )}
              >
                {link.label}
              </Link>
            ))}
            <div className="group relative">
              <span className="cursor-pointer text-sm font-medium text-gray-500 transition-colors hover:text-gray-900">
                Más
              </span>
              <div className="invisible absolute left-0 top-full z-50 mt-1 w-40 rounded-md border border-gray-200 bg-white py-1 shadow-lg opacity-0 transition-all group-hover:visible group-hover:opacity-100">
                {moreLinks.map((link) => (
                  <Link
                    key={link.to}
                    to={link.to}
                    className={cn(
                      'block px-4 py-2 text-sm transition-colors hover:bg-gray-50',
                      location.pathname.startsWith(link.to)
                        ? 'text-gray-900 font-medium'
                        : 'text-gray-600'
                    )}
                  >
                    {link.label}
                  </Link>
                ))}
              </div>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {isAuthenticated ? (
            <>
              <span className="hidden text-sm text-gray-600 md:block">
                {user?.email}
              </span>
              {user?.role === 'administrador' && (
                <Link
                  to="/admin"
                  className={cn(
                    'rounded-md px-3 py-1.5 text-sm font-medium transition-colors',
                    'bg-purple-50 text-purple-700 hover:bg-purple-100'
                  )}
                >
                  Administración
                </Link>
              )}
              <button
                onClick={logout}
                className="rounded-md px-3 py-1.5 text-sm font-medium text-gray-600 transition-colors hover:bg-gray-100"
              >
                Salir
              </button>
            </>
          ) : (
            <>
              <Link
                to="/ingresar"
                className="text-sm font-medium text-gray-600 transition-colors hover:text-gray-900"
              >
                Iniciar Sesion
              </Link>
              <Link
                to="/registrarse"
                className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-gray-800"
              >
                Registrarse
              </Link>
            </>
          )}
        </div>
      </div>
    </nav>
  )
}
