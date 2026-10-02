import { z } from 'zod'

const optionalString = z.string().optional().default('')

const fkField = z.string().optional().default('')

export const personSchema = z.object({
  name: z.string().min(1, 'El nombre es obligatorio').max(500),
  email: optionalString,
  given_name: z.string().max(200).optional().default(''),
  family_name: z.string().max(200).optional().default(''),
  gender: optionalString,
  birth_date: optionalString,
  pronouns: z.string().max(100).optional().default(''),
  image: optionalString,
  summary: optionalString,
  biography: optionalString,
})
export type PersonFormValues = z.infer<typeof personSchema>

export const organizationSchema = z.object({
  name: z.string().min(1, 'El nombre es obligatorio').max(500),
  classification: optionalString,
  parent_id: fkField,
  area_id: fkField,
  founding_date: optionalString,
  dissolution_date: optionalString,
  image: optionalString,
  abstract: z.string().max(2000).optional().default(''),
  description: z.string().max(10000).optional().default(''),
})
export type OrganizationFormValues = z.infer<typeof organizationSchema>

export const postSchema = z.object({
  label: z.string().min(1, 'La etiqueta es obligatoria').max(500),
  other_label: z.string().max(500).optional().default(''),
  role: optionalString,
  organization_id: z.string().min(1, 'La organizacion es obligatoria'),
  area_id: fkField,
  start_date: optionalString,
  end_date: optionalString,
})
export type PostFormValues = z.infer<typeof postSchema>

export const areaSchema = z.object({
  name: z.string().min(1, 'El nombre es obligatorio').max(500),
  identifier: optionalString,
  classification: optionalString,
  parent_id: fkField,
  geometry: z.string().optional().default(''),
})
export type AreaFormValues = z.infer<typeof areaSchema>

export const membershipSchema = z.object({
  person_id: z.string().min(1, 'La persona es obligatoria'),
  organization_id: z.string().min(1, 'La organizacion es obligatoria'),
  label: z.string().max(500).optional().default(''),
  role: optionalString,
  post_id: fkField,
  on_behalf_of_id: fkField,
  area_id: fkField,
  start_date: optionalString,
  end_date: optionalString,
})
export type MembershipFormValues = z.infer<typeof membershipSchema>

export const motionSchema = z.object({
  organization_id: z.string().min(1, 'La organizacion es obligatoria'),
  text: z.string().min(1, 'El texto es obligatorio').max(10000),
  identifier: optionalString,
  creator_id: fkField,
  classification: optionalString,
  date: optionalString,
  requirement: optionalString,
  result: optionalString,
})
export type MotionFormValues = z.infer<typeof motionSchema>

export const eventSchema = z.object({
  name: z.string().min(1, 'El nombre es obligatorio').max(500),
  classification: optionalString,
  status: optionalString,
  location: optionalString,
  start_date: optionalString,
  end_date: optionalString,
  organization_id: fkField,
  parent_id: fkField,
  description: z.string().max(10000).optional().default(''),
})
export type EventFormValues = z.infer<typeof eventSchema>

export const voteEventSchema = z.object({
  identifier: optionalString,
  motion_id: fkField,
  organization_id: fkField,
  classification: optionalString,
  result: optionalString,
  start_date: optionalString,
  end_date: optionalString,
})
export type VoteEventFormValues = z.infer<typeof voteEventSchema>

export const legislativeStageSchema = z.object({
  motion_id: z.string().min(1, 'La mocion es obligatoria'),
  stage: z.string().min(1, 'La etapa es obligatoria'),
  article_number: optionalString,
  vote_event_id: fkField,
  result: optionalString,
  date: optionalString,
})
export type LegislativeStageFormValues = z.infer<typeof legislativeStageSchema>

export const committeeReportSchema = z.object({
  organization_id: z.string().min(1, 'La organizacion es obligatoria'),
  motion_id: z.string().min(1, 'La mocion es obligatoria'),
  classification: z.string().min(1, 'La clasificacion es obligatoria'),
  recommendation: z.string().min(1, 'La recomendacion es obligatoria'),
  rapporteur_id: fkField,
  text: z.string().max(10000).optional().default(''),
  date_submitted: optionalString,
  deadline_date: optionalString,
  notification_date: optionalString,
  extension_granted: z.boolean().optional().default(false),
})
export type CommitteeReportFormValues = z.infer<typeof committeeReportSchema>

export const agendaItemSchema = z.object({
  event_id: z.string().min(1, 'El evento es obligatorio'),
  order: z.preprocess(
    (val) => (val === '' || val === undefined || val === null ? undefined : Number(val)),
    z.number().int().min(0, 'El orden debe ser >= 0')
  ),
  classification: z.string().min(1, 'La clasificacion es obligatoria'),
  motion_id: fkField,
  has_committee_report: z.boolean(),
  note: z.string().max(2000).optional().default(''),
})
export type AgendaItemFormValues = z.infer<typeof agendaItemSchema>

export const speechSchema = z.object({
  text: optionalString,
  event_id: fkField,
  speaker_id: fkField,
  role: optionalString,
  attribution_text: z.string().max(500).optional().default(''),
  audience_id: fkField,
  audio: optionalString,
  video: optionalString,
  title: optionalString,
  type: optionalString,
  position: z.preprocess(
    (val) => (val === '' || val === undefined || (typeof val === 'number' && isNaN(val)) ? undefined : Number(val)),
    z.number().int().positive().optional()
  ),
  date: optionalString,
})
export type SpeechFormValues = z.infer<typeof speechSchema>
