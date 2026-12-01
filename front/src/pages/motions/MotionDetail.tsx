import { useParams, Link } from 'react-router-dom'
import type { Motion } from '@/types'
import LoadingSpinner from '@/components/shared/LoadingSpinner'
import ResolvedName from '@/components/shared/ResolvedName'
import { MOTION_CLASSIFICATION_OPTIONS, MOTION_REQUIREMENT_OPTIONS, MOTION_WORKFLOW_STATUS_OPTIONS, RESULT_OPTIONS, enumLabel } from '@/lib/options'
import { useSlug } from '@/hooks/useSlug'

export default function MotionDetail({ ordinance = false }: { ordinance?: boolean }) {
  const { id } = useParams<{ id: string }>()
  const { data: motion, loading, error } = useSlug<Motion>('motions', id)
  const backPath = ordinance ? '/ordenanzas' : '/mociones'
  const backLabel = ordinance ? 'Volver a Ordenanzas' : 'Volver a Mociones'

  if (loading) return <LoadingSpinner />

  if (error || !motion) {
    return (
      <div className="space-y-4">
        <Link to={backPath} className="text-sm text-gray-500 hover:text-gray-900">&larr; {backLabel}</Link>
        <div className="rounded-lg border border-gray-200 p-8 text-center">
          <p className="text-gray-500">Mocion no encontrada</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <Link to={backPath} className="text-sm text-gray-500 hover:text-gray-900">&larr; {backLabel}</Link>

      <div>
        <span className={`inline-flex rounded-full px-3 py-1 text-sm font-medium ${
          motion.result === 'pass' ? 'bg-green-100 text-green-700' :
          motion.result === 'fail' ? 'bg-red-100 text-red-700' :
          'bg-gray-100 text-gray-600'
        }`}>
          {motion.workflow_status === 'vetoed' ? 'Vetada' : enumLabel(RESULT_OPTIONS, motion.result, 'Pendiente')}
        </span>
        <h1 className="mt-2 text-2xl font-bold text-gray-900">
          {motion.identifier && `[${motion.identifier}] `}{ordinance ? 'Ordenanza' : 'Moción'}
        </h1>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">{ordinance ? 'Resumen de la ordenanza' : 'Texto de la Moción'}</h2>
          <p className="mt-3 text-sm text-gray-600 whitespace-pre-wrap">{motion.text}</p>
          {motion.sources.filter((source) => source.kind === 'official_ordinance_pdf' && typeof source.local_url === 'string' && source.local_url.startsWith('/ordenanzas/2026/')).map((source, index) => (
            <div key={source.local_url as string} className="mt-4 flex flex-wrap gap-4 text-sm">
              <a href={source.local_url as string} target="_blank" rel="noopener noreferrer" className="font-medium text-blue-700 hover:underline">
                {index === 0 ? 'Ver documento completo en PDF ↗' : 'Ver otra copia del PDF ↗'}
              </a>
              {typeof source.url === 'string' && source.url.startsWith('https://') && (
                <a href={source.url} target="_blank" rel="noopener noreferrer" className="text-gray-600 hover:underline">Fuente oficial ↗</a>
              )}
            </div>
          ))}
        </div>

        <div className="space-y-4">
          <div className="rounded-lg border border-gray-200 bg-white p-6">
            <h2 className="text-lg font-semibold text-gray-900">Detalles</h2>
            <dl className="mt-3 space-y-3">
              {motion.workflow_status && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Estado</dt>
                  <dd className="mt-0.5 text-sm text-gray-900">{enumLabel(MOTION_WORKFLOW_STATUS_OPTIONS, motion.workflow_status)}</dd>
                </div>
              )}
              {motion.classification && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Clasificacion</dt>
                  <dd className="mt-0.5 text-sm text-gray-900">{enumLabel(MOTION_CLASSIFICATION_OPTIONS, motion.classification)}</dd>
                </div>
              )}
              <div>
                <dt className="text-xs font-medium uppercase text-gray-400">Organizacion</dt>
                <dd className="mt-0.5 text-sm text-gray-900">
                  <ResolvedName entityType="organizations" id={motion.organization_id} />
                </dd>
              </div>
              {motion.creator_id && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Creador</dt>
                  <dd className="mt-0.5 text-sm text-gray-900">
                    <ResolvedName entityType="people" id={motion.creator_id} />
                  </dd>
                </div>
              )}
              {motion.date && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Fecha</dt>
                  <dd className="mt-0.5 text-sm text-gray-900">{motion.date}</dd>
                </div>
              )}
              {motion.requirement && (
                <div>
                  <dt className="text-xs font-medium uppercase text-gray-400">Requerimiento</dt>
                  <dd className="mt-0.5 text-sm text-gray-900">{enumLabel(MOTION_REQUIREMENT_OPTIONS, motion.requirement)}</dd>
                </div>
              )}
            </dl>
          </div>
        </div>
      </div>
    </div>
  )
}
