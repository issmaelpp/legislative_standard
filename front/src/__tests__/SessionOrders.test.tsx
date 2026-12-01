import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import SessionDetail from '@/pages/sessions/SessionDetail'

const event = {
  id: 'orders-test', name: 'III° Sesión Ordinaria', start_date: '2026-04-15',
  classification: 'ordinary_session', status: 'finished',
  sources: [{ kind: 'session_orders_2026' }],
}
const blocks = [
  { id: 's', order_kind: 'session_order', text: 'Nota de vecinos', expediente: '006/26' },
  { id: 'a', order_kind: 'agenda', text: 'Despacho sobre alumbrado', despacho: '01/26' },
  { id: 'u', order_kind: 'unclassified', text: 'Continuación sin encabezado', is_fragment: true },
].map((block, index) => ({
  position: index + 1, section: 'sin_seccion_explicita',
  source: { image_file: 'imagen.jpg', image_id: 'img_001', block: { texto_ocr: 'Texto OCR de origen' } },
  ...block,
}))
vi.mock('@/lib/api', () => ({ default: { get: (url: string) => Promise.resolve({
  data: url.startsWith('/events/by-slug/') ? event : url.endsWith('/order-items') ? blocks : [],
}) } }))
afterEach(cleanup)

it('conserva las pestañas y separa los órdenes, sin los textos OCR', async () => {
  const user = userEvent.setup()
  render(<MemoryRouter initialEntries={['/sesiones/orders-test']}>
    <Routes><Route path="/sesiones/:id" element={<SessionDetail />} /></Routes>
  </MemoryRouter>)
  await screen.findByText(event.name)
  const tabs = screen.getAllByRole('tab')
  expect(tabs).toHaveLength(7)
  expect(tabs[1]).toHaveTextContent('Orden de sesión')
  expect(tabs[2]).toHaveTextContent('Orden del Dia')
  for (const name of ['Asistencia', 'Votaciones', 'Acta', 'Discursos']) {
    expect(screen.getByRole('tab', { name })).toBeInTheDocument()
  }
  await user.click(screen.getByRole('tab', { name: 'Orden de sesión' }))
  expect(await screen.findByText('Nota de vecinos')).toBeInTheDocument()
  expect(screen.getByText('Continuación sin encabezado')).toBeInTheDocument()
  expect(screen.queryByText('Origen y texto OCR')).not.toBeInTheDocument()
  expect(screen.queryByText(/Órdenes de 2026 cargados/)).not.toBeInTheDocument()
  await user.click(screen.getByRole('tab', { name: 'Orden del Dia' }))
  expect(screen.getByText('Despacho sobre alumbrado')).toBeInTheDocument()
  expect(screen.queryByText('Nota de vecinos')).not.toBeInTheDocument()
  expect(screen.queryByText('Continuación sin encabezado')).not.toBeInTheDocument()
  expect(screen.queryByText('Origen y texto OCR')).not.toBeInTheDocument()
  expect(screen.queryByText(/Órdenes de 2026 cargados/)).not.toBeInTheDocument()
})
