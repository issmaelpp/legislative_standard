import { Link } from 'react-router-dom'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

const datasets = [
  { name: 'Personas', entity: 'people', description: 'Concejales y funcionarios del Concejo Deliberante' },
  { name: 'Organizaciones', entity: 'organizations', description: 'Organos legislativos, comisiones y bloques' },
  { name: 'Areas', entity: 'areas', description: 'Divisiones geograficas (municipio, provincia, pais)' },
  { name: 'Cargos', entity: 'posts', description: 'Cargos institucionales (presidente, secretario, etc.)' },
  { name: 'Membresias', entity: 'memberships', description: 'Relacion entre personas, cargos y organizaciones' },
  { name: 'Mociones', entity: 'motions', description: 'Proyectos legislativos (ordenanzas, resoluciones, etc.)' },
  { name: 'Sesiones', entity: 'events', description: 'Sesiones ordinarias, extraordinarias y especiales' },
  { name: 'Votaciones', entity: 'vote-events', description: 'Eventos de votacion nominal y por signos' },
  { name: 'Discursos', entity: 'speeches', description: 'Intervenciones orales registradas en sesion' },
]

export default function OpenData() {
  return (
    <div className="mx-auto max-w-4xl space-y-10 py-8">
      <section>
        <h1 className="text-3xl font-bold tracking-tight text-gray-900">Datos Abiertos</h1>
        <p className="mt-3 text-gray-500">
          El Concejo Deliberante de Paso de los Libres publica sus datos legislativos en formatos abiertos
          siguiendo el estandar internacional{' '}
          <a href="https://www.popoloproject.com/" target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:underline">
            Popolo Project
          </a>
          . Toda la informacion es de libre acceso y reutilizacion.
        </p>
      </section>

      <section>
        <h2 className="text-xl font-semibold text-gray-900">API REST</h2>
        <p className="mt-2 text-sm text-gray-500">
          La API esta documentada interactivamente en:
        </p>
        <div className="mt-3 flex gap-3">
          <a
            href={`${import.meta.env.VITE_API_URL?.replace('/api/v1', '') || 'http://localhost:8000'}/docs`}
            target="_blank"
            rel="noopener noreferrer"
            className="rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800"
          >
            Swagger UI
          </a>
          <a
            href={`${import.meta.env.VITE_API_URL?.replace('/api/v1', '') || 'http://localhost:8000'}/redoc`}
            target="_blank"
            rel="noopener noreferrer"
            className="rounded-md border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            ReDoc
          </a>
        </div>
      </section>

      <section>
        <h2 className="text-xl font-semibold text-gray-900">Feeds Popolo</h2>
        <p className="mt-2 text-sm text-gray-500">
          Endpoints JSON paginados con metadatos. Ideales para consumo programatico.
        </p>
        <div className="mt-3 overflow-hidden rounded-lg border border-gray-200">
          <table className="w-full text-sm">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-2 text-left font-medium text-gray-500">Entidad</th>
                <th className="px-4 py-2 text-left font-medium text-gray-500">Endpoint</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {datasets.map((ds) => (
                <tr key={ds.entity} className="hover:bg-gray-50">
                  <td className="px-4 py-2 font-medium text-gray-900">{ds.name}</td>
                  <td className="px-4 py-2">
                    <code className="rounded bg-gray-100 px-1.5 py-0.5 text-xs text-gray-700">
                      GET {API_BASE}/feeds/popolo/{ds.entity}
                    </code>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section>
        <h2 className="text-xl font-semibold text-gray-900">Exportacion de Datos</h2>
        <p className="mt-2 text-sm text-gray-500">
          Descarga datasets completos en formato CSV o JSON. Las notas ciudadanas solo incluyen campos publicos (sin datos personales).
        </p>
        <div className="mt-3 overflow-hidden rounded-lg border border-gray-200">
          <table className="w-full text-sm">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-2 text-left font-medium text-gray-500">Coleccion</th>
                <th className="px-4 py-2 text-left font-medium text-gray-500">Formatos</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {[
                { col: 'motions', label: 'Mociones' },
                { col: 'events', label: 'Sesiones' },
                { col: 'vote-events', label: 'Votaciones' },
                { col: 'people', label: 'Personas' },
                { col: 'organizations', label: 'Organizaciones' },
                { col: 'attendance', label: 'Asistencia' },
                { col: 'committee-reports', label: 'Dictamenes' },
                { col: 'notas', label: 'Notas (datos publicos)' },
              ].map((c) => (
                <tr key={c.col} className="hover:bg-gray-50">
                  <td className="px-4 py-2 font-medium text-gray-900">{c.label}</td>
                  <td className="px-4 py-2 space-x-1">
                    <a
                      href={`${API_BASE}/export/${c.col}?format=csv`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="rounded bg-green-100 px-2 py-0.5 text-xs font-medium text-green-700 hover:bg-green-200"
                    >
                      CSV
                    </a>
                    <a
                      href={`${API_BASE}/export/${c.col}?format=json`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="rounded bg-blue-100 px-2 py-0.5 text-xs font-medium text-blue-700 hover:bg-blue-200"
                    >
                      JSON
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section>
        <h2 className="text-xl font-semibold text-gray-900">Ejemplos de Uso</h2>
        <div className="mt-3 space-y-3">
          <div className="rounded-lg border border-gray-200 bg-gray-50 p-4">
            <p className="text-xs font-medium text-gray-500">Listar sesiones ordinarias de 2026 en JSON:</p>
            <pre className="mt-1 overflow-x-auto text-xs text-gray-700">
              {`curl "${API_BASE}/feeds/popolo/events?limit=10"`}
            </pre>
          </div>
          <div className="rounded-lg border border-gray-200 bg-gray-50 p-4">
            <p className="text-xs font-medium text-gray-500">Descargar todas las mociones en CSV:</p>
            <pre className="mt-1 overflow-x-auto text-xs text-gray-700">
              {`curl -O "${API_BASE}/export/motions?format=csv"`}
            </pre>
          </div>
          <div className="rounded-lg border border-gray-200 bg-gray-50 p-4">
            <p className="text-xs font-medium text-gray-500">Consultar una mocion especifica:</p>
            <pre className="mt-1 overflow-x-auto text-xs text-gray-700">
              {`curl "${API_BASE}/motions/{id}"`}
            </pre>
          </div>
        </div>
      </section>

      <section>
        <h2 className="text-xl font-semibold text-gray-900">Licencia y Privacidad</h2>
        <div className="mt-3 space-y-2 text-sm text-gray-500">
          <p>
            Los datos publicados en esta seccion son de caracter publico y pueden ser reutilizados libremente
            citando la fuente (Concejo Deliberante de Paso de los Libres).
          </p>
          <p>
            El seguimiento de notas ciudadanas requiere el numero de tracking.
            Los datos personales (nombre, documento, telefono) nunca se exponen en endpoints publicos.
          </p>
          <p>
            <Link to="/seguimiento" className="text-blue-600 hover:underline">
              Consultar estado de una nota &rarr;
            </Link>
          </p>
        </div>
      </section>
    </div>
  )
}
