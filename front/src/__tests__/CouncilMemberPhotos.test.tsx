import { afterEach, describe, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import CouncilMemberList from '@/pages/council-members/CouncilMemberList'
import CouncilMemberDetail from '@/pages/council-members/CouncilMemberDetail'

const person = {
  id: 'demo-person-vischi', slug: 'demo-vischi', name: 'Oscar Jorge Vischi',
  honorific_prefix: 'Abogado', image: '/demo/concejales/vischi.png',
}

const cuevas = {
  id: 'demo-person-cuevas', slug: 'demo-cuevas', name: 'Marcelo José Cuevas',
  honorific_prefix: 'Contador', summary: 'Concejal del Concejo Deliberante.',
}
const organizations = [
  { id: 'demo-org-concejo', name: 'Concejo Deliberante', classification: 'legislature' },
  { id: 'demo-org-com-leg', name: 'Comisión de Legislación, Hacienda y Obras Públicas', classification: 'committee' },
  { id: 'demo-political-party-pj', name: 'Partido Justicialista (PJ)', classification: 'party', identifiers: [{ scheme: 'political_entity_type', identifier: 'party' }] },
  { id: 'demo-political-alliance-limpiar', name: 'Limpiar Corrientes', classification: 'party', identifiers: [{ scheme: 'political_entity_type', identifier: 'alliance' }] },
]
const memberships = [
  { id: 'vischi-council', person_id: person.id, organization_id: 'demo-org-concejo', post_id: 'demo-post-vischi', sources: [{ kind: 'official_council_term', start_year: 2025, end_year: 2029, url: 'https://munired.mcypcorrientes.gob.ar/municipios-de-corrientes/paso-de-los-libres' }] },
  { id: 'cuevas-council', person_id: cuevas.id, organization_id: 'demo-org-concejo', sources: [{ kind: 'official_council_term', start_year: 2023, end_year: 2027, url: 'https://munired.mcypcorrientes.gob.ar/municipios-de-corrientes/paso-de-los-libres' }] },
  { id: 'cuevas-committee', person_id: cuevas.id, organization_id: 'demo-org-com-leg' },
  { id: 'cuevas-party', person_id: cuevas.id, organization_id: 'demo-political-party-pj' },
  { id: 'cuevas-alliance', person_id: cuevas.id, organization_id: 'demo-political-alliance-limpiar' },
]

vi.mock('@/lib/api', () => ({
  default: {
    get: (url: string, options?: { params?: { person_id?: string } }) => {
      let data: unknown = []
      if (url === '/people/') data = [person, cuevas]
      else if (url.startsWith('/people/by-slug/')) data = url.endsWith('demo-cuevas') ? cuevas : person
      else if (url === '/organizations/') data = organizations
      else if (url === '/posts/') data = [{ id: 'demo-post-vischi', role: 'president', label: 'Presidente' }]
      else if (url === '/memberships/') data = options?.params?.person_id ? memberships.filter((member) => member.person_id === options.params?.person_id) : memberships
      else if (url.startsWith('/organizations/')) data = organizations.find((org) => url.endsWith(org.id))
      return Promise.resolve({ data })
    },
  },
}))

afterEach(cleanup)

describe('Fotos en las rutas públicas de Concejales', () => {
  it.each(['/concejales', '/concejales/demo-vischi'])(
    'muestra la foto en %s y ofrece iniciales si no carga', async (path) => {
      render(
        <MemoryRouter initialEntries={[path]}>
          <Routes>
            <Route path="/concejales" element={<CouncilMemberList />} />
            <Route path="/concejales/:id" element={<CouncilMemberDetail />} />
          </Routes>
        </MemoryRouter>,
      )
      const photo = await screen.findByRole('img', { name: 'Foto de Oscar Jorge Vischi' })
      expect(photo).toHaveAttribute('src', '/demo/concejales/vischi.png')
      if (path === '/concejales') {
        expect(photo.closest('a')).toHaveAttribute('href', '/concejales/demo-vischi')
        expect(await screen.findByText('Mandato 2025–2029')).toBeInTheDocument()
        expect(screen.getAllByRole('heading', { level: 3 }).map((heading) => heading.textContent))
          .toEqual(['Oscar Jorge Vischi', 'Marcelo José Cuevas'])
      } else {
        expect(await screen.findByText('2025–2029')).toBeInTheDocument()
        expect(screen.queryByText('Asunción')).not.toBeInTheDocument()
        expect(screen.queryByText('Finalización prevista')).not.toBeInTheDocument()
        expect(screen.getByRole('link', { name: 'Fuente: Gobierno de Corrientes' })).toHaveAttribute('href', 'https://munired.mcypcorrientes.gob.ar/municipios-de-corrientes/paso-de-los-libres')
      }
      fireEvent.error(photo)
      expect(screen.getByLabelText('Sin foto de Oscar Jorge Vischi')).toHaveTextContent('OV')
    },
  )
})

it('clasifica comisiones y afiliaciones por organización y muestra la profesión', async () => {
  render(
    <MemoryRouter initialEntries={['/concejales/demo-cuevas']}>
      <Routes><Route path="/concejales/:id" element={<CouncilMemberDetail />} /></Routes>
    </MemoryRouter>,
  )
  await screen.findByRole('heading', { name: 'Contador Marcelo José Cuevas' })
  const affiliation = screen.getByRole('heading', { name: 'Afiliacion politica' }).closest('section')!
  const committees = screen.getByRole('heading', { name: 'Comisiones' }).closest('section')!
  expect(await within(affiliation).findByText('Partido Justicialista (PJ)')).toBeInTheDocument()
  expect(within(affiliation).getByText('Limpiar Corrientes')).toBeInTheDocument()
  expect(within(affiliation).queryByText(/Comisión/)).not.toBeInTheDocument()
  expect(await within(committees).findByText('Comisión de Legislación, Hacienda y Obras Públicas')).toBeInTheDocument()
  expect(within(committees).queryByText('Partido Justicialista (PJ)')).not.toBeInTheDocument()
  const profile = screen.getByRole('heading', { name: 'Perfil' }).closest('section')!
  expect(within(profile).getByText('Contador')).toBeInTheDocument()
  expect(within(profile).getByText('Concejal del Concejo Deliberante.')).toBeInTheDocument()
  expect(screen.getByText('2023–2027')).toBeInTheDocument()
  expect(screen.queryByText(/fecha exacta pendiente/)).not.toBeInTheDocument()
})
