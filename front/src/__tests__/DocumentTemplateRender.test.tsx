import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import DocumentTemplateDetail from '@/pages/admin/DocumentTemplateDetail'

vi.mock('@/lib/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
  },
}))

vi.mock('sonner', () => ({
  toast: { error: vi.fn(), success: vi.fn() },
  Toaster: () => null,
}))

const mockApi = (await import('@/lib/api')).default

const mockTemplate = {
  id: 'template-test-1',
  name: 'Plantilla de Resolucion',
  description: 'Plantilla para resoluciones',
  template_type: 'resolution',
  content: 'Resolucion Nro {{tracking_number}} para {{citizen_name}}',
  is_active: true,
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
}

const mockRenderResponse = {
  rendered_content: 'Resolucion Nro NOTA-2026-0001 para Juan Perez',
  template_name: 'Plantilla de Resolucion',
  citizen_note_tracking: 'NOTA-2026-0001',
  unresolved_placeholders: [],
  source_type: 'note',
  source_id: 'test-note-1',
}

describe('DocumentTemplateDetail', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    ;(mockApi.get as ReturnType<typeof vi.fn>).mockResolvedValue({ data: mockTemplate })
  })

  it('renders template details', async () => {
    render(
      <MemoryRouter initialEntries={['/admin/plantillas/template-test-1']}>
        <Routes>
          <Route path="/admin/plantillas/:id" element={<DocumentTemplateDetail />} />
        </Routes>
      </MemoryRouter>
    )

    await waitFor(() => {
      expect(screen.getByText('Plantilla de Resolucion')).toBeTruthy()
      expect(screen.getByText(/Activa/)).toBeTruthy()
    })
  })

  it('shows render button and allows rendering', async () => {
    ;(mockApi.post as ReturnType<typeof vi.fn>).mockResolvedValue({ data: mockRenderResponse })

    render(
      <MemoryRouter initialEntries={['/admin/plantillas/template-test-1']}>
        <Routes>
          <Route path="/admin/plantillas/:id" element={<DocumentTemplateDetail />} />
        </Routes>
      </MemoryRouter>
    )

    await waitFor(() => {
      expect(screen.getByText('Renderizar')).toBeTruthy()
    })

    const renderBtn = screen.getByText('Renderizar')
    await userEvent.click(renderBtn)

    await waitFor(() => {
      expect(screen.getByText(/Seleccionar Nota Ciudadana/i)).toBeTruthy()
      expect(screen.getByText('Descargar PDF')).toBeTruthy()
    })
  })
})
