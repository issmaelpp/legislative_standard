import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '@/lib/api'

const features = [
  {
    title: 'Sesiones',
    description: 'Consulta las ultimas sesiones ordinarias, el orden del dia y las actas.',
    link: '/sesiones',
    linkLabel: 'Ver Sesiones',
  },
  {
    title: 'Concejales',
    description: 'Conoce a los 13 concejales, sus roles, bloques y proyectos.',
    link: '/concejales',
    linkLabel: 'Ver Concejales',
  },
  {
    title: 'Ordenanzas',
    description: 'Busca ordenanzas, resoluciones y declaraciones del Concejo.',
    link: '/ordenanzas',
    linkLabel: 'Buscar Ordenanzas',
  },
  {
    title: 'Datos Abiertos',
    description: 'API REST documentada, feeds Popolo y exportaciones CSV/JSON de todos los datos legislativos.',
    link: '/datos-abiertos',
    linkLabel: 'Explorar Datos',
  },
]

export default function HomePage() {
  const [stats, setStats] = useState({ concejales: 0, sesiones: 0, ordenanzas: 0 })

  useEffect(() => {
    function countItems(data: unknown): number {
      if (Array.isArray(data)) return data.length
      if (typeof data === 'object' && data !== null && 'total' in data) return (data as { total: number }).total || 0
      return 0
    }
    async function fetchStats() {
      const [peopleR, eventsR, motionsR, membershipsR, organizationsR] = await Promise.allSettled([
        api.get('/people/', { params: { limit: 100 } }),
        api.get('/events/', { params: { limit: 100, classification: 'ordinary_session' } }),
        api.get('/motions/', { params: { limit: 100, result: 'pass' } }),
        api.get('/memberships/', { params: { limit: 100 } }),
        api.get('/organizations/', { params: { limit: 100, classification: 'legislature' } }),
      ])
      let concejales = 0
      let sesiones = 0
      let ordenanzas = 0
      if (peopleR.status === 'fulfilled') {
        const data = Array.isArray(peopleR.value.data) ? peopleR.value.data : (peopleR.value.data.items || [])
        if (membershipsR.status === 'fulfilled' && organizationsR.status === 'fulfilled') {
          const councils = new Set(organizationsR.value.data.map((org: { id: string }) => org.id))
          const members = new Set(membershipsR.value.data.filter((member: { organization_id: string }) => councils.has(member.organization_id)).map((member: { person_id: string }) => member.person_id))
          concejales = data.filter((person: { id: string }) => members.has(person.id)).length
        }
      }
      if (eventsR.status === 'fulfilled') {
        const data = Array.isArray(eventsR.value.data) ? eventsR.value.data : (eventsR.value.data.items || [])
        sesiones = data.filter((e: { start_date?: string }) => e.start_date && e.start_date.startsWith('2026')).length
      }
      if (motionsR.status === 'fulfilled') {
        ordenanzas = countItems(motionsR.value.data)
      }
      setStats({ concejales, sesiones, ordenanzas })
    }
    fetchStats()
  }, [])

  return (
    <div className="space-y-16">
      <section className="py-12 text-center">
        <h1 className="text-4xl font-bold tracking-tight text-gray-900 sm:text-5xl">
          Concejo Deliberante de Paso de los Libres
        </h1>
        <p className="mx-auto mt-4 max-w-2xl text-lg text-gray-500">
          Transparencia legislativa al alcance de todos los ciudadanos
        </p>
        <div className="mt-8 flex items-center justify-center gap-4">
          <Link
            to="/sesiones"
            className="rounded-md bg-gray-900 px-6 py-3 text-sm font-medium text-white transition-colors hover:bg-gray-800"
          >
            Ver Sesiones
          </Link>
          <Link
            to="/ordenanzas"
            className="rounded-md border border-gray-300 px-6 py-3 text-sm font-medium text-gray-700 transition-colors hover:bg-gray-50"
          >
            Buscar Ordenanzas
          </Link>
        </div>
      </section>

      <section className="mx-auto max-w-3xl">
        <div className="grid grid-cols-3 gap-4 rounded-lg border border-gray-200 bg-white p-6 shadow-sm">
          <div className="text-center">
            <p className="text-3xl font-bold text-blue-600">{stats.concejales}</p>
            <p className="mt-1 text-sm text-gray-500">Concejales</p>
          </div>
          <div className="text-center">
            <p className="text-3xl font-bold text-green-600">{stats.sesiones}</p>
            <p className="mt-1 text-sm text-gray-500">Sesiones en 2026</p>
          </div>
          <div className="text-center">
            <p className="text-3xl font-bold text-purple-600">{stats.ordenanzas}</p>
            <p className="mt-1 text-sm text-gray-500">Ordenanzas Aprobadas</p>
          </div>
        </div>
      </section>

      <section className="grid gap-8 sm:grid-cols-4">
        {features.map((feature) => (
          <div
            key={feature.title}
            className="rounded-lg border border-gray-200 bg-white p-6 shadow-sm transition-shadow hover:shadow-md"
          >
            <h3 className="text-lg font-semibold text-gray-900">{feature.title}</h3>
            <p className="mt-2 text-sm text-gray-500">{feature.description}</p>
            <Link
                to={feature.link}
                className="mt-4 inline-flex text-sm font-medium text-gray-900 hover:underline"
              >
                {feature.linkLabel} &rarr;
              </Link>
          </div>
        ))}
      </section>
    </div>
  )
}
