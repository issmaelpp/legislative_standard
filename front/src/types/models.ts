export interface Person {
  id: string
  name: string
  family_name?: string | null
  given_name?: string | null
  additional_name?: string | null
  honorific_prefix?: string | null
  honorific_suffix?: string | null
  patronymic_name?: string | null
  sort_name?: string | null
  email?: string | null
  gender?: string | null
  birth_date?: string | null
  death_date?: string | null
  image?: string | null
  summary?: string | null
  biography?: string | null
  national_identity?: string | null
  pronouns?: string | null
  other_names: Array<Record<string, unknown>>
  identifiers: Array<Record<string, unknown>>
  contact_details: Array<Record<string, unknown>>
  links: Array<Record<string, unknown>>
  images: Array<Record<string, unknown>>
  sources: Array<Record<string, unknown>>
  slug?: string | null
  created_at: string
  updated_at: string
}

export interface PersonCreate {
  name: string
  family_name?: string | null
  given_name?: string | null
  email?: string | null
  gender?: string | null
  birth_date?: string | null
  image?: string | null
  summary?: string | null
  biography?: string | null
  pronouns?: string | null
}

export interface PersonPatch {
  name?: string | null
  family_name?: string | null
  given_name?: string | null
  email?: string | null
  gender?: string | null
  birth_date?: string | null
  image?: string | null
  summary?: string | null
  biography?: string | null
  pronouns?: string | null
}

export interface Organization {
  id: string
  name: string
  classification?: string | null
  parent_id?: string | null
  area_id?: string | null
  founding_date?: string | null
  dissolution_date?: string | null
  quorum_threshold?: number | null
  image?: string | null
  abstract?: string | null
  description?: string | null
  other_names: Array<Record<string, unknown>>
  identifiers: Array<Record<string, unknown>>
  contact_details: Array<Record<string, unknown>>
  links: Array<Record<string, unknown>>
  sources: Array<Record<string, unknown>>
  slug?: string | null
  created_at: string
  updated_at: string
}

export interface OrganizationCreate {
  name: string
  classification?: string | null
  parent_id?: string | null
  area_id?: string | null
  founding_date?: string | null
  dissolution_date?: string | null
  quorum_threshold?: number | null
  image?: string | null
  abstract?: string | null
  description?: string | null
}

export interface Area {
  id: string
  name: string
  identifier?: string | null
  classification?: string | null
  parent_id?: string | null
  geometry?: Record<string, unknown> | null
  sources: Array<Record<string, unknown>>
  created_at: string
  updated_at: string
}

export interface AreaCreate {
  name: string
  identifier?: string | null
  classification?: string | null
  parent_id?: string | null
  geometry?: Record<string, unknown> | null
  sources?: Array<Record<string, unknown>> | null
}

export interface Post {
  id: string
  label: string
  other_label?: string | null
  role?: string | null
  organization_id: string
  area_id?: string | null
  start_date?: string | null
  end_date?: string | null
  contact_details: Array<Record<string, unknown>>
  links: Array<Record<string, unknown>>
  sources: Array<Record<string, unknown>>
  created_at: string
  updated_at: string
}

export interface PostCreate {
  label: string
  other_label?: string | null
  role?: string | null
  organization_id: string
  area_id?: string | null
  start_date?: string | null
  end_date?: string | null
}

export interface Membership {
  id: string
  label?: string | null
  role?: string | null
  person_id: string
  organization_id: string
  post_id?: string | null
  on_behalf_of_id?: string | null
  area_id?: string | null
  start_date?: string | null
  end_date?: string | null
  contact_details: Array<Record<string, unknown>>
  links: Array<Record<string, unknown>>
  sources: Array<Record<string, unknown>>
  created_at: string
  updated_at: string
}

export interface MembershipCreate {
  label?: string | null
  role?: string | null
  person_id: string
  organization_id: string
  post_id?: string | null
  on_behalf_of_id?: string | null
  area_id?: string | null
  start_date?: string | null
  end_date?: string | null
}

export interface Motion {
  id: string
  organization_id: string
  legislative_session_id?: string | null
  creator_id?: string | null
  text: string
  identifier?: string | null
  classification?: string | null
  date?: string | null
  requirement?: string | null
  result?: string | null
  workflow_status?: string | null
  sources: Array<Record<string, unknown>>
  slug?: string | null
  created_at: string
  updated_at: string
}

