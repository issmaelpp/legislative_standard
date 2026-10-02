from enum import Enum


class PersonGender(str, Enum):
    """Art. Reglamento: Identidad de genero del legislador."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class OrganizationClassification(str, Enum):
    """Popolo organization classification."""
    LEGISLATURE = "legislature"
    EXECUTIVE = "executive"
    GOVERNMENT = "government"
    COMMITTEE = "committee"
    PARTY = "party"


class AreaClassification(str, Enum):
    COUNTRY = "country"
    REGION = "region"
    PROVINCE = "province"
    STATE = "state"
    DISTRICT = "district"
    MUNICIPALITY = "municipality"
    CITY = "city"
    OTHER = "other"


class MotionClassification(str, Enum):
    """Art. 38-42, 51-52 Reglamento Interno CD."""
    ORDINANCE = "ordinance"
    RESOLUTION = "resolution"
    DECLARATION = "declaration"
    COMMUNICATION = "communication"
    PROCEDURAL = "procedural"

    def subtypes(self):
        """Art. 53, 56, 60, 64: subtipos para motions procedimentales."""
        if self != MotionClassification.PROCEDURAL:
            return []
        return [
            "adjourn", "recess", "open_debate", "close_debate",
            "proceed_to_agenda", "privilege", "postpone",
            "refer_to_committee", "resolve_into_committee",
            "resolve_into_committee_of_the_whole", "suspend_rules",
            "preference", "on_the_table", "reconsideration",
        ]


class MotionRequirement(str, Enum):
    """Art. 3, 53.11, 55, 59, 63, 65, 98, 102."""
    SIMPLE_MAJORITY = "simple_majority"
    ABSOLUTE_MAJORITY = "absolute_majority"
    TWO_THIRDS = "two_thirds"
    UNANIMITY = "unanimity"
    DOUBLE_READING = "double_reading"


class MotionResult(str, Enum):
    PASS = "pass"
    FAIL = "fail"


class EventClassification(str, Enum):
    """Art. 11-14, 28, 69, 103."""
    ORDINARY_SESSION = "ordinary_session"
    EXTRAORDINARY_SESSION = "extraordinary_session"
    SPECIAL_SESSION = "special_session"
    PREPARATORY_SESSION = "preparatory_session"
    PUBLIC_SESSION = "public_session"
    SECRET_SESSION = "secret_session"
    COMMITTEE_OF_THE_WHOLE = "committee_of_the_whole"
    INTERPELLATION = "interpellation"


class EventStatus(str, Enum):
    """Art. 10, 75, 83, 111."""
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"
    CANCELLED = "cancelled"
    SUSPENDED = "suspended"
    NO_QUORUM = "no_quorum"


class VoteOption(str, Enum):
    """Art. 95, 97: Toda votacion se reduce a afirmativa o negativa."""
    YES = "yes"
    NO = "no"
    ABSENT = "absent"


class VoteEventClassification(str, Enum):
    """Art. 95."""
    NOMINAL = "nominal"
    BY_SIGN = "by_sign"


class PostRole(str, Enum):
    """Art. 16-22, 27, 31."""
    PRESIDENT = "president"
    VICE_PRESIDENT = "vice_president"
    MEMBER = "member"
    SECRETARY = "secretary"
    DEPUTY_SECRETARY = "deputy_secretary"
    COMMITTEE_CHAIR = "committee_chair"
    COMMITTEE_SECRETARY = "committee_secretary"
    RAPPORTEUR = "rapporteur"
    MAYOR = "mayor"
    STAFF = "staff"


class MembershipRole(str, Enum):
    """Art. 27, 31, 32."""
    PRESIDENT = "president"
    SECRETARY = "secretary"
    MEMBER = "member"
    RAPPORTEUR = "rapporteur"
    RAPPORTEUR_MINORITY = "rapporteur_minority"


class SpeechType(str, Enum):
    """Art. 66-74, 89-94, 103-105."""
    SPEECH = "speech"
    INTERJECTION = "interjection"
    SCENE = "scene"
    NARRATIVE = "narrative"
    QUESTION = "question"
    ANSWER = "answer"


class SpeechRole(str, Enum):
    """Art. 17, 66, 104."""
    PRESIDENT = "president"
    RAPPORTEUR = "rapporteur"
    RAPPORTEUR_MINORITY = "rapporteur_minority"
    AUTHOR = "author"
    MEMBER = "member"
    MAYOR = "mayor"
    SECRETARY = "secretary"


class ContactDetailType(str, Enum):
    ADDRESS = "address"
    EMAIL = "email"
    URL = "url"
    TEXT = "text"
    VOICE = "voice"
    FAX = "fax"
    CELL = "cell"
    VIDEO = "video"
    PAGER = "pager"
    TEXTPHONE = "textphone"


class LegislativeStageEnum(str, Enum):
    """Art. 72-73, 98, Carta Organica Art. 55."""
    GENERAL = "general"
    PARTICULAR = "particular"
    FIRST_READING = "first_reading"
    SECOND_READING = "second_reading"


class CommitteeReportClassification(str, Enum):
    """Art. 31, 32."""
    MAJORITY = "majority"
    MINORITY = "minority"
    UNANIMOUS = "unanimous"


class CommitteeReportRecommendation(str, Enum):
    FAVORABLE = "favorable"
    UNFAVORABLE = "unfavorable"
    WITH_MODIFICATIONS = "with_modifications"


class AgendaItemClassification(str, Enum):
    """Art. 77-81, 86."""
    COMMUNICATION = "communication"
    COMMITTEE_REPORT = "committee_report"
    PETITION = "petition"
    PROJECT = "project"
    DEBATE_ITEM = "debate_item"


class AttendanceStatus(str, Enum):
    """Art. 7-9, 20.1."""
    PRESENT = "present"
    ABSENT_WITH_NOTICE = "absent_with_notice"
    ABSENT_WITHOUT_NOTICE = "absent_without_notice"
    ABSENT_WITH_PERMISSION = "absent_with_permission"
    ABSENT_WITHOUT_PERMISSION = "absent_without_permission"


class MinutesApprovalStatus(str, Enum):
    """Art. 76."""
    PENDING = "pending"
    APPROVED = "approved"
    APPROVED_WITH_CORRECTIONS = "approved_with_corrections"


class MotionWorkflowStatus(str, Enum):
    """Art. 46-49, 74: Tramite legislativo completo."""
    INTRODUCED = "introduced"
    SECONDED = "seconded"
    IN_COMMITTEE = "in_committee"
    REPORTED = "reported"
    IN_DEBATE_GENERAL = "in_debate_general"
    IN_DEBATE_PARTICULAR = "in_debate_particular"
    PASSED = "passed"
    REJECTED = "rejected"
    TRANSMITTED = "transmitted"
    ENACTED = "enacted"
    VETOED = "vetoed"


class CitizenNoteStatus(str, Enum):
    """Flujo de una nota ciudadana segun proceso del Concejo Deliberante.
    
    Flujo cronologico documentado en docs/entrevista.md:
    - L300-320: Recepcion sella nota con fecha, hora, quien entrego y telefono
    - L325-340: Presidencia analiza las notas antes de enviarlas a Secretaria
    - L340-355: Secretaria (Fabian Hachen) arma el Orden del Dia
    - L355-370: Viernes 11 AM cierre de Orden del Dia
    - L370-390: Martes sesion, se tratan las notas
    - L390-410: Derivacion a comision (Com A o Com B) despues de la sesion
    - L410-430: Miercoles/jueves comision emite despacho con recomendacion
    - L430-450: Martes siguiente votacion en recinto
    - L450-470: Aprobacion y emision de resolucion
    - L470-500: Derivacion al DEM (impresa y firmada) con constancia de recepcion"""
    RECEIVED = "received"        # Recien ingresada en Recepcion (L300-320)
    IN_PRESIDENCY = "in_presidency"  # En Presidencia para analisis (L325-340)
    IN_SECRETARIAT = "in_secretariat"  # En Secretaria para armar Orden del Dia (L340-355)
    IN_AGENDA = "in_agenda"      # En el Orden del Dia, esperando sesion (L355-370)
    IN_SESSION = "in_session"   # Tratandose en el recinto (L370-390)
    IN_COMMITTEE = "in_committee"  # Derivada a comision (L390-410)
    DISPATCHED = "dispatched"   # Despachada por comision con recomendacion (L410-430)
    IN_VOTING = "in_voting"     # En recinto para votacion final (L430-450)
    RESOLVED = "resolved"       # Resuelta favorablemente (L450-470)
    REJECTED = "rejected"       # Rechazada en votacion
    ARCHIVED = "archived"       # Archivada (sin curso, ya resuelta por otra via)
    DERIVED_TO_DEM = "derived_to_dem"  # Derivada al DEM para ejecucion (L470-500)
    COMPLETED = "completed"     # Proceso cerrado (constancia de recepcion del DEM recibida)


class DocumentTemplateType(str, Enum):
    """Tipos de plantillas de documentos legislativos segun Reglamento Interno."""
    RESOLUTION = "resolution"      # Plantilla para Resoluciones (Art. 40)
    ORDINANCE = "ordinance"        # Plantilla para Ordenanzas (Art. 39)
    COMMUNICATION = "communication"  # Plantilla para Comunicaciones (Art. 42)
    DECLARATION = "declaration"    # Plantilla para Declaraciones (Art. 41)
    AGENDA = "agenda"              # Plantilla para Orden del Dia


class SignatureStatus(str, Enum):
    """Estado de firma digital tecnica para actas y documentos generados.
    
    La firma digital con validez legal (Ley 25.506) se habilita
    con la reforma de la Carta Organica (CR-1/CR-2).
    """
    UNSIGNED = "unsigned"
    SIGNED = "signed"
    COUNTERSIGNED = "countersigned"


class CommunicationType(str, Enum):
    """Tipos de comunicaciones oficiales al DEM."""
    ORDINANCE_TRANSMISSION = "ordinance_transmission"
    NOTE_DERIVATION = "note_derivation"
    REPORT_REQUEST = "report_request"
    OTHER = "other"


class CommunicationStatus(str, Enum):
    """Estados de una comunicacion oficial."""
    DRAFT = "draft"
    SENT = "sent"
    RECEIVED = "received"
