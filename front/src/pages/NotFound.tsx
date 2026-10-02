import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <div className="flex flex-col items-center justify-center py-24 text-center">
      <p className="text-6xl font-bold text-gray-200">404</p>
      <h1 className="mt-4 text-2xl font-bold text-gray-900">Pagina no encontrada</h1>
      <p className="mt-2 text-gray-500">La pagina que buscas no existe o fue movida.</p>
      <Link
        to="/"
        className="mt-6 rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800"
      >
        Volver al inicio
      </Link>
    </div>
  )
}