export interface MotionCreate {
  organization_id: string
  text: string
  identifier?: string | null
  creator_id?: string | null
  classification?: string | null
  date?: string | null
  requirement?: string | null
  result?: string | null
  workflow_status?: string | null
}

export interface MotionPatch {
  organization_id?: string | null
  text?: string | null
  identifier?: string | null
  creator_id?: string | null
  classification?: string | null
  date?: string | null
  requirement?: string | null
  result?: string | null
  workflow_status?: string | null
}

export interface Event {
  id: string
  name: string
  description?: string | null
  classification?: string | null
  start_date?: string | null
  end_date?: string | null
  status?: string | null
  location?: string | null
  organization_id?: string | null
  parent_id?: string | null
  quorum_achieved?: boolean | null
  members_present_at_opening?: number | null
  stream_url?: string | null
  recording_url?: string | null
  identifiers: Array<Record<string, unknown>>
  attendees: Array<string>
  links: Array<Record<string, unknown>>
  sources: Array<Record<string, unknown>>
  slug?: string | null
  created_at: string
  updated_at: string
}

export interface EventCreate {
  name: string
  description?: string | null
  classification?: string | null
  start_date?: string | null
  end_date?: string | null
  status?: string | null
  location?: string | null
  organization_id?: string | null
  parent_id?: string | null
  quorum_achieved?: boolean | null
  members_present_at_opening?: number | null
  stream_url?: string | null
  recording_url?: string | null
}

export interface EventPatch {
  name?: string | null
  description?: string | null
  classification?: string | null
  start_date?: string | null
  end_date?: string | null
  status?: string | null
  location?: string | null
  organization_id?: string | null
  parent_id?: string | null
  quorum_achieved?: boolean | null
  members_present_at_opening?: number | null
  stream_url?: string | null
  recording_url?: string | null
}

export interface VoteEvent {
  id: string
  identifier?: string | null
  motion_id?: string | null
  organization_id?: string | null
  legislative_session_id?: string | null
  start_date?: string | null
  end_date?: string | null
  classification?: string | null
  result?: string | null
  group_results?: Array<Record<string, unknown>> | null
  counts: Array<Record<string, unknown>>
  sources: Array<Record<string, unknown>>
  created_at: string
  updated_at: string
}

export interface VoteEventCreate {
  identifier?: string | null
  motion_id?: string | null
  organization_id?: string | null
  start_date?: string | null
  end_date?: string | null
  classification?: string | null
  result?: string | null
}

export interface Vote {
  id: string
  vote_event_id: string
  voter_id?: string | null
  option: string
  group?: string | null
  role?: string | null
  pair_id?: string | null
  weight?: number | null
  sources: Array<Record<string, unknown>>
  created_at: string
  updated_at: string
}

export interface VoteCreate {
  voter_id?: string | null
  option: string
  group?: string | null
  role?: string | null
  pair_id?: string | null
  weight?: number | null
}

export interface Count {
  id: string
  vote_event_id: string
  option: string
  value: number
  group_id?: string | null
  sources: Array<Record<string, unknown>>
  created_at: string
  updated_at: string
}

export interface CountCreate {
  vote_event_id: string
  option: string
  value: number
  group_id?: string | null
  sources?: Array<Record<string, unknown>> | null
}

export interface Speech {
  id: string
  text?: string | null
  event_id?: string | null
  speaker_id?: string | null
  role?: string | null
  attribution_text?: string | null
  audience_id?: string | null
  audio?: string | null
  video?: string | null
  title?: string | null
  type?: string | null
  position?: number | null
  date?: string | null
  sources: Array<Record<string, unknown>>
  created_at: string
  updated_at: string
}

export interface SpeechCreate {
  text?: string | null
  event_id?: string | null
  speaker_id?: string | null
  role?: string | null
  attribution_text?: string | null
  audience_id?: string | null
  audio?: string | null
  video?: string | null
  title?: string | null
  type?: string | null
  position?: number | null
  date?: string | null
}

export interface LegislativeStage {
  id: string
  motion_id: string
  stage: string
  article_number?: string | null
  vote_event_id?: string | null
  result?: string | null
  date?: string | null
  created_at: string
  updated_at: string
}

