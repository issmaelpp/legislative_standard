import { useEffect, useState } from 'react'
import { useAuth } from '@/hooks'
import api from '@/lib/api'
import { formatDate } from '@/lib/utils'
import { CITIZEN_NOTE_STATUS_OPTIONS, MOTION_CLASSIFICATION_OPTIONS, enumLabel } from '@/lib/options'
import LoadingSpinner from '@/components/shared/LoadingSpinner'

interface ProximaSesion {
  nombre: string
  fecha: string
}

interface NotasStats {
  por_estado: Record<string, number>
  pendientes: number
  total: number
}

interface DictamenesStats {
  vencidos: number
  pendientes: number
  por_vencer: number
  total: number
}

interface SesionesStats {
  total: number
  ordinarias: number
  extraordinarias: number
  preparatorias: number
  especiales: number
  proxima: ProximaSesion | null
}

interface MocionesStats {
  total: number
  por_tipo: Record<string, number>
  por_comision: { comision: string; total: number }[]
  aprobadas: number
  en_tramite: number
}

interface InasistenciaNotable {
  concejal: string
  consecutivas: number
  alternadas: number
  notable: boolean
}

interface AsistenciaStats {
  promedio: number
  inasistencias_notables: InasistenciaNotable[]
}

interface DashboardStats {
  periodo: { inicio: string; fin: string }
  notas: NotasStats
  dictamenes: DictamenesStats
  sesiones: SesionesStats
  mociones: MocionesStats
  asistencia: AsistenciaStats
  votaciones: { total: number }
  documentos: { emitidos: number }
}

const statusColor = (status: string): string => {
  const map: Record<string, string> = {
    received: 'bg-blue-100 text-blue-700',
    in_presidency: 'bg-amber-100 text-amber-700',
    in_secretariat: 'bg-yellow-100 text-yellow-700',
    in_agenda: 'bg-orange-100 text-orange-700',
    in_session: 'bg-pink-100 text-pink-700',
    in_committee: 'bg-purple-100 text-purple-700',
    dispatched: 'bg-teal-100 text-teal-700',
    in_voting: 'bg-rose-100 text-rose-700',
    resolved: 'bg-green-100 text-green-700',
    rejected: 'bg-red-100 text-red-700',
    archived: 'bg-gray-100 text-gray-600',
    derived_to_dem: 'bg-lime-100 text-lime-700',
    completed: 'bg-emerald-100 text-emerald-700',
  }
  return map[status] || 'bg-gray-100 text-gray-500'
}

