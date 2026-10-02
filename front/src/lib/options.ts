export interface SelectOption {
  value: string
  label: string
}

export function enumLabel(options: SelectOption[], value?: string | null, fallback = '-'): string {
  if (!value) return fallback
  const opt = options.find((o) => o.value === value)
  return opt ? opt.label : value
}

export const GENDER_OPTIONS: SelectOption[] = [
  { value: 'male', label: 'Masculino' },
  { value: 'female', label: 'Femenino' },
  { value: 'other', label: 'Otro' },
]

export const ORG_CLASSIFICATION_OPTIONS: SelectOption[] = [
  { value: 'legislature', label: 'Legislatura' },
  { value: 'executive', label: 'Ejecutivo' },
  { value: 'government', label: 'Gobierno' },
  { value: 'committee', label: 'Comision' },
  { value: 'party', label: 'Partido' },
]

export const AREA_CLASSIFICATION_OPTIONS: SelectOption[] = [
  { value: 'country', label: 'Pais' },
  { value: 'region', label: 'Region' },
  { value: 'province', label: 'Provincia' },
  { value: 'state', label: 'Estado' },
  { value: 'district', label: 'Distrito' },
  { value: 'municipality', label: 'Municipio' },
  { value: 'city', label: 'Ciudad' },
  { value: 'other', label: 'Otro' },
]

export const ROLE_OPTIONS: SelectOption[] = [
  { value: 'president', label: 'Presidente' },
  { value: 'vice_president', label: 'Vicepresidente' },
  { value: 'secretary', label: 'Secretario' },
  { value: 'deputy_secretary', label: 'Pro-Secretario' },
  { value: 'member', label: 'Miembro' },
  { value: 'committee_chair', label: 'Presidente de Comision' },
  { value: 'committee_secretary', label: 'Secretario de Comision' },
  { value: 'rapporteur', label: 'Miembro Informante' },
  { value: 'rapporteur_minority', label: 'Miembro Informante en Minoria' },
  { value: 'mayor', label: 'Intendente' },
  { value: 'staff', label: 'Empleado' },
]

export const MOTION_CLASSIFICATION_OPTIONS: SelectOption[] = [
  { value: 'ordinance', label: 'Proyecto de Ordenanza' },
  { value: 'resolution', label: 'Proyecto de Resolucion' },
  { value: 'declaration', label: 'Proyecto de Declaracion' },
  { value: 'communication', label: 'Proyecto de Comunicacion' },
  { value: 'procedural', label: 'Mocion de Procedimiento' },
]

export const MOTION_REQUIREMENT_OPTIONS: SelectOption[] = [
  { value: 'simple_majority', label: 'Mayoria Simple' },
  { value: 'absolute_majority', label: 'Mayoria Absoluta' },
  { value: 'two_thirds', label: 'Dos Tercios' },
  { value: 'unanimity', label: 'Unanimidad' },
  { value: 'double_reading', label: 'Doble Lectura' },
]

export const RESULT_OPTIONS: SelectOption[] = [
  { value: 'pass', label: 'Aprobado' },
  { value: 'fail', label: 'Rechazado' },
]

export const EVENT_CLASSIFICATION_OPTIONS: SelectOption[] = [
  { value: 'ordinary_session', label: 'Sesion Ordinaria' },
  { value: 'extraordinary_session', label: 'Sesion Extraordinaria' },
  { value: 'special_session', label: 'Sesion Especial' },
  { value: 'preparatory_session', label: 'Sesion Preparatoria' },
  { value: 'public_session', label: 'Sesion Publica' },
  { value: 'secret_session', label: 'Sesion Secreta' },
  { value: 'committee_of_the_whole', label: 'Comision Plenaria' },
  { value: 'interpellation', label: 'Interpelacion' },
]

export const EVENT_STATUS_OPTIONS: SelectOption[] = [
  { value: 'scheduled', label: 'Programada' },
  { value: 'in_progress', label: 'En Curso' },
  { value: 'finished', label: 'Finalizada' },
  { value: 'cancelled', label: 'Cancelada' },
  { value: 'suspended', label: 'Suspendida' },
  { value: 'no_quorum', label: 'Sin Quorum' },
]

export const VOTE_EVENT_CLASSIFICATION_OPTIONS: SelectOption[] = [
  { value: 'nominal', label: 'Nominal (viva voz)' },
  { value: 'by_sign', label: 'Por Signos (mano alzada)' },
]

export const VOTE_OPTION_OPTIONS: SelectOption[] = [
  { value: 'yes', label: 'Afirmativo' },
  { value: 'no', label: 'Negativo' },
  { value: 'absent', label: 'Ausente' },
]

export const SPEECH_ROLE_OPTIONS: SelectOption[] = [
  { value: 'president', label: 'Presidente' },
  { value: 'rapporteur', label: 'Miembro Informante' },
  { value: 'rapporteur_minority', label: 'Miembro Informante en Minoria' },
  { value: 'author', label: 'Autor del Proyecto' },
  { value: 'member', label: 'Concejal' },
  { value: 'secretary', label: 'Secretario' },
  { value: 'mayor', label: 'Intendente' },
]