export interface LegislativeStageCreate {
  motion_id: string
  stage: string
  article_number?: string | null
  vote_event_id?: string | null
  result?: string | null
  date?: string | null
}

export interface LegislativeStageRead {
  id: string
  motion_id: string
  stage: string
  article_number?: string | null
  vote_event_id?: string | null
  result?: string | null
  date?: string | null
  created_at: string
  updated_at: string
}

export interface CommitteeReport {
  id: string
  organization_id: string
  motion_id: string
  text?: string | null
  classification: string
  recommendation: string
  rapporteur_id?: string | null
  date_submitted?: string | null
  deadline_date?: string | null
  notification_date?: string | null
  extension_granted: boolean
  created_at: string
  updated_at: string
}

export interface CommitteeReportCreate {
  organization_id: string
  motion_id: string
  text?: string | null
  classification: string
  recommendation: string
  rapporteur_id?: string | null
  date_submitted?: string | null
  deadline_date?: string | null
}

export interface CommitteeReportRead {
  id: string
  organization_id: string
  motion_id: string
  text?: string | null
  classification: string
  recommendation: string
  rapporteur_id?: string | null
  date_submitted?: string | null
  deadline_date?: string | null
  created_at: string
  updated_at: string
}

export interface AgendaItem {
  id: string
  event_id: string
  order: number
  classification: string
  motion_id?: string | null
  has_committee_report: boolean
  note?: string | null
  created_at: string
  updated_at: string
}

export interface AgendaItemCreate {
  event_id: string
  order: number
  classification: string
  motion_id?: string | null
  has_committee_report: boolean
  note?: string | null
}

export interface AgendaItemRead {
  id: string
  event_id: string
  order: number
  classification: string
  motion_id?: string | null
  has_committee_report: boolean
  note?: string | null
  created_at: string
  updated_at: string
}

export interface AttendanceRecord {
  id: string
  event_id: string
  person_id: string
  status: string
  justification?: string | null
  arrived_at?: string | null
  left_at?: string | null
  created_at: string
  updated_at: string
}

export interface AttendanceRecordCreate {
  event_id: string
  person_id: string
  status: string
  justification?: string | null
  arrived_at?: string | null
  left_at?: string | null
}

export interface AttendanceRecordRead {
  id: string
  event_id: string
  person_id: string
  status: string
  justification?: string | null
  arrived_at?: string | null
  left_at?: string | null
  created_at: string
  updated_at: string
}

export interface Minutes {
  id: string
  event_id: string
  text?: string | null
  approval_status: string
  approved_at_event_id?: string | null
  recorded_by_id?: string | null
  content_hash?: string | null
  signature_status: string
  signed_by_id?: string | null
  signed_at?: string | null
  countersigned_by_id?: string | null
  countersigned_at?: string | null
  created_at: string
  updated_at: string
}

export interface MinutesCreate {
  event_id: string
  text?: string | null
  approval_status: string
  approved_at_event_id?: string | null
  recorded_by_id?: string | null
}

export interface MinutesRead {
  id: string
  event_id: string
  text?: string | null
  approval_status: string
  approved_at_event_id?: string | null
  recorded_by_id?: string | null
  content_hash?: string | null
  signature_status: string
  signed_by_id?: string | null
  signed_at?: string | null
  countersigned_by_id?: string | null
  countersigned_at?: string | null
  created_at: string
  updated_at: string
}

export interface MinutesPatch {
  text?: string | null
  approval_status?: string | null
}

export interface MinutesVersion {
  id: string
  minutes_id: string
  text?: string | null
  approval_status_snapshot: string
  edited_by_id?: string | null
  change_summary?: string | null
  created_at: string
  updated_at: string
}

export interface CitizenNote {
  id: string
  tracking_number: string
  citizen_name: string
  citizen_phone?: string | null
  citizen_document?: string | null
  delivered_by_name?: string | null
  text: string
  status: CitizenNoteStatus
  is_urgent: boolean
  received_at?: string | null
  received_by_id?: string | null
  organization_id: string
  motion_id?: string | null
  event_id?: string | null
  agenda_item_id?: string | null
  committee_organization_id?: string | null
  resolution_text?: string | null
  resolution_date?: string | null
  derived_to_dem: boolean
  derived_date?: string | null
  derived_area?: string | null
  internal_notes?: string | null
  created_at: string
  updated_at: string
}

