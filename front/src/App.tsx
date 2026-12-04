import { lazy } from 'react'
import { BrowserRouter, Routes, Route, Navigate, useParams } from 'react-router-dom'
import { Toaster } from 'sonner'
import { AuthProvider } from '@/hooks'
import PublicLayout from '@/components/layout/PublicLayout'
import DashboardLayout from '@/components/layout/DashboardLayout'
import ProtectedRoute from '@/components/ProtectedRoute'
import AdminRoute from '@/components/AdminRoute'
import ErrorBoundary from '@/components/shared/ErrorBoundary'
import NotFound from '@/pages/NotFound'

const HomePage = lazy(() => import('@/pages/Home'))
const LoginPage = lazy(() => import('@/pages/Login'))
const RegisterPage = lazy(() => import('@/pages/Register'))
const PeopleList = lazy(() => import('@/pages/people/PeopleList'))
const PersonDetail = lazy(() => import('@/pages/people/PersonDetail'))
const OrganizationList = lazy(() => import('@/pages/organizations/OrganizationList'))
const OrganizationDetail = lazy(() => import('@/pages/organizations/OrganizationDetail'))
const VoteEventList = lazy(() => import('@/pages/vote-events/VoteEventList'))
const VoteEventDetail = lazy(() => import('@/pages/vote-events/VoteEventDetail'))
const MotionList = lazy(() => import('@/pages/motions/MotionList'))
const MotionDetail = lazy(() => import('@/pages/motions/MotionDetail'))
const SessionList = lazy(() => import('@/pages/sessions/SessionList'))
const SessionDetail = lazy(() => import('@/pages/sessions/SessionDetail'))
const AreaList = lazy(() => import('@/pages/areas/AreaList'))
const AreaDetail = lazy(() => import('@/pages/areas/AreaDetail'))
const PostList = lazy(() => import('@/pages/posts/PostList'))
const PostDetail = lazy(() => import('@/pages/posts/PostDetail'))
const OrdinanceSearch = lazy(() => import('@/pages/ordinances/OrdinanceSearch'))
const CouncilMemberList = lazy(() => import('@/pages/council-members/CouncilMemberList'))
const CouncilMemberDetail = lazy(() => import('@/pages/council-members/CouncilMemberDetail'))
const Dashboard = lazy(() => import('@/pages/admin/Dashboard'))
const AdminUsers = lazy(() => import('@/pages/admin/Users'))
const PeopleManage = lazy(() => import('@/pages/admin/people/PeopleManage'))
const OrganizationsManage = lazy(() => import('@/pages/admin/organizations/OrganizationsManage'))
const MotionsManage = lazy(() => import('@/pages/admin/motions/MotionsManage'))
const EventsManage = lazy(() => import('@/pages/admin/events/EventsManage'))
const VoteEventsManage = lazy(() => import('@/pages/admin/vote-events/VoteEventsManage'))
const AreasManage = lazy(() => import('@/pages/admin/areas/AreasManage'))
const PostsManage = lazy(() => import('@/pages/admin/posts/PostsManage'))
const MembershipsManage = lazy(() => import('@/pages/admin/memberships/MembershipsManage'))
const SpeechesManage = lazy(() => import('@/pages/admin/speeches/SpeechesManage'))
const LegislativeStages = lazy(() => import('@/pages/admin/LegislativeStages'))
const CommitteeReports = lazy(() => import('@/pages/admin/CommitteeReports'))
const AgendaItems = lazy(() => import('@/pages/admin/AgendaItems'))
const Attendance = lazy(() => import('@/pages/admin/Attendance'))
const Minutes = lazy(() => import('@/pages/admin/Minutes'))
const CitizenNotes = lazy(() => import('@/pages/admin/CitizenNotes'))
const CitizenNoteForm = lazy(() => import('@/pages/admin/CitizenNoteForm'))
const CitizenNoteDetail = lazy(() => import('@/pages/admin/CitizenNoteDetail'))
const DocumentTemplates = lazy(() => import('@/pages/admin/DocumentTemplates'))
const DocumentTemplateForm = lazy(() => import('@/pages/admin/DocumentTemplateForm'))
const DocumentTemplateDetail = lazy(() => import('@/pages/admin/DocumentTemplateDetail'))
const Communications = lazy(() => import('@/pages/admin/Communications'))
const NoteTracking = lazy(() => import('@/pages/notas/NoteTracking'))
const NoteTrackingResult = lazy(() => import('@/pages/notas/NoteTrackingResult'))
const OpenData = lazy(() => import('@/pages/open-data/OpenData'))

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