export const SPEECH_TYPE_OPTIONS: SelectOption[] = [
  { value: 'speech', label: 'Discurso' },
  { value: 'interjection', label: 'Interrupcion' },
  { value: 'question', label: 'Pregunta' },
  { value: 'answer', label: 'Respuesta' },
  { value: 'scene', label: 'Escena' },
  { value: 'narrative', label: 'Narrativa' },
]

export const LEGISLATIVE_STAGE_OPTIONS: SelectOption[] = [
  { value: 'general', label: 'General' },
  { value: 'particular', label: 'Particular' },
  { value: 'first_reading', label: 'Primera Lectura' },
  { value: 'second_reading', label: 'Segunda Lectura' },
]

export const COMMITTEE_REPORT_CLASSIFICATION_OPTIONS: SelectOption[] = [
  { value: 'majority', label: 'Mayoria' },
  { value: 'minority', label: 'Minoria' },
  { value: 'unanimous', label: 'Unanime' },
]

export const COMMITTEE_REPORT_RECOMMENDATION_OPTIONS: SelectOption[] = [
  { value: 'favorable', label: 'Favorable' },
  { value: 'unfavorable', label: 'Desfavorable' },
  { value: 'with_modifications', label: 'Con Modificaciones' },
]

export const AGENDA_ITEM_CLASSIFICATION_OPTIONS: SelectOption[] = [
  { value: 'communication', label: 'Comunicacion' },
  { value: 'committee_report', label: 'Dictamen de Comision' },
  { value: 'petition', label: 'Peticion' },
  { value: 'project', label: 'Proyecto' },
  { value: 'debate_item', label: 'Punto de Debate' },
]

export const ATTENDANCE_STATUS_OPTIONS: SelectOption[] = [
  { value: 'present', label: 'Presente' },
  { value: 'absent_with_notice', label: 'Ausente con aviso' },
  { value: 'absent_without_notice', label: 'Ausente sin aviso' },
  { value: 'absent_with_permission', label: 'Ausente con permiso' },
  { value: 'absent_without_permission', label: 'Ausente sin permiso' },
]

export const MINUTES_APPROVAL_STATUS_OPTIONS: SelectOption[] = [
  { value: 'pending', label: 'Pendiente' },
  { value: 'approved', label: 'Aprobada' },
  { value: 'approved_with_corrections', label: 'Aprobada con correcciones' },
]

export const MOTION_WORKFLOW_STATUS_OPTIONS: SelectOption[] = [
  { value: 'introduced', label: 'Presentada' },
  { value: 'seconded', label: 'Apoyada' },
  { value: 'in_committee', label: 'En Comision' },
  { value: 'reported', label: 'Dictaminada' },
  { value: 'in_debate_general', label: 'En Debate General' },
  { value: 'in_debate_particular', label: 'En Debate Particular' },
  { value: 'passed', label: 'Aprobada' },
  { value: 'rejected', label: 'Rechazada' },
  { value: 'transmitted', label: 'Transmitida' },
  { value: 'enacted', label: 'Promulgada' },
  { value: 'vetoed', label: 'Vetada' },
]

export const CONTACT_TYPE_OPTIONS: SelectOption[] = [
  { value: 'address', label: 'Direccion' },
  { value: 'email', label: 'Email' },
  { value: 'url', label: 'Sitio web' },
  { value: 'text', label: 'Texto' },
  { value: 'voice', label: 'Telefono' },
  { value: 'fax', label: 'Fax' },
  { value: 'cell', label: 'Celular' },
  { value: 'video', label: 'Video' },
  { value: 'pager', label: 'Buscapie' },
  { value: 'textphone', label: 'Telefono de texto' },
]

export const CITIZEN_NOTE_STATUS_OPTIONS: SelectOption[] = [
  { value: '', label: 'Todos los estados' },
  { value: 'received', label: 'Recibida' },
  { value: 'in_presidency', label: 'En Presidencia' },
  { value: 'in_secretariat', label: 'En Secretaria' },
  { value: 'in_agenda', label: 'En Orden del Dia' },
  { value: 'in_session', label: 'En Sesion' },
  { value: 'in_committee', label: 'En Comision' },
  { value: 'dispatched', label: 'Despachada' },
  { value: 'in_voting', label: 'En Votacion' },
  { value: 'resolved', label: 'Resuelta' },
  { value: 'rejected', label: 'Rechazada' },
  { value: 'archived', label: 'Archivada' },
  { value: 'derived_to_dem', label: 'Derivada al DEM' },
  { value: 'completed', label: 'Completada' },
]

export const DOCUMENT_TEMPLATE_TYPE_OPTIONS: SelectOption[] = [
  { value: '', label: 'Todos los tipos' },
  { value: 'resolution', label: 'Resolucion' },
  { value: 'ordinance', label: 'Ordenanza' },
  { value: 'communication', label: 'Comunicacion' },
  { value: 'declaration', label: 'Declaracion' },
  { value: 'agenda', label: 'Orden del Dia' },
]