export interface CitizenNoteCreate {
  citizen_name: string
  text: string
  citizen_phone?: string | null
  citizen_document?: string | null
  delivered_by_name?: string | null
  is_urgent?: boolean | null
  received_at?: string | null
  received_by_id?: string | null
  organization_id: string
  motion_id?: string | null
  event_id?: string | null
  agenda_item_id?: string | null
  committee_organization_id?: string | null
  resolution_text?: string | null
  resolution_date?: string | null
  derived_to_dem?: boolean | null
  derived_date?: string | null
  derived_area?: string | null
  internal_notes?: string | null
}

export interface CitizenNotePatch {
  citizen_name?: string | null
  text?: string | null
  citizen_phone?: string | null
  citizen_document?: string | null
  delivered_by_name?: string | null
  status?: CitizenNoteStatus | null
  is_urgent?: boolean | null
  received_at?: string | null
  received_by_id?: string | null
  motion_id?: string | null
  event_id?: string | null
  agenda_item_id?: string | null
  committee_organization_id?: string | null
  resolution_text?: string | null
  resolution_date?: string | null
  derived_to_dem?: boolean | null
  derived_date?: string | null
  derived_area?: string | null
  internal_notes?: string | null
}

export type CitizenNoteStatus =
  | 'received'
  | 'in_presidency'
  | 'in_secretariat'
  | 'in_agenda'
  | 'in_session'
  | 'in_committee'
  | 'dispatched'
  | 'in_voting'
  | 'resolved'
  | 'rejected'
  | 'archived'
  | 'derived_to_dem'
  | 'completed'

export interface CitizenNoteTimelineEntry {
  status: CitizenNoteStatus
  changed_at: string
}

export interface CitizenNoteTrackingRead {
  tracking_number: string
  status: CitizenNoteStatus
  text: string
  is_urgent: boolean
  received_at?: string | null
  resolution_text?: string | null
  resolution_date?: string | null
  derived_to_dem: boolean
  timeline: CitizenNoteTimelineEntry[]
}

export interface DocumentTemplate {
  id: string
  name: string
  description?: string | null
  template_type: DocumentTemplateType
  content: string
  is_active: boolean
  created_by_id?: string | null
  created_at: string
  updated_at: string
}

export interface DocumentTemplateCreate {
  name: string
  description?: string | null
  template_type: DocumentTemplateType
  content: string
  is_active?: boolean | null
}

export interface DocumentTemplatePatch {
  name?: string | null
  description?: string | null
  template_type?: DocumentTemplateType | null
  content?: string | null
  is_active?: boolean | null
}

export type DocumentTemplateType =
  | 'resolution'
  | 'ordinance'
  | 'communication'
  | 'declaration'
  | 'agenda'

export interface TemplateRenderRequest {
  citizen_note_id?: string | null
  motion_id?: string | null
}

export interface TemplateRenderResponse {
  rendered_content: string
  template_name: string
  citizen_note_tracking?: string | null
  motion_identifier?: string | null
  unresolved_placeholders: string[]
  source_type?: string | null
  source_id?: string | null
}

export interface GeneratedDocument {
  id: string
  template_id: string
  citizen_note_id?: string | null
  motion_id?: string | null
  document_identifier?: string | null
  rendered_text: string
  content_hash?: string | null
  signature_status: string
  signed_by_id?: string | null
  signed_at?: string | null
  countersigned_by_id?: string | null
  countersigned_at?: string | null
  rendered_by_id?: string | null
  created_at: string
  updated_at: string
}

export type CommunicationType =
  | 'ordinance_transmission'
  | 'note_derivation'
  | 'report_request'
  | 'other'

export type CommunicationStatus = 'draft' | 'sent' | 'received'

export interface OfficialCommunication {
  id: string
  identifier?: string | null
  comm_type: CommunicationType
  motion_id?: string | null
  citizen_note_id?: string | null
  content: string
  status: CommunicationStatus
  issued_at?: string | null
  issued_by_id?: string | null
  sent_at?: string | null
  recipient?: string | null
  received_at?: string | null
  received_by_name?: string | null
  receipt_reference?: string | null
  notes?: string | null
  created_at: string
  updated_at: string
}
