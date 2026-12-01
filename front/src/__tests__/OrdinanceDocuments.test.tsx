import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import OrdinanceSearch from '@/pages/ordinances/OrdinanceSearch'
import MotionDetail from '@/pages/motions/MotionDetail'

const motion = {
  id: 'official-ordinance-2026-1684', slug: 'ordenanza-1684-2026',
  identifier: '1684/26 C.D.', text: 'Construcción de nichos\n\nResumen de la norma.',
  date: '2026-05-06', classification: 'ordinance', workflow_status: 'passed', result: 'pass',
  sources: [{ kind: 'official_ordinance_pdf', local_url: '/ordenanzas/2026/2026_1684.pdf', url: 'https://drive.google.com/file/d/public-document/view' }],
}
vi.mock('@/lib/api', () => ({ default: { get: (url: string) => Promise.resolve({ data: url === '/motions/' ? [motion] : motion }) } }))
afterEach(cleanup)

it('enlaza el PDF y la ficha de la ordenanza desde el listado', async () => {
  render(<MemoryRouter><OrdinanceSearch /></MemoryRouter>)
  const pdf = await screen.findByRole('link', { name: 'Ver PDF ↗' })
  expect(pdf).toHaveAttribute('href', '/ordenanzas/2026/2026_1684.pdf')
  expect(screen.getByRole('link', { name: /Construcción de nichos/ })).toHaveAttribute('href', '/ordenanzas/ordenanza-1684-2026')
})

it('muestra resumen, PDF y origen en la ficha de ordenanza', async () => {
  render(<MemoryRouter initialEntries={['/ordenanzas/ordenanza-1684-2026']}>
    <Routes><Route path="/ordenanzas/:id" element={<MotionDetail ordinance />} /></Routes>
  </MemoryRouter>)
  await screen.findByRole('heading', { name: '[1684/26 C.D.] Ordenanza' })
  expect(screen.getByRole('heading', { name: 'Resumen de la ordenanza' })).toBeInTheDocument()
  expect(screen.getByRole('link', { name: /Ver documento completo/ })).toHaveAttribute('href', '/ordenanzas/2026/2026_1684.pdf')
  expect(screen.getByRole('link', { name: /Volver a Ordenanzas/ })).toHaveAttribute('href', '/ordenanzas')
})
