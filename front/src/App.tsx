import { BrowserRouter, Routes, Route, Navigate, useParams } from 'react-router-dom'
import { Toaster } from 'sonner'
import { AuthProvider } from '@/hooks'
import PublicLayout from '@/components/layout/PublicLayout'
import DashboardLayout from '@/components/layout/DashboardLayout'
import ProtectedRoute from '@/components/ProtectedRoute'
import AdminRoute from '@/components/AdminRoute'
import ErrorBoundary from '@/components/shared/ErrorBoundary'
import HomePage from '@/pages/Home'
import LoginPage from '@/pages/Login'
import RegisterPage from '@/pages/Register'
import NotFound from '@/pages/NotFound'
import PeopleList from '@/pages/people/PeopleList'
import PersonDetail from '@/pages/people/PersonDetail'
import OrganizationList from '@/pages/organizations/OrganizationList'
import OrganizationDetail from '@/pages/organizations/OrganizationDetail'
import VoteEventList from '@/pages/vote-events/VoteEventList'
import VoteEventDetail from '@/pages/vote-events/VoteEventDetail'
import MotionList from '@/pages/motions/MotionList'
import MotionDetail from '@/pages/motions/MotionDetail'
import SessionList from '@/pages/sessions/SessionList'
import SessionDetail from '@/pages/sessions/SessionDetail'
import AreaList from '@/pages/areas/AreaList'
import AreaDetail from '@/pages/areas/AreaDetail'
import PostList from '@/pages/posts/PostList'
import PostDetail from '@/pages/posts/PostDetail'
import OrdinanceSearch from '@/pages/ordinances/OrdinanceSearch'
import CouncilMemberList from '@/pages/council-members/CouncilMemberList'
import CouncilMemberDetail from '@/pages/council-members/CouncilMemberDetail'
import Dashboard from '@/pages/admin/Dashboard'
import AdminUsers from '@/pages/admin/Users'
import PeopleManage from '@/pages/admin/people/PeopleManage'
import OrganizationsManage from '@/pages/admin/organizations/OrganizationsManage'
import MotionsManage from '@/pages/admin/motions/MotionsManage'
import EventsManage from '@/pages/admin/events/EventsManage'
import VoteEventsManage from '@/pages/admin/vote-events/VoteEventsManage'
import AreasManage from '@/pages/admin/areas/AreasManage'
import PostsManage from '@/pages/admin/posts/PostsManage'
import MembershipsManage from '@/pages/admin/memberships/MembershipsManage'
import SpeechesManage from '@/pages/admin/speeches/SpeechesManage'
import LegislativeStages from './pages/admin/LegislativeStages'
import CommitteeReports from './pages/admin/CommitteeReports'
import AgendaItems from './pages/admin/AgendaItems'
import Attendance from './pages/admin/Attendance'
import Minutes from './pages/admin/Minutes'
import CitizenNotes from '@/pages/admin/CitizenNotes'
import CitizenNoteForm from '@/pages/admin/CitizenNoteForm'
import CitizenNoteDetail from '@/pages/admin/CitizenNoteDetail'
import DocumentTemplates from '@/pages/admin/DocumentTemplates'
import DocumentTemplateForm from '@/pages/admin/DocumentTemplateForm'
import DocumentTemplateDetail from '@/pages/admin/DocumentTemplateDetail'
import Communications from '@/pages/admin/Communications'
import NoteTracking from '@/pages/notas/NoteTracking'
import NoteTrackingResult from '@/pages/notas/NoteTrackingResult'
import OpenData from '@/pages/open-data/OpenData'

function RedirectTo({ to }: { to: string }) {
  const { id } = useParams<{ id?: string }>()
  const target = id ? `${to}/${id}` : to
  return <Navigate to={target} replace />
}