export default function AdminDashboard() {
  const { user } = useAuth()
  const [stats, setStats] = useState<DashboardStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    async function fetchStats() {
      try {
        const res = await api.get<DashboardStats>('/dashboard/stats')
        setStats(res.data)
      } catch {
        setError('No se pudo cargar el panel. Verifique su conexion o permisos.')
      } finally {
        setLoading(false)
      }
    }
    fetchStats()
  }, [])

  if (loading) return <LoadingSpinner />
  if (error) return <div className="rounded-lg border border-red-200 bg-red-50 p-6 text-red-700">{error}</div>
  if (!stats) return null

  const sortedNotas = Object.entries(stats.notas.por_estado)
    .sort(([, a], [, b]) => b - a)

  const sortedMociones = Object.entries(stats.mociones.por_tipo)
    .sort(([, a], [, b]) => b - a)

  const hasAlerts = stats.dictamenes.vencidos > 0
    || stats.dictamenes.por_vencer > 0
    || stats.asistencia.inasistencias_notables.length > 0

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Panel de Control</h1>
        <p className="mt-1 text-sm text-gray-500">
          Bienvenido, {user?.full_name || user?.email} &mdash; Periodo {stats.periodo.inicio} al {stats.periodo.fin}
        </p>
      </div>

      {stats.sesiones.proxima && (
        <div className="rounded-lg border border-blue-200 bg-blue-50 p-4">
          <p className="text-sm font-medium text-blue-700">Proxima Sesion</p>
          <p className="mt-1 text-base font-semibold text-blue-900">
            {stats.sesiones.proxima.nombre} &mdash; {formatDate(stats.sesiones.proxima.fecha)}
          </p>
        </div>
      )}

      {hasAlerts && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {stats.dictamenes.vencidos > 0 && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-4">
              <p className="text-sm font-medium text-red-600">Dictamenes Vencidos</p>
              <p className="mt-1 text-3xl font-bold text-red-700">{stats.dictamenes.vencidos}</p>
              <p className="mt-1 text-xs text-red-500">Sin entregar con plazo vencido (Art. 28)</p>
            </div>
          )}
          {stats.dictamenes.por_vencer > 0 && (
            <div className="rounded-lg border border-amber-200 bg-amber-50 p-4">
              <p className="text-sm font-medium text-amber-600">Por Vencer (&lt;7 dias)</p>
              <p className="mt-1 text-3xl font-bold text-amber-700">{stats.dictamenes.por_vencer}</p>
              <p className="mt-1 text-xs text-amber-500">Dictamenes que vencen esta semana</p>
            </div>
          )}
          {stats.asistencia.inasistencias_notables.map((i) => (
            <div key={i.concejal} className="rounded-lg border border-red-200 bg-red-50 p-4">
              <p className="text-sm font-medium text-red-600">Inasistencia Notable (Art. 9)</p>
              <p className="mt-1 text-lg font-bold text-red-700">{i.concejal}</p>
              <p className="mt-1 text-xs text-red-500">
                {i.consecutivas >= 3 ? `${i.consecutivas} faltas consecutivas` : ''}
                {i.consecutivas >= 3 && i.alternadas >= 5 ? ' / ' : ''}
                {i.alternadas >= 5 ? `${i.alternadas} alternadas` : ''}
              </p>
            </div>
          ))}
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card label="Sesiones del Periodo" value={stats.sesiones.total} sub={`${stats.sesiones.ordinarias} ordinarias / ${stats.sesiones.extraordinarias} extraordinarias`} color="text-blue-700" bg="bg-blue-50" />
        <Card label="Mociones Totales" value={stats.mociones.total} sub={`${stats.mociones.aprobadas} aprobadas / ${stats.mociones.en_tramite} en tramite`} color="text-yellow-700" bg="bg-yellow-50" />
        <Card label="Votaciones" value={stats.votaciones.total} color="text-orange-700" bg="bg-orange-50" />
        <Card label="Documentos Emitidos" value={stats.documentos.emitidos} sub="Desde plantillas (resoluciones, ordenanzas)" color="text-teal-700" bg="bg-teal-50" />
        <Card label="Notas Pendientes" value={stats.notas.pendientes} sub={`de ${stats.notas.total} recibidas`} color="text-violet-700" bg="bg-violet-50" />
        <Card label="Asistencia Promedio" value={`${stats.asistencia.promedio}%`} color={stats.asistencia.promedio >= 75 ? 'text-green-700' : 'text-red-700'} bg={stats.asistencia.promedio >= 75 ? 'bg-green-50' : 'bg-red-50'} />
        <Card label="Dictamenes Pendientes" value={stats.dictamenes.pendientes} sub={`${stats.dictamenes.total} en total`} color="text-indigo-700" bg="bg-indigo-50" />
        <Card label="Proxima Sesion" value={stats.sesiones.proxima ? formatDate(stats.sesiones.proxima.fecha) : '--'} sub={stats.sesiones.proxima ? stats.sesiones.proxima.nombre : 'Sin sesiones programadas'} color="text-emerald-700" bg="bg-emerald-50" />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-lg border border-gray-200 bg-white p-5">
          <h2 className="text-sm font-semibold text-gray-700 mb-3">Notas Ciudadanas por Estado</h2>
          {sortedNotas.length === 0 ? (
            <p className="text-sm text-gray-400">Sin notas registradas</p>
          ) : (
            <div className="space-y-2">
              {sortedNotas.map(([status, count]) => (
                <div key={status} className="flex items-center justify-between">
                  <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${statusColor(status)}`}>
                    {enumLabel(CITIZEN_NOTE_STATUS_OPTIONS, status)}
                  </span>
                  <div className="flex items-center gap-2">
                    <div className="h-2 rounded-full bg-gray-200" style={{ width: `${((count / stats.notas.total) * 100) || 0}px` }} />
                    <span className="text-sm font-semibold text-gray-700 w-8 text-right">{count}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="space-y-6">
          <div className="rounded-lg border border-gray-200 bg-white p-5">
            <h2 className="text-sm font-semibold text-gray-700 mb-3">Mociones por Tipo</h2>
            {sortedMociones.length === 0 ? (
              <p className="text-sm text-gray-400">Sin mociones registradas</p>
            ) : (
              <div className="space-y-2">
                {sortedMociones.map(([tipo, count]) => (
                  <div key={tipo} className="flex items-center justify-between">
                    <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${
                      tipo === 'ordinance' ? 'bg-blue-100 text-blue-700' :
                      tipo === 'resolution' ? 'bg-green-100 text-green-700' :
                      tipo === 'declaration' ? 'bg-purple-100 text-purple-700' :
                      tipo === 'communication' ? 'bg-amber-100 text-amber-700' :
                      'bg-gray-100 text-gray-500'
                    }`}>
                      {enumLabel(MOTION_CLASSIFICATION_OPTIONS, tipo)}
                    </span>
                    <span className="text-sm font-semibold text-gray-700">{count}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {stats.mociones.por_comision.length > 0 && (
            <div className="rounded-lg border border-gray-200 bg-white p-5">
              <h2 className="text-sm font-semibold text-gray-700 mb-3">Proyectos por Comision</h2>
              <div className="space-y-2">
                {stats.mociones.por_comision.map((c) => (
                  <div key={c.comision} className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">{c.comision}</span>
                    <span className="text-sm font-semibold text-gray-700">{c.total}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

function Card({ label, value, sub, color, bg }: {
  label: string
  value: string | number
  sub?: string
  color: string
  bg: string
}) {
  return (
    <div className={`rounded-lg border border-gray-200 ${bg} p-4`}>
      <p className="text-xs font-medium text-gray-500">{label}</p>
      <p className={`mt-1 text-2xl font-bold ${color}`}>{value}</p>
      {sub && <p className="mt-1 text-xs text-gray-400">{sub}</p>}
    </div>
  )
}
