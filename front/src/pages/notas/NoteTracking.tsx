import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '@/lib/api'
import type { CitizenNoteTrackingRead } from '@/types'

export default function NoteTracking() {
  const navigate = useNavigate()
  const [trackingNumber, setTrackingNumber] = useState('')
  const [error, setError] = useState('')
  const [searching, setSearching] = useState(false)

  async function handleSearch() {
    const trimmed = trackingNumber.trim()
    if (!trimmed) {
      setError('Ingrese un numero de tracking')
      return
    }
    setError('')
    setSearching(true)
    try {
      await api.get<CitizenNoteTrackingRead>(`/notas/tracking/${trimmed}`)
      navigate(`/seguimiento/${trimmed}`)
    } catch {
      setError('No se encontro una nota con ese numero de tracking. Verifique el numero e intente nuevamente.')
    } finally {
      setSearching(false)
    }
  }

  return (
    <div className="flex min-h-[60vh] items-center justify-center px-4">
      <div className="w-full max-w-lg text-center">
        <h1 className="text-3xl font-bold text-gray-900">Seguimiento de Notas Ciudadanas</h1>
        <p className="mt-4 text-gray-500">
          Ingrese el numero de tracking que le entregaron en Recepcion para consultar el estado de su nota.
        </p>

        <div className="mt-8 flex gap-3">
          <input
            type="text"
            value={trackingNumber}
            onChange={(e) => setTrackingNumber(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') handleSearch() }}
            placeholder="Ej: NOTA-2026-0042"
            className="flex-1 rounded-lg border border-gray-300 px-4 py-3 text-sm shadow-sm focus:border-gray-500 focus:outline-none focus:ring-1 focus:ring-gray-500"
          />
          <button
            onClick={handleSearch}
            disabled={searching}
            className="rounded-lg bg-gray-900 px-6 py-3 text-sm font-medium text-white hover:bg-gray-800 disabled:opacity-50"
          >
            {searching ? 'Buscando...' : 'Consultar'}
          </button>
        </div>

        {error && (
          <div className="mt-4 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        <div className="mt-8 rounded-lg border border-gray-200 bg-gray-50 p-6 text-left">
          <h2 className="text-sm font-semibold text-gray-700">Informacion util</h2>
          <ul className="mt-2 space-y-2 text-sm text-gray-500">
            <li>El numero de tracking tiene el formato <strong>NOTA-YYYY-NNNN</strong> (ej: NOTA-2026-0042).</li>
            <li>Se lo entregaron al momento de presentar su nota en Recepcion del Concejo Deliberante.</li>
            <li>Si no recuerda su numero, comuniquese al <strong>3772-308480</strong> o acerquese a Madariaga 737.</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