export default function App() {
  return (
    <ErrorBoundary>
      <Toaster richColors position="top-right" />
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<PublicLayout />}>
              <Route index element={<HomePage />} />
              <Route path="ingresar" element={<LoginPage />} />
              <Route path="registrarse" element={<RegisterPage />} />
              <Route path="personas" element={<PeopleList />} />
              <Route path="personas/:id" element={<PersonDetail />} />
              <Route path="organizaciones" element={<OrganizationList />} />
              <Route path="organizaciones/:id" element={<OrganizationDetail />} />
              <Route path="votaciones" element={<VoteEventList />} />
              <Route path="votaciones/:id" element={<VoteEventDetail />} />
              <Route path="mociones" element={<MotionList />} />
              <Route path="mociones/:id" element={<MotionDetail />} />
              <Route path="eventos" element={<Navigate to="/sesiones" replace />} />
              <Route path="eventos/:id" element={<RedirectTo to="/sesiones" />} />
              <Route path="sesiones" element={<SessionList />} />
              <Route path="sesiones/:id" element={<SessionDetail />} />
              <Route path="areas" element={<AreaList />} />
              <Route path="areas/:id" element={<AreaDetail />} />
              <Route path="cargos" element={<PostList />} />
              <Route path="cargos/:id" element={<PostDetail />} />
              <Route path="concejales" element={<CouncilMemberList />} />
              <Route path="concejales/:id" element={<CouncilMemberDetail />} />
              <Route path="ordenanzas" element={<OrdinanceSearch />} />
              <Route path="ordenanzas/:id" element={<MotionDetail ordinance />} />
              <Route path="seguimiento" element={<NoteTracking />} />
              <Route path="seguimiento/:tracking" element={<NoteTrackingResult />} />
              <Route path="datos-abiertos" element={<OpenData />} />

              {/* Redirects from old URLs to new Spanish slugs */}
              <Route path="login" element={<Navigate to="/ingresar" replace />} />
              <Route path="register" element={<Navigate to="/registrarse" replace />} />
              <Route path="people/:id" element={<RedirectTo to="/personas" />} />
              <Route path="people" element={<Navigate to="/personas" replace />} />
              <Route path="organizations/:id" element={<RedirectTo to="/organizaciones" />} />
              <Route path="organizations" element={<Navigate to="/organizaciones" replace />} />
              <Route path="vote-events/:id" element={<RedirectTo to="/votaciones" />} />
              <Route path="vote-events" element={<Navigate to="/votaciones" replace />} />
              <Route path="motions/:id" element={<RedirectTo to="/mociones" />} />
              <Route path="motions" element={<Navigate to="/mociones" replace />} />
              <Route path="events/:id" element={<RedirectTo to="/eventos" />} />
              <Route path="events" element={<Navigate to="/eventos" replace />} />
              <Route path="sessions/:id" element={<RedirectTo to="/sesiones" />} />
              <Route path="sessions" element={<Navigate to="/sesiones" replace />} />
              <Route path="posts/:id" element={<RedirectTo to="/cargos" />} />
              <Route path="posts" element={<Navigate to="/cargos" replace />} />

              <Route path="*" element={<NotFound />} />
            </Route>

            <Route element={<ProtectedRoute />}>
              <Route element={<AdminRoute />}>
                <Route element={<DashboardLayout />}>
                  <Route path="admin" element={<Dashboard />} />
                  <Route path="admin/usuarios" element={<AdminUsers />} />
                  <Route path="admin/personas" element={<PeopleManage />} />
                  <Route path="admin/organizaciones" element={<OrganizationsManage />} />
                  <Route path="admin/mociones" element={<MotionsManage />} />
                  <Route path="admin/sesiones" element={<EventsManage />} />
                  <Route path="admin/votaciones" element={<VoteEventsManage />} />
                  <Route path="admin/areas" element={<AreasManage />} />
                  <Route path="admin/cargos" element={<PostsManage />} />
                  <Route path="admin/membresias" element={<MembershipsManage />} />
                  <Route path="admin/discursos" element={<SpeechesManage />} />
                  <Route path="admin/etapas" element={<LegislativeStages />} />
                  <Route path="admin/dictamenes" element={<CommitteeReports />} />
                  <Route path="admin/orden-del-dia" element={<AgendaItems />} />
                  <Route path="admin/asistencia" element={<Attendance />} />
                  <Route path="admin/actas" element={<Minutes />} />
                  <Route path="admin/notas" element={<CitizenNotes />} />
                  <Route path="admin/notas/nueva" element={<CitizenNoteForm />} />
                  <Route path="admin/notas/:id" element={<CitizenNoteDetail />} />
                  <Route path="admin/notas/:id/editar" element={<CitizenNoteForm />} />
                  <Route path="admin/plantillas" element={<DocumentTemplates />} />
                  <Route path="admin/plantillas/nueva" element={<DocumentTemplateForm />} />
                  <Route path="admin/plantillas/:id" element={<DocumentTemplateDetail />} />
                  <Route path="admin/plantillas/:id/editar" element={<DocumentTemplateForm />} />
                  <Route path="admin/comunicaciones" element={<Communications />} />

                  {/* Redirects from old admin URLs to new Spanish slugs */}
                  <Route path="admin/users" element={<Navigate to="/admin/usuarios" replace />} />
                  <Route path="admin/people" element={<Navigate to="/admin/personas" replace />} />
                  <Route path="admin/organizations" element={<Navigate to="/admin/organizaciones" replace />} />
                  <Route path="admin/posts" element={<Navigate to="/admin/cargos" replace />} />
                  <Route path="admin/memberships" element={<Navigate to="/admin/membresias" replace />} />
                  <Route path="admin/motions" element={<Navigate to="/admin/mociones" replace />} />
                  <Route path="admin/events" element={<Navigate to="/admin/sesiones" replace />} />
                  <Route path="admin/vote-events" element={<Navigate to="/admin/votaciones" replace />} />
                  <Route path="admin/speeches" element={<Navigate to="/admin/discursos" replace />} />
                  <Route path="admin/legislative-stages" element={<Navigate to="/admin/etapas" replace />} />
                  <Route path="admin/committee-reports" element={<Navigate to="/admin/dictamenes" replace />} />
                  <Route path="admin/agenda-items" element={<Navigate to="/admin/orden-del-dia" replace />} />
                  <Route path="admin/attendance" element={<Navigate to="/admin/asistencia" replace />} />
                  <Route path="admin/minutes" element={<Navigate to="/admin/actas" replace />} />
                </Route>
              </Route>
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ErrorBoundary>
  )
}
