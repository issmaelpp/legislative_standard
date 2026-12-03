import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import SessionList from '@/pages/sessions/SessionList'
import SessionDetail from '@/pages/sessions/SessionDetail'
import { formatDate } from '@/lib/utils'

const event = {
  id: 'demo-session-2026-09-23', slug: 'demo-session-2026-09-23',
  name: 'XXIV° Sesión Ordinaria', start_date: '2026-09-23',
  classification: 'ordinary_session', status: 'finished', quorum_achieved: null,
  description: 'Reforma institucional y programas educativos.\n\nTemas tratados:\n• Primera lectura de la reforma municipal.',
  sources: [{ kind: 'official_session_news', related_data: 'demo' }],
  links: [{ url: 'https://www.concejodeliberantelibres.gob.ar/noticia?id=2026-09-23', note: 'Noticia oficial de la sesión' }],
}
vi.mock('@/lib/api', () => ({ default: { get: (url: string) => Promise.resolve({
  data: url === '/events/' ? [event] : url.startsWith('/events/by-slug/') ? event : [],
}) } }))
afterEach(cleanup)

it('muestra la noticia y el quórum no informado en el listado', async () => {
  render(<MemoryRouter><SessionList /></MemoryRouter>)
  await screen.findByText(event.name)
  expect(screen.getByText('Quórum: No informado')).toBeInTheDocument()
  expect(screen.getByRole('link', { name: /Leer noticia oficial/ })).toHaveAttribute('href', event.links[0].url)
  expect(screen.getByDisplayValue('Todas las clases')).toBeInTheDocument()
})

it('muestra los temas y la fuente en la ficha', async () => {
  render(<MemoryRouter initialEntries={['/sesiones/demo-session-2026-09-23']}>
    <Routes><Route path="/sesiones/:id" element={<SessionDetail />} /></Routes>
  </MemoryRouter>)
  await screen.findByText('Información publicada sobre la sesión')
  expect(screen.getByText(/Primera lectura de la reforma municipal/)).toBeInTheDocument()
  expect(screen.getByText('No informado')).toBeInTheDocument()
  expect(screen.queryByText(/ejemplos de demostración/)).not.toBeInTheDocument()
  expect(screen.getByRole('link', { name: /Leer la noticia completa/ })).toHaveAttribute('href', event.links[0].url)
})

it('interpreta las fechas sin hora como días del calendario local', () => {
  expect(formatDate('2026-04-08')).toBe(new Date(2026, 3, 8).toLocaleDateString('es-AR', {
    year: 'numeric', month: 'long', day: 'numeric',
  }))
})
