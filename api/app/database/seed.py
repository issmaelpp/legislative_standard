from sqlmodel import Session, select
from sqlalchemy.orm import Session as OrmSession

from app.db import engine, init_db
from app.models.area import Area
from app.models.organization import Organization
from app.models.person import Person
from app.models.post import Post
from app.models.membership import Membership
from app.models.motion import Motion
from app.models.event import Event
from app.models.vote_event import VoteEvent
from app.models.vote import Vote
from app.models.count import Count
from app.models.speech import Speech
from app.models.legislative_stage import LegislativeStage
from app.models.committee_report import CommitteeReport
from app.models.agenda_item import AgendaItem
from app.models.attendance import AttendanceRecord
from app.models.minutes import Minutes
from app.models.citizen_note import CitizenNote
from app.models.document_template import DocumentTemplate

RECINTO = "Recinto Presidente Arturo Frondizi, Concejo Deliberante, Madariaga 737"
CONCEJALES = [
    "person-vischi", "person-bonpland", "person-nunez", "person-almeida",
    "person-vera", "person-fernandez", "person-cuevas", "person-arias",
    "person-bares", "person-baldi", "person-danuzzo", "person-barboza",
    "person-espinoza",
]

MOTIONS_BY_SESSION = {
    "event-sesion-02-2026": ["motion-1"],
    "event-sesion-03-2026": ["motion-2"],
    "event-sesion-04-2026": ["motion-3", "motion-8"],
    "event-sesion-05-2026": ["motion-9"],
    "event-sesion-06-2026": ["motion-4", "motion-10"],
    "event-sesion-07-2026": ["motion-5"],
    "event-sesion-08-2026": ["motion-6"],
    "event-sesion-09-2026": ["motion-7"],
    "event-sesion-10-2026": ["motion-12"],
    "event-sesion-11-2026": ["motion-13", "motion-14"],
    "event-sesion-12-2026": ["motion-11"],
    "event-sesion-13-2026": ["motion-15", "motion-16"],
}

# Dictámenes sembrados: uno por cada moción.
COMMITTEE_REPORT_MOTION_IDS = {f"motion-{i}" for i in range(1, 17)}

# (con aviso, sin aviso, con permiso) por sesión ordinaria.
ABSENCE_PATTERNS = {
    "event-sesion-02-2026": (["person-danuzzo"], ["person-espinoza"], ["person-vera"]),
    "event-sesion-03-2026": (["person-arias", "person-cuevas"], [], ["person-baldi"]),
    "event-sesion-04-2026": (["person-fernandez"], ["person-barboza"], ["person-bares"]),
    "event-sesion-05-2026": (["person-nunez"], [], []),
    "event-sesion-06-2026": (["person-vera"], ["person-almeida"], ["person-fernandez"]),
    "event-sesion-07-2026": (["person-cuevas", "person-bares"], ["person-barboza"], []),
    "event-sesion-08-2026": (["person-danuzzo"], [], ["person-espinoza"]),
    "event-sesion-09-2026": (["person-arias"], ["person-baldi"], ["person-nunez"]),
    "event-sesion-10-2026": ([], [], []),
    "event-sesion-11-2026": (["person-barboza"], ["person-vera"], ["person-fernandez"]),
    "event-sesion-12-2026": (["person-almeida"], [], ["person-bares"]),
    "event-sesion-13-2026": (["person-espinoza", "person-danuzzo"], [], []),
}


def _absent_person_ids(event_id: str) -> set[str]:
    notices, withouts, permissions = ABSENCE_PATTERNS.get(event_id, ([], [], []))
    return set(notices) | set(withouts) | set(permissions)


def _present_count(event_id: str) -> int:
    return len(CONCEJALES) - len(_absent_person_ids(event_id))


def _vote_option_by_person(event_id: str) -> dict[str, str]:
    """Ausentes según asistencia; entre presentes, mayoría yes (hasta 2 no)."""
    absent = _absent_person_ids(event_id)
    present = [pid for pid in CONCEJALES if pid not in absent]
    n_no = 2 if len(present) >= 3 else (1 if len(present) >= 2 else 0)
    no_set = set(present[-n_no:]) if n_no else set()
    options = {}
    for pid in CONCEJALES:
        if pid in absent:
            options[pid] = "absent"
        elif pid in no_set:
            options[pid] = "no"
        else:
            options[pid] = "yes"
    return options


# Fechas y descripciones de las 12 sesiones ordinarias 2026.
# El 3er valor es members_present_at_opening (= concejales menos ausencias).
SESSION_DATES = [
    ("2026-04-08", "II Sesion Ordinaria", _present_count("event-sesion-02-2026"), "Aprobacion de actas, ingreso de asuntos de vecinos e instituciones, conformacion de las comisiones de trabajo del periodo legislativo."),
    ("2026-04-15", "III Sesion Ordinaria", _present_count("event-sesion-03-2026"), "Tratamiento de expedientes de vecinos e instituciones, proyectos y despachos de comisiones permanentes."),
    ("2026-04-22", "IV Sesion Ordinaria", _present_count("event-sesion-04-2026"), "Aprobacion de la declaracion de Emergencia Sanitaria Local y tratamiento de iniciativas de mejora urbana y comunitaria."),
    ("2026-04-29", "V Sesion Ordinaria", _present_count("event-sesion-05-2026"), "Adhesion a la Ley Provincial N 6243 de proteccion de las personas mayores y otras iniciativas de interes comunitario."),
    ("2026-05-06", "VI Sesion Ordinaria", _present_count("event-sesion-06-2026"), "Autorizacion de 200 nichos en el Cementerio de la Santa Cruz y creacion del Programa Municipal de Recoleccion y Gestion de Colillas de Cigarrillos."),
    ("2026-05-13", "VII Sesion Ordinaria", _present_count("event-sesion-07-2026"), "Tratamiento de expedientes vinculados al parque automotor municipal, asistencia comunitaria y reconocimientos institucionales."),
    ("2026-05-20", "VIII Sesion Ordinaria", _present_count("event-sesion-08-2026"), "Ingreso del proyecto de reforma parcial de la Carta Organica Municipal y tratamiento del Boleto Estudiantil Gratuito."),
    ("2026-05-27", "IX Sesion Ordinaria", _present_count("event-sesion-09-2026"), "Aprobacion del proyecto para regular la circulacion de Vehiculos de Movilidad Personal (VMP) y otros despachos de comision."),
    ("2026-06-03", "X Sesion Ordinaria", _present_count("event-sesion-10-2026"), "Aprobacion de iniciativas en defensa del Servicio Meteorologico Nacional y en conmemoracion del movimiento Ni Una Menos."),
    ("2026-06-10", "XI Sesion Ordinaria", _present_count("event-sesion-11-2026"), "Aprobacion de la denominacion de un espacio publico y pedido de creacion de una oficina de la DIPNA en la ciudad."),
    ("2026-06-17", "XII Sesion Ordinaria", _present_count("event-sesion-12-2026"), "Ingreso del proyecto para el izamiento permanente de la Bandera Nacional y declaracion de Interes Municipal de El Museo del Guara."),
    ("2026-06-24", "XIII Sesion Ordinaria", _present_count("event-sesion-13-2026"), "Aprobacion por unanimidad de la creacion del Banco Solidario de Medicamentos y Declaracion de Interes al proyecto Red Nacional de Acompanamiento a la Mujer de Embarazo Vulnerable."),
]


def _seed_data(session: OrmSession):
    """Internal function that performs all seeding operations on the given session."""
    _seed_areas(session)
    _seed_organizations(session)
    _seed_posts(session)
    _seed_persons(session)
    _seed_memberships(session)
    _seed_motions(session)
    _seed_events(session)
    motions_by_session = _seed_agenda_items(session)
    _seed_committee_reports(session)
    motion_to_ve_id = _seed_vote_events(session, motions_by_session)
    _seed_legislative_stages(session, motion_to_ve_id)
    _seed_attendance(session)
    _seed_minutes(session)
    _seed_speeches(session)
    _seed_citizen_notes(session)
    _seed_document_templates(session)
    print("Siembra completada con datos reales del Concejo Deliberante de Paso de los Libres!")


def _seed_areas(session: OrmSession):
    if session.exec(select(Area).where(Area.id == "area-plibres")).first():
        print("  Areas ya existen, omitiendo.")
        return

    area_plibres = Area(
        id="area-plibres",
        name="Paso de los Libres",
        classification="municipality",
        identifier="PLB",
        geometry={"type": "Point", "coordinates": [-57.087, -29.715]},
        sources=[],
    )
    session.add(area_plibres)

    barrios = [
        ("area-2", "Centro", -57.088, -29.717),
        ("area-3", "Barrio Las Flores", -57.080, -29.710),
        ("area-4", "Barrio Santa Rosa", -57.092, -29.720),
        ("area-5", "Barrio Catamarca", -57.075, -29.718),
        ("area-6", "Barrio Chaquito", -57.095, -29.713),
        ("area-7", "Barrio Lujan", -57.083, -29.722),
        ("area-8", "Barrio Monte Verde", -57.078, -29.708),
        ("area-9", "Barrio Caa Guazu", -57.070, -29.725),
        ("area-10", "Barrio 132 Viviendas", -57.090, -29.730),
        ("area-11", "Barrio 154 Viviendas", -57.085, -29.732),
        ("area-12", "Barrio 508 Viviendas", -57.095, -29.728),
        ("area-13", "Barrio Terminal", -57.082, -29.715),
        ("area-14", "Barrio Costanera", -57.100, -29.712),
        ("area-15", "Barrio Picaflor", -57.072, -29.720),
        ("area-16", "Barrio Solidario", -57.088, -29.735),
        ("area-17", "Barrio Facundo Quiroga", -57.075, -29.715),
        ("area-18", "Barrio Libertador General San Martin", -57.093, -29.725),
        ("area-19", "Barrio Presidente Frondizi", -57.080, -29.728),
        ("area-20", "Barrio Heroes de Malvinas", -57.088, -29.708),
        ("area-21", "Barrio Rene Favaloro", -57.085, -29.738),
        ("area-22", "5ta Seccion Ombucito", -57.068, -29.740),
        ("area-23", "Barrio Joaquin Madariaga 17 de Agosto", -57.092, -29.735),
    ]
    for area_id, name, lon, lat in barrios:
        session.add(Area(
            id=area_id,
            name=name,
            classification="district",
            identifier=f"PLB-{area_id.split('-')[1]}",
            parent_id="area-plibres",
            geometry={"type": "Point", "coordinates": [round(lon, 4), round(lat, 4)]},
            sources=[],
        ))
    session.commit()
    print("  Areas creadas.")


def _seed_organizations(session: OrmSession):
    if session.exec(select(Organization).where(Organization.id == "org-concejo")).first():
        print("  Organizaciones ya existen, omitiendo.")
        return

    org_concejo = Organization(
        id="org-concejo",
        name="Concejo Deliberante de Paso de los Libres",
        classification="legislature",
        slug="concejo-deliberante",
        founding_date="1983-12-10",
        description="El Concejo Deliberante de Paso de los Libres esta compuesto por 13 concejales elegidos por voto popular. Es el organo legislativo del gobierno municipal, responsable de sancionar ordenanzas, resoluciones, declaraciones y comunicaciones que regulan la vida institucional de la ciudad.",
        abstract="Creado por la Carta Organica Municipal, el Concejo Deliberante ejerce el poder legislativo en el ambito del Municipio de Paso de los Libres, Provincia de Corrientes.",
        quorum_threshold=7,
        contact_details=[{"type": "address", "value": "Madariaga 737, Paso de los Libres, Corrientes (W3400)", "label": "Sede"}],
        links=[
            {"url": "https://www.concejodeliberantelibres.gob.ar", "note": "Sitio Oficial"},
            {"url": "https://api.whatsapp.com/send/?phone=5493772308480", "note": "WhatsApp"},
        ],
    )
    org_dem = Organization(
        id="org-dem",
        name="Departamento Ejecutivo Municipal de Paso de los Libres",
        classification="executive",
        slug="departamento-ejecutivo",
        description="El Departamento Ejecutivo Municipal (DEM) es el organo de gobierno encargado de la administracion general del Municipio, liderado por el Intendente Municipal elegido por voto popular.",
    )
    party_ucr = Organization(id="party-ucr", name="Union Civica Radical (UCR)", classification="party", slug="union-civica-radical")
    party_pj = Organization(id="party-pj", name="Partido Justicialista (PJ)", classification="party", slug="partido-justicialista")
    party_mid = Organization(id="party-mid", name="Movimiento de Integracion y Desarrollo (MID)", classification="party", slug="movimiento-integracion-desarrollo")
    party_lla = Organization(id="party-lla", name="La Libertad Avanza (LLA)", classification="party", slug="la-libertad-avanza")
    alliance_eco_vc = Organization(id="alliance-eco-vc", name="ECO + Vamos Corrientes (2023)", classification="party", slug="eco-vamos-corrientes-2023")
    alliance_vc = Organization(id="alliance-vc", name="Vamos Corrientes (2025)", classification="party", slug="vamos-corrientes")
    alliance_upl = Organization(id="alliance-upl", name="Unidos por Libres (2023)", classification="party", slug="unidos-por-libres")
    bloc_vc = Organization(
        id="bloc-vc", name="Bloque Vamos Corrientes", classification="party",
        slug="bloque-vamos-corrientes",
        description="Bloque mayoritario del Concejo Deliberante con 7 miembros.",
    )
    bloc_pj = Organization(
        id="bloc-pj", name="Bloque Frente de Todos / Partido Justicialista", classification="party",
        slug="bloque-frente-de-todos",
        description="Bloque con 5 miembros en el Concejo Deliberante.",
    )
    bloc_lla = Organization(
        id="bloc-lla", name="Bloque La Libertad Avanza", classification="party",
        slug="bloque-la-libertad-avanza",
        description="Bloque con 1 miembro en el Concejo Deliberante.",
    )
    org_com_leg = Organization(
        id="org-com-leg",
        name="Comision de Legislacion, Hacienda y Obras Publicas",
        classification="committee",
        slug="comision-legislacion",
        parent_id="org-concejo",
        quorum_threshold=4,
        description="Art. 24 inc. 1: Entiende en todo lo relativo a legislacion general, regimen impositivo, presupuesto, obras publicas, servicios publicos, transporte y transito.",
    )
    org_com_cult = Organization(
        id="org-com-cult",
        name="Comision de Cultura, Educacion, Salud Publica, Accion Social, Ecologia y Medio Ambiente, Mercosur, Deportes, Turismo, Prensa y Propaganda",
        classification="committee",
        slug="comision-cultura",
        parent_id="org-concejo",
        quorum_threshold=4,
        description="Art. 24 inc. 2: Entiende en cultura, educacion, salud publica, accion social, ecologia, medio ambiente, integracion regional, deportes, turismo, prensa y propaganda.",
    )
    session.add_all([
        org_concejo, org_dem,
        party_ucr, party_pj, party_mid, party_lla,
        alliance_eco_vc, alliance_vc, alliance_upl,
        bloc_vc, bloc_pj, bloc_lla,
        org_com_leg, org_com_cult,
    ])
    session.commit()
    print("  Organizaciones creadas.")


def _seed_posts(session: OrmSession):
    if session.exec(select(Post).where(Post.id == "post-presidente")).first():
        print("  Posts ya existen, omitiendo.")
        return

    session.add_all([
        Post(id="post-presidente", label="Presidente del Concejo Deliberante", role="president", organization_id="org-concejo"),
        Post(id="post-vp1", label="Vice Presidente 1 del Concejo Deliberante", role="vice_president", organization_id="org-concejo"),
        Post(id="post-vp2", label="Vice Presidente 2 del Concejo Deliberante", role="vice_president", organization_id="org-concejo"),
        Post(id="post-secretario", label="Secretario del Concejo Deliberante", role="secretary", organization_id="org-concejo"),
        Post(id="post-prosecretario", label="Pro-Secretario del Concejo Deliberante", role="deputy_secretary", organization_id="org-concejo"),
        Post(id="post-intendente", label="Intendente Municipal de Paso de los Libres", role="mayor", organization_id="org-dem"),
        Post(id="post-chair-com-leg", label="Presidente de Comision de Legislacion", role="committee_chair", organization_id="org-com-leg"),
        Post(id="post-sec-com-leg", label="Secretario de Comision de Legislacion", role="committee_secretary", organization_id="org-com-leg"),
        Post(id="post-chair-com-cult", label="Presidente de Comision de Cultura", role="committee_chair", organization_id="org-com-cult"),
        Post(id="post-sec-com-cult", label="Secretario de Comision de Cultura", role="committee_secretary", organization_id="org-com-cult"),
    ])
    for i in range(1, 11):
        session.add(Post(
            id=f"post-concejal-{i}", label=f"Concejal (Banca {i})",
            role="member", organization_id="org-concejo",
        ))
    session.commit()
    print("  Cargos creados.")


def _seed_persons(session: OrmSession):
    if session.exec(select(Person).where(Person.id == "person-vischi")).first():
        print("  Personas ya existen, omitiendo.")
        return

    persons_data = [
        {
            "id": "person-vischi",
            "name": "Oscar Jorge Vischi",
            "given_name": "Oscar Jorge",
            "family_name": "Vischi",
            "gender": "male",
            "honorific_prefix": "Concejal",
            "summary": "Presidente del Concejo Deliberante periodo 2025-2026.",
            "email": "oscar.vischi@concejodeliberantelibres.gob.ar",
            "slug": "vischi-oscar",
        },
        {
            "id": "person-bonpland",
            "name": "Tania Soledad Bonpland",
            "given_name": "Tania Soledad",
            "family_name": "Bonpland",
            "gender": "female",
            "honorific_prefix": "Concejal",
            "summary": "Vice Presidente 1 del Concejo Deliberante periodo 2025-2026.",
            "email": "tania.bonpland@concejodeliberantelibres.gob.ar",
            "slug": "bonpland-tania",
        },
        {
            "id": "person-nunez",
            "name": "Fernando Nuñez",
            "given_name": "Fernando",
            "family_name": "Nuñez",
            "gender": "male",
            "honorific_prefix": "Concejal",
            "summary": "Vice Presidente 2 del Concejo Deliberante periodo 2025-2026.",
            "email": "fernando.nunez@concejodeliberantelibres.gob.ar",
            "slug": "nunez-fernando",
        },
        {
            "id": "person-almeida",
            "name": "Matias Adrian Almeida",
            "given_name": "Matias Adrian",
            "family_name": "Almeida",
            "gender": "male",
            "honorific_prefix": "Concejal",
            "summary": "Concejal del Bloque Vamos Corrientes.",
            "email": "matias.almeida@concejodeliberantelibres.gob.ar",
            "slug": "almeida-matias",
        },
        {
            "id": "person-vera",
            "name": "Lisandro Pablo Vera",
            "given_name": "Lisandro Pablo",
            "family_name": "Vera",
            "gender": "male",
            "honorific_prefix": "Concejal",
            "summary": "Concejal del Bloque La Libertad Avanza.",
            "email": "lisandro.vera@concejodeliberantelibres.gob.ar",
            "slug": "vera-lisandro",
        },
        {
            "id": "person-fernandez",
            "name": "Adriana Rita de Lujan Fernandez",
            "given_name": "Adriana Rita de Lujan",
            "family_name": "Fernandez",
            "gender": "female",
            "honorific_prefix": "Concejal",
            "summary": "Concejal del Bloque Frente de Todos / PJ.",
            "email": "adriana.fernandez@concejodeliberantelibres.gob.ar",
            "slug": "fernandez-adriana",
        },
        {
            "id": "person-cuevas",
            "name": "Marcelo Jose Cuevas",
            "given_name": "Marcelo Jose",
            "family_name": "Cuevas",
            "gender": "male",
            "honorific_prefix": "Concejal",
            "summary": "Concejal del Bloque Frente de Todos / PJ.",
            "email": "marcelo.cuevas@concejodeliberantelibres.gob.ar",
            "slug": "cuevas-marcelo",
        },
        {
            "id": "person-arias",
            "name": "Miguel Mateo Arias",
            "given_name": "Miguel Mateo",
            "family_name": "Arias",
            "gender": "male",
            "honorific_prefix": "Concejal",
            "summary": "Concejal del Bloque Frente de Todos / PJ.",
            "email": "miguel.arias@concejodeliberantelibres.gob.ar",
            "slug": "arias-miguel",
        },
        {
            "id": "person-bares",
            "name": "Cesar Donaldo Bares",
            "given_name": "Cesar Donaldo",
            "family_name": "Bares",
            "gender": "male",
            "honorific_prefix": "Concejal",
            "summary": "Concejal del Bloque Frente de Todos / PJ.",
            "email": "cesar.bares@concejodeliberantelibres.gob.ar",
            "slug": "bares-cesar",
        },
        {
            "id": "person-baldi",
            "name": "Carolina Daiana Baldi",
            "given_name": "Carolina Daiana",
            "family_name": "Baldi",
            "gender": "female",
            "honorific_prefix": "Concejal",
            "summary": "Concejal del Bloque Frente de Todos / PJ.",
            "email": "carolina.baldi@concejodeliberantelibres.gob.ar",
            "slug": "baldi-carolina",
        },
        {
            "id": "person-danuzzo",
            "name": "Maria del Carmen Danuzzo",
            "given_name": "Maria del Carmen",
            "family_name": "Danuzzo",
            "gender": "female",
            "honorific_prefix": "Concejal",
            "summary": "Concejal del Bloque Vamos Corrientes.",
            "email": "mariadelcarmen.danuzzo@concejodeliberantelibres.gob.ar",
            "slug": "danuzzo-maria",
        },
        {
            "id": "person-barboza",
            "name": "Felix Ricardo Barboza",
            "given_name": "Felix Ricardo",
            "family_name": "Barboza",
            "gender": "male",
            "honorific_prefix": "Concejal",
            "summary": "Concejal del Bloque Vamos Corrientes.",
            "email": "felix.barboza@concejodeliberantelibres.gob.ar",
            "slug": "barboza-felix",
        },
        {
            "id": "person-espinoza",
            "name": "Susana Catalina Espinoza",
            "given_name": "Susana Catalina",
            "family_name": "Espinoza",
            "gender": "female",
            "honorific_prefix": "Concejal",
            "summary": "Concejal del Bloque Vamos Corrientes.",
            "email": "susana.espinoza@concejodeliberantelibres.gob.ar",
            "slug": "espinoza-susana",
        },
        {
            "id": "person-faraldo",
            "name": "Agustin Faraldo",
            "given_name": "Agustin",
            "family_name": "Faraldo",
            "gender": "male",
            "honorific_prefix": "Intendente",
            "summary": "Intendente Municipal de Paso de los Libres periodo 2021-2025.",
            "email": "agustin.faraldo@pasodeloslibres.gob.ar",
            "slug": "faraldo-agustin",
        },
        {
            "id": "person-hachen",
            "name": "Fabian Hachen",
            "given_name": "Fabian",
            "family_name": "Hachen",
            "gender": "male",
            "honorific_prefix": "Pro-Secretario",
            "summary": "Pro-Secretario Legislativo del Concejo Deliberante.",
            "email": "fabian.hachen@concejodeliberantelibres.gob.ar",
            "slug": "hachen-fabian",
        },
    ]
    for pd_ in persons_data:
        session.add(Person(**pd_))
    session.commit()
    print("  Personas creadas.")


def _seed_memberships(session: OrmSession):
    if session.exec(select(Membership).where(Membership.id == "membership-party-vischi-ucr")).first():
        print("  Membresias ya existen, omitiendo.")
        return

    def _add_m(id_, label, role, person_id, org_id, post_id=None, start_date=None, end_date=None, on_behalf_of_id=None):
        session.add(Membership(
            id=id_, label=label, role=role,
            person_id=person_id, organization_id=org_id,
            post_id=post_id, on_behalf_of_id=on_behalf_of_id,
            start_date=start_date, end_date=end_date,
        ))

    # Level 1 - Party
    _add_m("membership-party-vischi-ucr", "Miembro de Union Civica Radical", "member", "person-vischi", "party-ucr")
    _add_m("membership-party-bonpland-ucr", "Miembro de Union Civica Radical", "member", "person-bonpland", "party-ucr")
    _add_m("membership-party-almeida-ucr", "Miembro de Union Civica Radical", "member", "person-almeida", "party-ucr")
    _add_m("membership-party-espinoza-ucr", "Miembro de Union Civica Radical", "member", "person-espinoza", "party-ucr")
    _add_m("membership-party-nunez-mid", "Miembro del MID", "member", "person-nunez", "party-mid")
    _add_m("membership-party-arias-pj", "Miembro del Partido Justicialista", "member", "person-arias", "party-pj")
    _add_m("membership-party-fernandez-pj", "Miembro del Partido Justicialista", "member", "person-fernandez", "party-pj")
    _add_m("membership-party-bares-pj", "Miembro del Partido Justicialista", "member", "person-bares", "party-pj")
    _add_m("membership-party-cuevas-pj", "Miembro del Partido Justicialista", "member", "person-cuevas", "party-pj")
    _add_m("membership-party-baldi-pj", "Miembro del Partido Justicialista", "member", "person-baldi", "party-pj")
    _add_m("membership-party-vera-lla", "Miembro de La Libertad Avanza", "member", "person-vera", "party-lla")
    _add_m("membership-party-barboza-ucr", "Miembro de Union Civica Radical", "member", "person-barboza", "party-ucr")
    _add_m("membership-party-danuzzo-pj", "Miembro del Partido Justicialista", "member", "person-danuzzo", "party-pj")

    # Level 2 - Alliance
    _add_m("membership-alliance-bonpland-eco", "ECO + Vamos Corrientes (2023-2027)", "member", "person-bonpland", "alliance-eco-vc", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-alliance-barboza-eco", "ECO + Vamos Corrientes (2023-2027)", "member", "person-barboza", "alliance-eco-vc", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-alliance-arias-upl", "Unidos por Libres (2023-2027)", "member", "person-arias", "alliance-upl", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-alliance-fernandez-upl", "Unidos por Libres (2023-2027)", "member", "person-fernandez", "alliance-upl", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-alliance-bares-upl", "Unidos por Libres (2023-2027)", "member", "person-bares", "alliance-upl", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-alliance-vera-lla", "La Libertad Avanza (2023-2027)", "member", "person-vera", "party-lla", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-alliance-vischi-ucr", "Union Civica Radical (2025-2029)", "member", "person-vischi", "party-ucr", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-alliance-almeida-vc", "Vamos Corrientes (2025-2029)", "member", "person-almeida", "alliance-vc", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-alliance-espinoza-vc", "Vamos Corrientes (2025-2029)", "member", "person-espinoza", "alliance-vc", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-alliance-nunez-vc", "Vamos Corrientes (2025-2029)", "member", "person-nunez", "alliance-vc", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-alliance-danuzzo-vc", "Vamos Corrientes (2025-2029)", "member", "person-danuzzo", "alliance-vc", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-alliance-cuevas-pj", "Partido Justicialista (2025-2029)", "member", "person-cuevas", "party-pj", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-alliance-baldi-pj", "Partido Justicialista (2025-2029)", "member", "person-baldi", "party-pj", start_date="2025-12-10", end_date="2029-12-10")

    # Level 3 - Bloc
    _add_m("membership-bloc-vischi-vc", "Bloque Vamos Corrientes", "member", "person-vischi", "bloc-vc")
    _add_m("membership-bloc-bonpland-vc", "Bloque Vamos Corrientes", "member", "person-bonpland", "bloc-vc")
    _add_m("membership-bloc-nunez-vc", "Bloque Vamos Corrientes", "member", "person-nunez", "bloc-vc")
    _add_m("membership-bloc-almeida-vc", "Bloque Vamos Corrientes", "member", "person-almeida", "bloc-vc")
    _add_m("membership-bloc-espinoza-vc", "Bloque Vamos Corrientes", "member", "person-espinoza", "bloc-vc")
    _add_m("membership-bloc-danuzzo-vc", "Bloque Vamos Corrientes", "member", "person-danuzzo", "bloc-vc")
    _add_m("membership-bloc-barboza-vc", "Bloque Vamos Corrientes", "member", "person-barboza", "bloc-vc")
    _add_m("membership-bloc-arias-pj", "Bloque Frente de Todos / PJ", "member", "person-arias", "bloc-pj")
    _add_m("membership-bloc-fernandez-pj", "Bloque Frente de Todos / PJ", "member", "person-fernandez", "bloc-pj")
    _add_m("membership-bloc-bares-pj", "Bloque Frente de Todos / PJ", "member", "person-bares", "bloc-pj")
    _add_m("membership-bloc-cuevas-pj", "Bloque Frente de Todos / PJ", "member", "person-cuevas", "bloc-pj")
    _add_m("membership-bloc-baldi-pj", "Bloque Frente de Todos / PJ", "member", "person-baldi", "bloc-pj")
    _add_m("membership-bloc-vera-lla", "Bloque La Libertad Avanza", "member", "person-vera", "bloc-lla")

    # Level 4 - Institutional
    _add_m("membership-institucional-vischi", "Presidente del Concejo Deliberante", "president", "person-vischi", "org-concejo", post_id="post-presidente", start_date="2025-12-10", end_date="2026-12-10")
    _add_m("membership-institucional-bonpland", "Vice Presidente 1", "member", "person-bonpland", "org-concejo", post_id="post-vp1", start_date="2025-12-10", end_date="2026-12-10")
    _add_m("membership-institucional-nunez", "Vice Presidente 2", "member", "person-nunez", "org-concejo", post_id="post-vp2", start_date="2025-12-10", end_date="2026-12-10")
    _add_m("membership-institucional-almeida", "Concejal 2025-2029", "member", "person-almeida", "org-concejo", post_id="post-concejal-1", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-institucional-espinoza", "Concejal 2025-2029", "member", "person-espinoza", "org-concejo", post_id="post-concejal-2", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-institucional-danuzzo", "Concejal 2025-2029", "member", "person-danuzzo", "org-concejo", post_id="post-concejal-3", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-institucional-cuevas", "Concejal 2025-2029", "member", "person-cuevas", "org-concejo", post_id="post-concejal-4", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-institucional-baldi", "Concejal 2025-2029", "member", "person-baldi", "org-concejo", post_id="post-concejal-5", start_date="2025-12-10", end_date="2029-12-10")
    _add_m("membership-institucional-vera", "Concejal 2023-2027", "member", "person-vera", "org-concejo", post_id="post-concejal-6", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-institucional-fernandez", "Concejal 2023-2027", "member", "person-fernandez", "org-concejo", post_id="post-concejal-7", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-institucional-arias", "Concejal 2023-2027", "member", "person-arias", "org-concejo", post_id="post-concejal-8", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-institucional-bares", "Concejal 2023-2027", "member", "person-bares", "org-concejo", post_id="post-concejal-9", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-institucional-barboza", "Concejal 2023-2027", "member", "person-barboza", "org-concejo", post_id="post-concejal-10", start_date="2023-12-10", end_date="2027-12-10")
    _add_m("membership-institucional-hachen", "Pro-Secretario Legislativo", "secretary", "person-hachen", "org-concejo", post_id="post-prosecretario")
    _add_m("membership-institucional-faraldo", "Intendente Municipal 2021-2025", "member", "person-faraldo", "org-dem", post_id="post-intendente", start_date="2021-12-10", end_date="2025-12-10")

    # Level 5 - Commission
    _add_m("membership-comision-bonpland-leg", "Presidente Comision Legislacion", "president", "person-bonpland", "org-com-leg", post_id="post-chair-com-leg")
    _add_m("membership-comision-almeida-leg", "Secretario Comision Legislacion", "secretary", "person-almeida", "org-com-leg", post_id="post-sec-com-leg")
    _add_m("membership-comision-nunez-leg", "Miembro Comision Legislacion", "member", "person-nunez", "org-com-leg")
    _add_m("membership-comision-barboza-leg", "Miembro Comision Legislacion", "member", "person-barboza", "org-com-leg")
    _add_m("membership-comision-arias-leg", "Miembro Comision Legislacion", "member", "person-arias", "org-com-leg")
    _add_m("membership-comision-vera-leg", "Miembro Comision Legislacion", "member", "person-vera", "org-com-leg")
    _add_m("membership-comision-espinoza-cult", "Presidente Comision Cultura", "president", "person-espinoza", "org-com-cult", post_id="post-chair-com-cult")
    _add_m("membership-comision-bares-cult", "Secretario Comision Cultura", "secretary", "person-bares", "org-com-cult", post_id="post-sec-com-cult")
    _add_m("membership-comision-danuzzo-cult", "Miembro Comision Cultura", "member", "person-danuzzo", "org-com-cult")
    _add_m("membership-comision-fernandez-cult", "Miembro Comision Cultura", "member", "person-fernandez", "org-com-cult")
    _add_m("membership-comision-baldi-cult", "Miembro Comision Cultura", "member", "person-baldi", "org-com-cult")
    _add_m("membership-comision-cuevas-cult", "Miembro Comision Cultura", "member", "person-cuevas", "org-com-cult")

    session.commit()
    print("  Membresias creadas.")


def _seed_motions(session: OrmSession):
    if session.exec(select(Motion).where(Motion.id == "motion-1")).first():
        print("  Mociones ya existen, omitiendo.")
        return

    motions_data = [
        {"id": "motion-1", "organization_id": "org-concejo", "creator_id": "person-bonpland",
         "text": "Proyecto de Ordenanza: Creacion del Programa Municipal de Reciclaje Urbano y Gestion Integral de Residuos Solidos Urbanos.",
         "identifier": "ORD-2026-001", "classification": "ordinance", "requirement": "double_reading",
         "result": "pass", "workflow_status": "enacted", "date": "2026-03-15",
         "slug": "ord-2026-001-programa-reciclaje",
         "sources": [{"url": "https://concejodeliberantelibres.gob.ar/expedientes/ORD-2026-001", "note": "Expediente digital"}]},
        {"id": "motion-2", "organization_id": "org-concejo", "creator_id": "person-espinoza",
         "text": "Proyecto de Declaracion: Declarar de Interes Municipal el proyecto Red Nacional de Acompanamiento a la Mujer de Embarazo Vulnerable.",
         "identifier": "DEC-2026-003", "classification": "declaration", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-04-10",
         "slug": "dec-2026-003-acompanamiento-mujer",
         "sources": []},
        {"id": "motion-3", "organization_id": "org-concejo", "creator_id": "person-almeida",
         "text": "Proyecto de Ordenanza: Establecer el izamiento permanente de la Bandera Nacional Argentina en todos los edificios publicos municipales.",
         "identifier": "ORD-2026-005", "classification": "ordinance", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-04-22",
         "slug": "ord-2026-005-izamiento-bandera",
         "sources": []},
        {"id": "motion-4", "organization_id": "org-concejo", "creator_id": "person-baldi",
         "text": "Proyecto de Declaracion: Declarar de Interes Municipal la exhibicion El Museo del Guara.",
         "identifier": "DEC-2026-008", "classification": "declaration", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-05-06",
         "slug": "dec-2026-008-museo-guara",
         "sources": []},
        {"id": "motion-5", "organization_id": "org-concejo", "creator_id": "person-barboza",
         "text": "Proyecto de Ordenanza: Denominacion de espacio publico como Plaza de la Diversidad Cultural.",
         "identifier": "ORD-2026-012", "classification": "ordinance", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-05-13",
         "slug": "ord-2026-012-plaza-diversidad",
         "sources": []},
        {"id": "motion-6", "organization_id": "org-concejo", "creator_id": "person-fernandez",
         "text": "Proyecto de Comunicacion: Solicitar al DEM gestione ante la provincia la creacion de una oficina de la DIPNA en Paso de los Libres.",
         "identifier": "COM-2026-015", "classification": "communication", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-05-20",
         "slug": "com-2026-015-oficina-dipna",
         "sources": []},
        {"id": "motion-7", "organization_id": "org-concejo", "creator_id": "person-nunez",
         "text": "Proyecto de Ordenanza: Regulacion de la circulacion de Vehiculos de Movilidad Personal (VMP) en la via publica.",
         "identifier": "ORD-2026-022", "classification": "ordinance", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-05-27",
         "slug": "ord-2026-022-regulacion-vmp",
         "sources": []},
        {"id": "motion-8", "organization_id": "org-concejo", "creator_id": "person-danuzzo",
         "text": "Proyecto de Declaracion: Declarar de Interes Municipal la Emergencia Sanitaria Local.",
         "identifier": "DEC-2026-025", "classification": "declaration", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-04-22",
         "slug": "dec-2026-025-emergencia-sanitaria",
         "sources": []},
        {"id": "motion-9", "organization_id": "org-concejo", "creator_id": "person-arias",
         "text": "Proyecto de Resolucion: Adhesion a la Ley Provincial N 6243 de Proteccion Integral de las Personas Mayores.",
         "identifier": "RES-2026-028", "classification": "resolution", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-04-29",
         "slug": "res-2026-028-proteccion-mayores",
         "sources": []},
        {"id": "motion-10", "organization_id": "org-concejo", "creator_id": "person-espinoza",
         "text": "Proyecto de Ordenanza: Creacion del Programa Municipal de Recoleccion y Gestion de Colillas de Cigarrillos.",
         "identifier": "ORD-2026-031", "classification": "ordinance", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-05-06",
         "slug": "ord-2026-031-recoleccion-colillas",
         "sources": []},
        {"id": "motion-11", "organization_id": "org-concejo", "creator_id": "person-bonpland",
         "text": "Proyecto de Ordenanza: Creacion del Banco Solidario de Medicamentos del Municipio de Paso de los Libres.",
         "identifier": "ORD-2026-035", "classification": "ordinance", "requirement": "double_reading",
         "result": "pass", "workflow_status": "passed", "date": "2026-06-17",
         "slug": "ord-2026-035-banco-medicamentos",
         "sources": []},
        {"id": "motion-12", "organization_id": "org-concejo", "creator_id": "person-vera",
         "text": "Proyecto de Resolucion: Manifestar la defensa del Servicio Meteorologico Nacional y solicitar al Congreso Nacional su preservacion.",
         "identifier": "RES-2026-041", "classification": "resolution", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-06-03",
         "slug": "res-2026-041-defensa-smn",
         "sources": []},
        {"id": "motion-13", "organization_id": "org-concejo", "creator_id": "person-arias",
         "text": "Proyecto de Declaracion: Solicitar al DEM la denominacion de un espacio publico como Paseo de los Derechos del Nino.",
         "identifier": "DEC-2026-045", "classification": "declaration", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-06-10",
         "slug": "dec-2026-045-derechos-nino",
         "sources": []},
        {"id": "motion-14", "organization_id": "org-concejo", "creator_id": "person-cuevas",
         "text": "Proyecto de Resolucion: Solicitar al DEM la implementacion efectiva del Boleto Estudiantil Gratuito en todas las lineas de transporte urbano.",
         "identifier": "RES-2026-048", "classification": "resolution", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-06-10",
         "slug": "res-2026-048-boleto-estudiantil",
         "sources": []},
        {"id": "motion-15", "organization_id": "org-concejo", "creator_id": "person-vischi",
         "text": "Proyecto de Ordenanza: Reforma parcial de la Carta Organica Municipal — Articulos sobre participacion ciudadana y presupuesto participativo.",
         "identifier": "ORD-2026-052", "classification": "ordinance", "requirement": "two_thirds",
         "result": "pass", "workflow_status": "passed", "date": "2026-06-24",
         "slug": "ord-2026-052-reforma-carta-organica",
         "sources": []},
        {"id": "motion-16", "organization_id": "org-concejo", "creator_id": "person-bonpland",
         "text": "Proyecto de Comunicacion: Solicitar al DEM un informe detallado sobre el estado de ejecucion de las obras publicas del ejercicio 2025-2026.",
         "identifier": "COM-2026-055", "classification": "communication", "requirement": "simple_majority",
         "result": "pass", "workflow_status": "enacted", "date": "2026-06-24",
         "slug": "com-2026-055-informe-obras-publicas",
         "sources": []},
    ]
    for md in motions_data:
        session.add(Motion(**md))
    session.commit()
    print("  Mociones creadas.")


def _seed_events(session: OrmSession):
    if session.exec(select(Event).where(Event.id == "event-apertura-2026")).first():
        print("  Eventos ya existen, omitiendo.")
        return

    def _add_event(id_, name, classification, start_date, status, quorum, members, slug, desc=None):
        session.add(Event(
            id=id_, name=name, classification=classification,
            start_date=start_date, status=status, location=RECINTO,
            organization_id="org-concejo", quorum_achieved=quorum,
            members_present_at_opening=members, slug=slug, description=desc,
        ))

    _add_event("event-apertura-2026", "Apertura de Sesiones Ordinarias 2026",
               "ordinary_session", "2026-04-01T09:00:00", "finished", True, 13,
               "apertura-sesiones-2026",
               desc="Sesion inaugural del periodo legislativo 2026. El Intendente Municipal Agustin Faraldo inaugura el periodo de sesiones ordinarias con su discurso ante el pleno del Concejo Deliberante.")
    _add_event("event-preparatoria-2025", "Sesion Preparatoria — Eleccion de Mesa Directiva 2025-2026",
               "preparatory_session", "2025-11-20T10:00:00", "finished", True, 13,
               "sesion-preparatoria-2025",
               desc="Sesion preparatoria para la eleccion de las autoridades del Concejo Deliberante para el periodo 2025-2026. Se eligio a Oscar Jorge Vischi como Presidente, Tania Soledad Bonpland como Vice Presidente 1 y Fernando Nunez como Vice Presidente 2.")
    _add_event("event-extraordinaria-04-2025", "IV Sesion Extraordinaria",
               "extraordinary_session", "2025-12-23T09:00:00", "finished", True, 11,
               "sesion-extraordinaria-2025",
               desc="Sesion extraordinaria convocada por el DEM para el tratamiento de asuntos de urgencia legislativa previo al receso de fin de ano.")

    for i, (date_str, name, mem, desc) in enumerate(SESSION_DATES):
        eid = f"event-sesion-{i+2:02d}-2026"
        e_slug = f"sesion-ordinaria-{i+2:02d}-2026"
        _add_event(eid, name, "ordinary_session", f"{date_str}T09:00:00", "finished", True, mem, e_slug, desc=desc)

    session.commit()
    print("  Eventos creados.")


def _seed_agenda_items(session: OrmSession) -> dict[str, list[str]]:
    if session.exec(select(AgendaItem).where(AgendaItem.id == "ai-1")).first():
        print("  Agenda Items ya existen, omitiendo.")
        return MOTIONS_BY_SESSION

    ai_counter = 0
    motions_with_cr = set(COMMITTEE_REPORT_MOTION_IDS)
    for e_id, mid_list in MOTIONS_BY_SESSION.items():
        order = 1
        ai_counter += 1
        session.add(AgendaItem(id=f"ai-{ai_counter}", event_id=e_id, order=order, classification="communication", note="Comunicaciones de la Presidencia", has_committee_report=False))
        order += 1
        ai_counter += 1
        session.add(AgendaItem(id=f"ai-{ai_counter}", event_id=e_id, order=order, classification="committee_report", note="Despachos de Comision", has_committee_report=True))
        for mid in mid_list:
            order += 1
            ai_counter += 1
            session.add(AgendaItem(
                id=f"ai-{ai_counter}", event_id=e_id, order=order,
                classification="project", motion_id=mid,
                has_committee_report=mid in motions_with_cr,
                note=f"Tratamiento del proyecto {mid}",
            ))
        order += 1
        ai_counter += 1
        session.add(AgendaItem(id=f"ai-{ai_counter}", event_id=e_id, order=order, classification="debate_item", note="Discusion general del Orden del Dia", has_committee_report=False))

    # Eventos especiales sin agenda previa
    extra_items = [
        ("event-apertura-2026", [
            ("communication", "Palabras del Intendente y Comunicaciones de la Presidencia"),
            ("debate_item", "Apertura del periodo de sesiones ordinarias 2026"),
        ]),
        ("event-preparatoria-2025", [
            ("communication", "Designacion de autoridades del periodo 2025-2026"),
            ("project", "Eleccion del Presidente del Concejo Deliberante"),
            ("project", "Eleccion del Vice Presidente 1"),
            ("project", "Eleccion del Vice Presidente 2"),
            ("debate_item", "Discusion general"),
        ]),
        ("event-extraordinaria-04-2025", [
            ("communication", "Asuntos de urgencia convocados por el DEM"),
            ("debate_item", "Tratamiento de asuntos de extraordinaria"),
        ]),
    ]
    for e_id, items in extra_items:
        for order, (classification, note) in enumerate(items, start=1):
            ai_counter += 1
            session.add(AgendaItem(
                id=f"ai-{ai_counter}", event_id=e_id, order=order,
                classification=classification, note=note, has_committee_report=False,
            ))

    session.commit()
    print("  Agenda Items creados.")
    return MOTIONS_BY_SESSION


def _seed_committee_reports(session: OrmSession):
    if session.exec(select(CommitteeReport).where(CommitteeReport.id == "cr-1")).first():
        print("  Dictamenes de Comision ya existen, omitiendo.")
        return

    cr_data = [
        {"id": "cr-1", "organization_id": "org-com-leg", "motion_id": "motion-1",
         "text": "Dictamen unanime favorable. Se recomienda la aprobacion del Proyecto de Ordenanza de Creacion del Programa Municipal de Reciclaje Urbano y Gestion Integral de Residuos Solidos Urbanos.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-bonpland", "date_submitted": "2026-04-15"},
        {"id": "cr-2", "organization_id": "org-com-leg", "motion_id": "motion-7",
         "text": "Dictamen por mayoria favorable. Se recomienda la aprobacion con modificaciones del Proyecto de Ordenanza de Regulacion de VMP.",
         "classification": "majority", "recommendation": "favorable",
         "rapporteur_id": "person-almeida", "date_submitted": "2026-05-20"},
        {"id": "cr-3", "organization_id": "org-com-leg", "motion_id": "motion-12",
         "text": "Dictamen de minoria. Los abajo firmantes recomendamos no aprobar el proyecto por considerar que excede las competencias del Concejo Deliberante.",
         "classification": "minority", "recommendation": "unfavorable",
         "rapporteur_id": "person-arias", "date_submitted": "2026-05-25"},
        {"id": "cr-4", "organization_id": "org-com-cult", "motion_id": "motion-8",
         "text": "Dictamen unanime favorable. Se recomienda la aprobacion del Proyecto de Declaracion de Emergencia Sanitaria Local.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-danuzzo", "date_submitted": "2026-04-15"},
        {"id": "cr-5", "organization_id": "org-com-cult", "motion_id": "motion-10",
         "text": "Dictamen unanime favorable. Se recomienda la aprobacion del Programa Municipal de Recoleccion y Gestion de Colillas de Cigarrillos.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-espinoza", "date_submitted": "2026-04-25"},
        {"id": "cr-6", "organization_id": "org-com-cult", "motion_id": "motion-4",
         "text": "Dictamen unanime favorable. Se recomienda la aprobacion de la Declaracion de Interes Municipal de El Museo del Guara.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-baldi", "date_submitted": "2026-04-30"},
        {"id": "cr-7", "organization_id": "org-com-cult", "motion_id": "motion-2",
         "text": "Dictamen unanime favorable. Se recomienda declarar de Interes Municipal el proyecto Red Nacional de Acompanamiento a la Mujer de Embarazo Vulnerable.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-espinoza", "date_submitted": "2026-04-08"},
        {"id": "cr-8", "organization_id": "org-com-leg", "motion_id": "motion-3",
         "text": "Dictamen unanime favorable. Se recomienda aprobar el izamiento permanente de la Bandera Nacional Argentina en edificios publicos municipales.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-almeida", "date_submitted": "2026-04-15"},
        {"id": "cr-9", "organization_id": "org-com-leg", "motion_id": "motion-5",
         "text": "Dictamen por mayoria favorable. Se recomienda aprobar la denominacion de espacio publico como Plaza de la Diversidad Cultural.",
         "classification": "majority", "recommendation": "favorable",
         "rapporteur_id": "person-barboza", "date_submitted": "2026-05-06"},
        {"id": "cr-10", "organization_id": "org-com-cult", "motion_id": "motion-6",
         "text": "Dictamen unanime favorable. Se recomienda solicitar al DEM la gestion ante la provincia para la creacion de una oficina de la DIPNA en Paso de los Libres.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-fernandez", "date_submitted": "2026-05-13"},
        {"id": "cr-11", "organization_id": "org-com-cult", "motion_id": "motion-9",
         "text": "Dictamen unanime favorable. Se recomienda adherir a la Ley Provincial N 6243 de Proteccion Integral de las Personas Mayores.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-arias", "date_submitted": "2026-04-22"},
        {"id": "cr-12", "organization_id": "org-com-cult", "motion_id": "motion-11",
         "text": "Dictamen unanime favorable. Se recomienda aprobar la creacion del Banco Solidario de Medicamentos del Municipio de Paso de los Libres.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-espinoza", "date_submitted": "2026-06-10"},
        {"id": "cr-13", "organization_id": "org-com-cult", "motion_id": "motion-13",
         "text": "Dictamen unanime favorable. Se recomienda solicitar al DEM la denominacion del Paseo de los Derechos del Nino.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-arias", "date_submitted": "2026-06-03"},
        {"id": "cr-14", "organization_id": "org-com-leg", "motion_id": "motion-15",
         "text": "Dictamen por mayoria favorable. Se recomienda aprobar con modificaciones la reforma parcial de la Carta Organica Municipal.",
         "classification": "majority", "recommendation": "favorable",
         "rapporteur_id": "person-vischi", "date_submitted": "2026-06-17"},
        {"id": "cr-15", "organization_id": "org-com-cult", "motion_id": "motion-14",
         "text": "Dictamen unanime favorable. Se recomienda solicitar al DEM la implementacion del Boleto Estudiantil Gratuito.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-cuevas", "date_submitted": "2026-06-03"},
        {"id": "cr-16", "organization_id": "org-com-leg", "motion_id": "motion-16",
         "text": "Dictamen unanime favorable. Se recomienda solicitar al DEM el informe de ejecucion de obras publicas 2025-2026.",
         "classification": "unanimous", "recommendation": "favorable",
         "rapporteur_id": "person-bonpland", "date_submitted": "2026-06-17"},
    ]
    for cd_ in cr_data:
        session.add(CommitteeReport(**cd_))
    session.commit()
    print("  Dictamenes de Comision creados.")


def _seed_vote_events(session: OrmSession, motions_by_session: dict[str, list[str]]) -> dict[str, str]:
    # Idempotencia: si ya existen vote events, reconstruir el mapeo desde la base
    # para no dejar vote_event_id=None en las etapas legislativas.
    existing_ve = session.exec(select(VoteEvent)).all()
    if existing_ve:
        print("  Vote Events ya existen, omitiendo.")
        return {ve.motion_id: ve.id for ve in existing_ve if ve.motion_id}

    motion_to_session = {
        mid: eid
        for eid, mids in motions_by_session.items()
        for mid in mids
    }

    vote_events_meta = [
        ("ve-1", "motion-1", "VOT-2026-001", "2026-04-08T11:00:00"),
        ("ve-2", "motion-2", "VOT-2026-003", "2026-04-15T11:00:00"),
        ("ve-3", "motion-3", "VOT-2026-005", "2026-04-22T11:00:00"),
        ("ve-4", "motion-4", "VOT-2026-008", "2026-05-06T11:00:00"),
        ("ve-5", "motion-5", "VOT-2026-012", "2026-05-13T11:00:00"),
        ("ve-6", "motion-6", "VOT-2026-015", "2026-05-20T11:00:00"),
        ("ve-7", "motion-7", "VOT-2026-022", "2026-05-27T11:00:00"),
        ("ve-8", "motion-8", "VOT-2026-025", "2026-04-22T11:30:00"),
        ("ve-9", "motion-9", "VOT-2026-028", "2026-04-29T11:00:00"),
        ("ve-10", "motion-10", "VOT-2026-031", "2026-05-06T11:30:00"),
        ("ve-11", "motion-11", "VOT-2026-035", "2026-06-17T11:00:00"),
        ("ve-12", "motion-12", "VOT-2026-041", "2026-06-03T11:00:00"),
        ("ve-13", "motion-13", "VOT-2026-045", "2026-06-10T11:00:00"),
        ("ve-14", "motion-14", "VOT-2026-048", "2026-06-10T11:30:00"),
        ("ve-15", "motion-15", "VOT-2026-052", "2026-06-24T11:00:00"),
        ("ve-16", "motion-16", "VOT-2026-055", "2026-06-24T11:30:00"),
    ]

    motion_to_ve_id: dict[str, str] = {}
    for ve_id, motion_id, ident, start in vote_events_meta:
        event_id = motion_to_session[motion_id]
        ve = VoteEvent(
            id=ve_id, identifier=ident, motion_id=motion_id,
            organization_id="org-concejo", start_date=start,
            classification="nominal", result="pass",
            legislative_session_id=event_id,
        )
        session.add(ve)
        session.flush()
        motion_to_ve_id[motion_id] = ve.id

        options_by_person = _vote_option_by_person(event_id)
        yes_n = no_n = abs_n = 0
        for i, pid in enumerate(CONCEJALES):
            option_val = options_by_person[pid]
            if option_val == "yes":
                yes_n += 1
            elif option_val == "no":
                no_n += 1
            else:
                abs_n += 1
            session.add(Vote(
                id=f"vote-{ve_id}-p{i+1}", vote_event_id=ve_id,
                voter_id=pid, option=option_val,
                group="Concejal", role="Concejal", weight=1,
                sources=[],
            ))

        session.add(Count(id=f"count-{ve_id}-yes", vote_event_id=ve_id, option="yes", value=yes_n, sources=[]))
        session.add(Count(id=f"count-{ve_id}-no", vote_event_id=ve_id, option="no", value=no_n, sources=[]))
        session.add(Count(id=f"count-{ve_id}-absent", vote_event_id=ve_id, option="absent", value=abs_n, sources=[]))

    session.commit()
    print("  Votaciones, Votos y Conteos creados.")
    return motion_to_ve_id


def _seed_legislative_stages(session: OrmSession, motion_to_ve_id: dict):
    if session.exec(select(LegislativeStage).where(LegislativeStage.id == "ls-1")).first():
        print("  Etapas Legislativas ya existen, omitiendo.")
        return

    session_to_date = {f"event-sesion-{i+2:02d}-2026": d for i, (d, _, _, _) in enumerate(SESSION_DATES)}

    stages_data = [
        {"id": "ls-1", "motion_id": "motion-1", "stage": "first_reading", "date": "2026-03-15", "result": "pass"},
        {"id": "ls-2", "motion_id": "motion-1", "stage": "second_reading", "date": "2026-04-25", "result": "pass"},
        {"id": "ls-3", "motion_id": "motion-3", "stage": "general", "date": "2026-04-22", "result": "pass"},
        {"id": "ls-4", "motion_id": "motion-3", "stage": "particular", "date": "2026-04-22", "result": "pass"},
        {"id": "ls-5", "motion_id": "motion-5", "stage": "general", "date": "2026-05-13", "result": "pass"},
        {"id": "ls-6", "motion_id": "motion-5", "stage": "particular", "date": "2026-05-13", "result": "pass"},
        {"id": "ls-7", "motion_id": "motion-7", "stage": "general", "date": "2026-05-27", "result": "pass"},
        {"id": "ls-8", "motion_id": "motion-7", "stage": "particular", "date": "2026-05-27", "result": "pass"},
        {"id": "ls-9", "motion_id": "motion-10", "stage": "general", "date": "2026-05-06", "result": "pass"},
        {"id": "ls-10", "motion_id": "motion-10", "stage": "particular", "date": "2026-05-06", "result": "pass"},
        {"id": "ls-11", "motion_id": "motion-11", "stage": "first_reading", "date": "2026-06-17", "result": "pass"},
        {"id": "ls-12", "motion_id": "motion-11", "stage": "second_reading", "date": "2026-06-24", "result": "pass"},
    ]

    # Mociones sin etapas previas: para cada una se agrega general y particular en la fecha de su sesion de aprobacion.
    new_stage_motions = [
        ("motion-2", "event-sesion-03-2026"),
        ("motion-4", "event-sesion-06-2026"),
        ("motion-6", "event-sesion-08-2026"),
        ("motion-8", "event-sesion-04-2026"),
        ("motion-9", "event-sesion-05-2026"),
        ("motion-12", "event-sesion-10-2026"),
        ("motion-13", "event-sesion-11-2026"),
        ("motion-14", "event-sesion-11-2026"),
        ("motion-15", "event-sesion-13-2026"),
        ("motion-16", "event-sesion-13-2026"),
    ]
    ls_counter = len(stages_data)
    for motion_id, event_id in new_stage_motions:
        date_str = session_to_date[event_id]
        for stage in ("general", "particular"):
            ls_counter += 1
            stages_data.append({
                "id": f"ls-{ls_counter}",
                "motion_id": motion_id,
                "stage": stage,
                "date": date_str,
                "result": "pass",
            })

    for sd_ in stages_data:
        sd_["vote_event_id"] = motion_to_ve_id.get(sd_["motion_id"])
        session.add(LegislativeStage(**sd_))
    session.commit()
    print("  Etapas Legislativas creadas.")


def _seed_attendance(session: OrmSession):
    if session.exec(select(AttendanceRecord).where(AttendanceRecord.id == "ar-1")).first():
        print("  Registros de Asistencia ya existen, omitiendo.")
        return

    ar_counter = 0

    date_map = {f"event-sesion-{i+2:02d}-2026": d for i, (d, _, _, _) in enumerate(SESSION_DATES)}

    def _arrived_at(date_str: str, person_index: int) -> str:
        # Horario determinista de llegada: 08:50 + índice del concejal.
        if person_index < 10:
            hour, minute = 8, 50 + person_index
        else:
            hour, minute = 9, person_index - 10
        return f"{date_str}T{hour:02d}:{minute:02d}:00"

    def _record(e_id, date_str, pid, notices, withouts, permissions):
        nonlocal ar_counter
        ar_counter += 1
        if pid in notices:
            session.add(AttendanceRecord(
                id=f"ar-{ar_counter}", event_id=e_id, person_id=pid,
                status="absent_with_notice",
                justification="Justificacion presentada ante la Presidencia por razones personales.",
            ))
        elif pid in withouts:
            session.add(AttendanceRecord(
                id=f"ar-{ar_counter}", event_id=e_id, person_id=pid,
                status="absent_without_notice",
                justification="Sin justificacion presentada al momento de la sesion.",
            ))
        elif pid in permissions:
            session.add(AttendanceRecord(
                id=f"ar-{ar_counter}", event_id=e_id, person_id=pid,
                status="absent_with_permission",
                justification="Permiso concedido por la Presidencia del Concejo Deliberante.",
            ))
        else:
            person_index = CONCEJALES.index(pid)
            arrived = _arrived_at(date_str, person_index)
            session.add(AttendanceRecord(
                id=f"ar-{ar_counter}", event_id=e_id, person_id=pid,
                status="present", arrived_at=arrived,
            ))

    for e_id, (notices, withouts, permissions) in ABSENCE_PATTERNS.items():
        date_str = date_map[e_id]
        for pid in CONCEJALES:
            _record(e_id, date_str, pid, set(notices), set(withouts), set(permissions))

    # Asistencia para eventos especiales
    special_events = [
        ("event-apertura-2026", "2026-04-01", set(), set(), set()),
        ("event-preparatoria-2025", "2025-11-20", set(), set(), set()),
        ("event-extraordinaria-04-2025", "2025-12-23", {"person-cuevas", "person-bares"}, set(), set()),
    ]
    for e_id, date_str, notices, withouts, permissions in special_events:
        for pid in CONCEJALES:
            _record(e_id, date_str, pid, notices, withouts, permissions)

    session.commit()
    print("  Registros de Asistencia creados.")


def _seed_minutes(session: OrmSession):
    if session.exec(select(Minutes).where(Minutes.id == "min-1")).first():
        print("  Actas ya existen, omitiendo.")
        return

    all_events_for_minutes = [
        "event-apertura-2026", "event-preparatoria-2025", "event-extraordinaria-04-2025",
    ] + [f"event-sesion-{i+2:02d}-2026" for i in range(12)]

    event_names_min = {
        "event-apertura-2026": ("Apertura de Sesiones Ordinarias 2026", "2026-04-01"),
        "event-preparatoria-2025": ("Sesion Preparatoria", "2025-11-20"),
        "event-extraordinaria-04-2025": ("IV Sesion Extraordinaria", "2025-12-23"),
    }
    for i, (date_str, name, _, _) in enumerate(SESSION_DATES):
        event_names_min[f"event-sesion-{i+2:02d}-2026"] = (name, date_str)

    min_counter = 0
    for e_id in all_events_for_minutes:
        min_counter += 1
        ename, edate = event_names_min[e_id]
        approval = "pending" if "2026-06" in edate else "approved"
        text = (
            f"ACTA — {ename.upper()}\n"
            f"FECHA: {edate}\n\n"
            f"1. APERTURA: En la Ciudad de Paso de los Libres, Provincia de Corrientes, "
            f"a los {edate.split('-')[2]} dias del mes correspondiente, siendo las 09:00 horas, "
            f"se reune en el Recinto Presidente Arturo Frondizi el Concejo Deliberante "
            f"bajo la presidencia del Concejal Oscar Jorge Vischi, con la presencia del "
            f"Pro-Secretario Legislativo Fabian Hachen.\n\n"
            f"2. ASISTENCIA: Se constata la presencia de los senores concejales en el recinto. "
            f"Verificando el quorum reglamentario, el senor Presidente declara abierta la sesion.\n\n"
            f"3. CONSIDERACION DEL ACTA ANTERIOR: Puesta a consideracion el acta de la sesion anterior, "
            f"la misma es aprobada por unanimidad sin observaciones.\n\n"
            f"4. ASUNTOS ENTRADOS: Se da lectura a los asuntos entrados por Mesa de Entradas, "
            f"incluyendo notas, expedientes y proyectos remitidos por el Departamento Ejecutivo Municipal "
            f"y presentados por los senores concejales.\n\n"
            f"5. ORDEN DEL DIA: Se procede al tratamiento de los puntos incluidos en el Orden del Dia, "
            f"conforme al despacho de las comisiones intervinientes.\n\n"
            f"6. CLAUSURA: No habiendo mas asuntos que tratar, el senor Presidente da por finalizada "
            f"la sesion, convocando a los senores concejales para la proxima sesion ordinaria."
        )
        session.add(Minutes(
            id=f"min-{min_counter}", event_id=e_id,
            text=text, approval_status=approval,
            recorded_by_id="person-hachen",
        ))
    session.commit()
    print("  Actas creadas.")


def _seed_speeches(session: OrmSession):
    if session.exec(select(Speech).where(Speech.id == "speech-1")).first():
        print("  Discursos ya existen, omitiendo.")
        return

    speeches_data = [
        ("event-sesion-04-2026", "person-bonpland", "rapporteur", "speech",
         "Senor Presidente, senores concejales: vengo a fundamentar el despacho de la Comision de Legislacion, Hacienda y Obras Publicas sobre el proyecto de izamiento permanente de la Bandera Nacional. Es un acto de soberania y un simbolo de unidad que debe estar presente en todos los edificios publicos municipales.",
         "Intervencion en IV Sesion Ordinaria", "2026-04-22", 1),
        ("event-sesion-04-2026", "person-arias", "member", "speech",
         "Desde el Bloque Frente de Todos acompano este proyecto. La bandera argentina es el simbolo que nos une como nacion y su presencia permanente en nuestros edificios es un recordatorio de nuestra identidad.",
         "Intervencion en IV Sesion Ordinaria", "2026-04-22", 2),
        ("event-sesion-04-2026", "person-vera", "member", "interjection",
         "Senor Presidente, brevemente: este bloque apoya la iniciativa pero solicita que tambien se incluya el izamiento de la bandera provincial de Corrientes en igualdad de condiciones.",
         "Intervencion en IV Sesion Ordinaria", "2026-04-22", 3),
        ("event-sesion-06-2026", "person-baldi", "rapporteur", "speech",
         "Senor Presidente: la Comision de Cultura, Educacion y Salud Publica ha analizado el proyecto de Declaracion de Interes Municipal de la exhibicion El Museo del Guara. Esta muestra es un valioso aporte a la cultura local y regional, y merece el respaldo institucional de este Concejo.",
         "Intervencion en VI Sesion Ordinaria", "2026-05-06", 1),
        ("event-sesion-06-2026", "person-espinoza", "rapporteur", "speech",
         "Informo el despacho unanime favorable de la Comision de Cultura sobre el Programa Municipal de Recoleccion y Gestion de Colillas de Cigarrillos. Este proyecto aborda una problematica ambiental concreta que afecta nuestros espacios publicos.",
         "Informe de Comision en VI Sesion Ordinaria", "2026-05-06", 2),
        ("event-sesion-06-2026", "person-cuevas", "member", "speech",
         "Senor Presidente, quiero destacar la importancia de ambas iniciativas. La cultura y el medio ambiente son ejes fundamentales para el desarrollo de Paso de los Libres. Acompanamos con nuestro voto favorable.",
         "Intervencion en VI Sesion Ordinaria", "2026-05-06", 3),
        ("event-sesion-08-2026", "person-fernandez", "member", "speech",
         "Desde nuestro bloque solicitamos al DEM que gestione ante el gobierno provincial la creacion de una oficina de la DIPNA en Paso de los Libres. La Direccion Provincial de Ninez y Adolescencia debe tener presencia en nuestro municipio para atender las problematicas de nuestros jovenes.",
         "Intervencion en VIII Sesion Ordinaria", "2026-05-20", 1),
        ("event-sesion-08-2026", "person-barboza", "member", "speech",
         "Acompano el pedido de comunicacion. La ninez y la adolescencia son prioridad y necesitamos que el Estado provincial este presente con sus organismos de contencion en nuestra ciudad.",
         "Intervencion en VIII Sesion Ordinaria", "2026-05-20", 2),
        ("event-sesion-08-2026", "person-danuzzo", "member", "speech",
         "Senor Presidente, en relacion al proyecto de comunicacion, solicito que se adjunten al expediente las estadisticas locales sobre ninez en situacion de vulnerabilidad, para reforzar el pedido ante las autoridades provinciales.",
         "Intervencion en VIII Sesion Ordinaria", "2026-05-20", 3),
        ("event-sesion-10-2026", "person-vera", "member", "speech",
         "Senor Presidente: el Servicio Meteorologico Nacional es un organismo estrategico para la Republica Argentina. Ante las versiones de desfinanciamiento y posible cierre de estaciones meteorologicas, este Concejo debe manifestar su firme defensa del SMN y solicitar al Congreso Nacional su preservacion.",
         "Intervencion en X Sesion Ordinaria", "2026-06-03", 1),
        ("event-sesion-10-2026", "person-almeida", "member", "speech",
         "Quiero sumarme a la defensa del SMN. En una region como la nuestra, con actividad agropecuaria y riesgos hidricos, la informacion meteorologica confiable es indispensable. El retroceso en esta materia seria grave.",
         "Intervencion en X Sesion Ordinaria", "2026-06-03", 2),
        ("event-sesion-10-2026", "person-bonpland", "member", "speech",
         "Senor Presidente, desde la Presidencia de la Comision de Legislacion comparto la preocupacion. La resolucion que propone el Concejal Vera cuenta con el respaldo de este bloque. Pido que se vote favorablemente.",
         "Intervencion en X Sesion Ordinaria", "2026-06-03", 3),
        ("event-sesion-12-2026", "person-bonpland", "rapporteur", "speech",
         "Presento ante este pleno el Proyecto de Ordenanza para la creacion del Banco Solidario de Medicamentos del Municipio de Paso de los Libres. Esta iniciativa busca garantizar el acceso a medicamentos esenciales a los sectores mas vulnerables de nuestra comunidad.",
         "Intervencion en XII Sesion Ordinaria", "2026-06-17", 1),
        ("event-sesion-12-2026", "person-bares", "member", "speech",
         "Desde el Bloque Frente de Todos celebramos esta iniciativa. El acceso a la salud es un derecho y un Banco Solidario de Medicamentos es una herramienta concreta de inclusion social. Acompanamos plenamente el proyecto.",
         "Intervencion en XII Sesion Ordinaria", "2026-06-17", 2),
        ("event-sesion-12-2026", "person-nunez", "member", "speech",
         "Senor Presidente, quiero destacar que este proyecto es el resultado del trabajo conjunto entre los bloques y las organizaciones sociales de Paso de los Libres. Pido su aprobacion por unanimidad.",
         "Intervencion en XII Sesion Ordinaria", "2026-06-17", 3),
        ("event-sesion-13-2026", "person-vischi", "president", "speech",
         "Senores concejales: al finalizar el primer semestre legislativo del periodo 2026, quiero agradecer el compromiso y la dedicacion de cada uno de ustedes. Hemos sancionado ordenanzas trascendentes para nuestra ciudad y continuaremos trabajando con la misma responsabilidad.",
         "Cierre del primer semestre legislativo", "2026-06-24", 1),
        ("event-sesion-13-2026", "person-fernandez", "member", "speech",
         "Senor Presidente, en nombre del Bloque Frente de Todos, valoro el dialogo constructivo que hemos mantenido durante este semestre. Insto a continuar por este camino de respeto institucional y trabajo conjunto.",
         "Intervencion en XIII Sesion Ordinaria", "2026-06-24", 2),
        ("event-sesion-02-2026", "person-bonpland", "rapporteur", "speech",
         "Senor Presidente: la Comision de Legislacion, Hacienda y Obras Publicas ha emitido dictamen favorable unanime al Proyecto de Ordenanza de Reciclaje Urbano. Paso de los Libres necesita una politica integral de gestion de residuos solidos urbanos.",
         "Informe de Comision en II Sesion Ordinaria", "2026-04-08", 1),
        ("event-sesion-02-2026", "person-barboza", "member", "speech",
         "Acompano el dictamen. El reciclaje urbano no solo es una necesidad ambiental, sino tambien una oportunidad de generacion de empleo verde para nuestra ciudad. Solicito la incorporacion de un articulo sobre inclusion de cooperativas de recicladores.",
         "Intervencion en II Sesion Ordinaria", "2026-04-08", 2),
        ("event-sesion-09-2026", "person-nunez", "rapporteur", "speech",
         "Senor Presidente, elevo el despacho favorable sobre el Proyecto de Ordenanza de Regulacion de Vehiculos de Movilidad Personal. La proliferacion de monopatines electricos y otros VMP hace necesaria una normativa clara de circulacion y seguridad vial.",
         "Intervencion en IX Sesion Ordinaria", "2026-05-27", 1),
        ("event-sesion-09-2026", "person-arias", "member", "speech",
         "Solicito que el proyecto contemple la obligatoriedad del uso de casco para los conductores de VMP y la prohibicion de circulacion en veredas. Son vehiculos que alcanzan velocidades considerables y deben regularse adecuadamente.",
         "Intervencion en IX Sesion Ordinaria", "2026-05-27", 2),
        # Discursos de apertura
        ("event-apertura-2026", "person-faraldo", "mayor", "speech",
         "Senores concejales, funcionarios y vecinos de Paso de los Libres: es un honor inaugurar el periodo de sesiones ordinarias 2026. El Municipio y el Concejo Deliberante deben continuar trabajando en conjunto para mejorar la calidad de vida de todos los librenos.",
         "Discurso inaugural de apertura", "2026-04-01", 1),
        ("event-apertura-2026", "person-vischi", "president", "speech",
         "Senores concejales: damos inicio formal al periodo de sesiones ordinarias 2026. Asumimos este nuevo ano legislativo con el compromiso de representar a los vecinos, fiscalizar la gestion municipal y sancionar normas que respondan a las necesidades de la ciudad.",
         "Apertura del periodo de sesiones", "2026-04-01", 2),
        ("event-apertura-2026", "person-hachen", "secretary", "speech",
         "Senor Presidente: procedo a la lectura de los actos protocolares de apertura del periodo legislativo, invitando a las autoridades presentes a ocupar sus bancas conforme al orden establecido por la Mesa Directiva.",
         "Lectura de actos protocolares", "2026-04-01", 3),
    ]
    for idx, (eid, sid, role, stype, text, title, date, pos) in enumerate(speeches_data):
        session.add(Speech(
            id=f"speech-{idx+1}", event_id=eid, speaker_id=sid,
            text=text, role=role, type=stype, position=pos,
            title=title, date=date, attribution_text="Version taquigrafica",
        ))
    session.commit()
    print("  Discursos creados.")


def _seed_citizen_notes(session: OrmSession):
    if session.exec(select(CitizenNote).where(CitizenNote.id == "note-gomez")).first():
        print("  Notas Ciudadanas ya existen, omitiendo.")
        return

    notes_data = [
        {
            "id": "note-gomez",
            "tracking_number": "NOTA-2026-0001",
            "citizen_name": "Maria Gomez",
            "citizen_phone": "3772-456789",
            "citizen_document": "12.345.678",
            "delivered_by_name": "Juan Gomez (hijo)",
            "text": "Solicito reparacion de techo de vivienda ubicada en Bº 150 Viviendas, Manzana 3, Casa 8. La vivienda presenta filtraciones graves cada vez que llueve, con riesgo de derrumbe parcial del cielorraso de la habitacion principal.",
            "status": "completed",
            "is_urgent": False,
            "received_at": "2026-04-10T10:15:00",
            "received_by_id": "person-hachen",
            "organization_id": "org-concejo",
            "motion_id": "motion-1",
            "event_id": "event-sesion-02-2026",
            "committee_organization_id": "org-com-leg",
            "resolution_text": "Se otorga ayuda economica por un monto de $15.000 para reparacion de vivienda.",
            "resolution_date": "2026-04-29",
            "derived_to_dem": True,
            "derived_date": "2026-05-05",
            "derived_area": "Secretaria de Desarrollo Social",
            "internal_notes": "Se contacto a la Sra. Gomez, se le informo que la ayuda fue aprobada. Se derivo al DEM el 05/05/2026.",
        },
        {
            "id": "note-perez",
            "tracking_number": "NOTA-2026-0002",
            "citizen_name": "Juan Perez",
            "citizen_phone": "3772-123456",
            "citizen_document": "23.456.789",
            "text": "Solicito ayuda economica para la compra de medicamentos para mi esposa que padece diabetes. Adjunto receta medica del hospital local.",
            "status": "completed",
            "is_urgent": True,
            "received_at": "2026-04-08T09:30:00",
            "received_by_id": "person-hachen",
            "organization_id": "org-concejo",
            "motion_id": "motion-2",
            "event_id": "event-sesion-03-2026",
            "committee_organization_id": "org-com-cult",
            "resolution_text": "Se otorga ayuda economica por un monto de $20.000 para compra de medicamentos.",
            "resolution_date": "2026-04-15",
            "derived_to_dem": True,
            "derived_date": "2026-04-20",
            "derived_area": "Secretaria de Salud",
            "internal_notes": "Caso urgente por razones de salud. Se trato en la primer sesion disponible.",
        },
        {
            "id": "note-escuela",
            "tracking_number": "NOTA-2026-0003",
            "citizen_name": "Escuela Nº 247 Dr. Juan B. Alberdi",
            "citizen_phone": "3772-789012",
            "delivered_by_name": "Maria Lopez (Directora)",
            "text": "Solicitamos colaboracion con ropa para el acto patrio del 25 de Mayo. Necesitamos vestimenta de epoca para 30 alumnos de 4to grado.",
            "status": "resolved",
            "is_urgent": False,
            "received_at": "2026-04-20T11:00:00",
            "received_by_id": "person-hachen",
            "organization_id": "org-concejo",
            "motion_id": "motion-5",
            "event_id": "event-sesion-07-2026",
            "committee_organization_id": "org-com-cult",
            "resolution_text": "Se resuelve colaborar con la compra de telas y materiales para la confeccion de vestimenta de epoca. Monto asignado: $10.000.",
            "resolution_date": "2026-05-13",
            "internal_notes": "Gestion exitosa. La escuela retiro los materiales el 15/05/2026.",
        },
        {
            "id": "note-lopez",
            "tracking_number": "NOTA-2026-0004",
            "citizen_name": "Roberto Lopez",
            "citizen_phone": "3772-345678",
            "text": "Reclamo por falta de alumbrado publico en Bº 150 Viviendas, calles Manzana 3 y Manzana 4. Hace 3 meses que no funcionan las luminarias, generando inseguridad para los vecinos.",
            "status": "in_committee",
            "is_urgent": False,
            "received_at": "2026-06-22T09:00:00",
            "received_by_id": "person-hachen",
            "organization_id": "org-concejo",
            "event_id": "event-sesion-11-2026",
            "committee_organization_id": "org-com-leg",
            "internal_notes": "Se derivo a la Comision de Legislacion para su analisis. Se espera dictamen.",
        },
        {
            "id": "note-martinez",
            "tracking_number": "NOTA-2026-0005",
            "citizen_name": "Juana Martinez",
            "citizen_phone": "3772-901234",
            "text": "Solicito arreglo de calle en Bº Las Flores, calle Los Jasmines entre Los Lirios y Los Claveles. La calle esta intransitable, con pozos de gran profundidad.",
            "status": "archived",
            "is_urgent": False,
            "received_at": "2026-05-05T09:45:00",
            "received_by_id": "person-hachen",
            "organization_id": "org-concejo",
            "internal_notes": "El municipio ya realizo el arreglo de la calle antes del tratamiento en el Concejo. Se archiva la nota por resolverse por otra via.",
        },
        {
            "id": "note-ruiz",
            "tracking_number": "NOTA-2026-0006",
            "citizen_name": "Carlos Ruiz",
            "citizen_phone": "3772-567890",
            "citizen_document": "34.567.890",
            "text": "Solicito traslado medico urgente a Corrientes capital para mi hijo de 8 años que requiere cirugia pediatrica de alta complejidad. Adjunto certificado medico.",
            "status": "in_agenda",
            "is_urgent": True,
            "received_at": "2026-07-10T08:00:00",
            "received_by_id": "person-hachen",
            "organization_id": "org-concejo",
            "event_id": "event-sesion-13-2026",
            "internal_notes": "Nota urgente. Se incluyo en el Orden del Dia del martes proximo.",
        },
        {
            "id": "note-club",
            "tracking_number": "NOTA-2026-0007",
            "citizen_name": "Club Atletico Libres",
            "citizen_phone": "3772-234567",
            "delivered_by_name": "Ramon Sosa (Presidente)",
            "text": "Solicitamos materiales deportivos para las categorias inferiores del club: pelotas de futbol (10), conos de entrenamiento (20) y pecheras (15). El club cuenta con 120 niños y niñas en sus divisiones formativas.",
            "status": "dispatched",
            "is_urgent": False,
            "received_at": "2026-06-10T10:30:00",
            "received_by_id": "person-hachen",
            "organization_id": "org-concejo",
            "event_id": "event-sesion-10-2026",
            "committee_organization_id": "org-com-cult",
            "internal_notes": "La Comision de Cultura emitio despacho favorable. Se tratara en votacion la proxima sesion.",
        },
        {
            "id": "note-diaz",
            "tracking_number": "NOTA-2026-0008",
            "citizen_name": "Rosa Diaz",
            "citizen_phone": "3772-890123",
            "text": "Reclamo por falta de recoleccion de residuos en Bº Santa Rosa. Hace 2 semanas que el camion recolector no pasa por nuestra calle, acumulandose basura en las esquinas con el consiguiente riesgo sanitario.",
            "status": "received",
            "is_urgent": False,
            "received_at": "2026-07-21T09:00:00",
            "received_by_id": "person-hachen",
            "organization_id": "org-concejo",
        },
    ]
    for nd in notes_data:
        session.add(CitizenNote(**nd))
    session.commit()
    print("  Notas Ciudadanas creadas.")


def _seed_document_templates(session: OrmSession):
    if session.exec(select(DocumentTemplate).where(DocumentTemplate.id == "template-resolution-01")).first():
        print("  Plantillas de Documentos ya existen, omitiendo.")
        return

    templates_data = [
        {
            "id": "template-resolution-01",
            "name": "Resolucion de ayuda economica",
            "description": "Plantilla para resoluciones que otorgan ayuda economica a ciudadanos. Usar con notas de pedido de asistencia.",
            "template_type": "resolution",
            "content": (
                "VISTO:\n"
                "La nota presentada por {{citizen_name}} con tracking {{tracking_number}}, "
                "mediante la cual solicita {{note_text}}.\n\n"
                "CONSIDERANDO:\n"
                "Que la solicitante ha demostrado fehacientemente la necesidad de asistencia.\n"
                "Que el Concejo Deliberante tiene la facultad de otorgar ayudas economicas con "
                "caracter de urgente.\n\n"
                "POR ELLO:\n"
                "EL CONCEJO DELIBERANTE DE PASO DE LOS LIBRES RESUELVE:\n\n"
                "ARTICULO 1°: Otorgar una ayuda economica de ${{amount}} "
                "(PESOS: {{amount}}) a la Sra. {{citizen_name}}, "
                "para ser destinado a la compra de los elementos solicitados.\n\n"
                "ARTICULO 2°: La presente resolucion sera refrendada por el "
                "Sr. Secretario del Concejo Deliberante.\n\n"
                "ARTICULO 3°: Registrese, comuniquese al DEM, publiquese y archivese.\n\n"
                "Dado en el Recinto del Concejo Deliberante de Paso de los Libres, "
                "a los {{resolution_date}}."
            ),
            "is_active": True,
        },
        {
            "id": "template-resolution-02",
            "name": "Resolucion de derivacion al DEM",
            "description": "Plantilla para resoluciones que derivan un pedido al Departamento Ejecutivo Municipal.",
            "template_type": "resolution",
            "content": (
                "VISTO:\n"
                "La nota presentada con tracking {{tracking_number}}, "
                "mediante la cual se solicita {{note_text}}.\n\n"
                "CONSIDERANDO:\n"
                "Que la problematica planteada es de competencia del Departamento Ejecutivo Municipal.\n"
                "Que corresponde al Concejo Deliberante derivar los pedidos de los vecinos "
                "al area correspondiente del municipio.\n\n"
                "POR ELLO:\n"
                "EL CONCEJO DELIBERANTE DE PASO DE LOS LIBRES RESUELVE:\n\n"
                "ARTICULO 1°: Derivar la presente nota al Departamento Ejecutivo Municipal, "
                "especificamente al area de {{derived_area}}, para su tratamiento y resolucion.\n\n"
                "ARTICULO 2°: Solicitar al DEM que informe al Concejo Deliberante sobre "
                "las acciones realizadas en un plazo no mayor a 30 dias.\n\n"
                "ARTICULO 3°: Registrese, comuniquese, publiquese y archivese.\n\n"
                "Dado en el Recinto del Concejo Deliberante de Paso de los Libres, "
                "a los {{resolution_date}}."
            ),
            "is_active": True,
        },
        {
            "id": "template-ordinance-01",
            "name": "Ordenanza estandar",
            "description": "Plantilla base para proyectos de ordenanza municipal.",
            "template_type": "ordinance",
            "content": (
                "VISTO:\n"
                "La necesidad de regular {{note_text}} en el ambito "
                "del Municipio de Paso de los Libres.\n\n"
                "CONSIDERANDO:\n"
                "Que el Concejo Deliberante tiene la facultad de sancionar ordenanzas "
                "conforme al Articulo {{article_number}} de la Carta Organica Municipal.\n"
                "Que es atribucion de este Cuerpo legislar para el bienestar general "
                "de los vecinos de Paso de los Libres.\n\n"
                "POR ELLO:\n"
                "EL CONCEJO DELIBERANTE DE PASO DE LOS LIBRES SANCIONA CON FUERZA DE ORDENANZA:\n\n"
                "ARTICULO 1°: ... (completar)\n\n"
                "ARTICULO 2°: ... (completar)\n\n"
                "ARTICULO 3°: La presente ordenanza entrara en vigencia a partir "
                "de su publicacion en el Boletin Oficial Municipal.\n\n"
                "ARTICULO 4°: Registrese, comuniquese al DEM, publiquese y archivese.\n\n"
                "Dado en el Recinto del Concejo Deliberante de Paso de los Libres, "
                "en sesion del {{session_date}}."
            ),
            "is_active": True,
        },
        {
            "id": "template-communication-01",
            "name": "Comunicacion de evento",
            "description": "Plantilla para comunicar al DEM sobre un evento o resolucion del Concejo.",
            "template_type": "communication",
            "content": (
                "COMUNICACION N° _____\n\n"
                "AL SENOR INTENDENTE MUNICIPAL DE PASO DE LOS LIBRES\n\n"
                "El Concejo Deliberante de Paso de los Libres tiene el agrado de "
                "dirigirse al Senor Intendente para comunicarle que en la sesion "
                "del {{session_date}}, este Cuerpo ha resuelto:\n\n"
                "{{resolution_text}}\n\n"
                "Se remite la presente para su conocimiento y efectos correspondientes.\n\n"
                "Saludamos al Sr. Intendente con atenta consideracion.\n\n"
                "Dado en el Recinto del Concejo Deliberante de Paso de los Libres, "
                "a los {{resolution_date}}."
            ),
            "is_active": True,
        },
        {
            "id": "template-agenda-01",
            "name": "Orden del Dia tipo",
            "description": "Estructura estandar del Orden del Dia para sesiones ordinarias.",
            "template_type": "agenda",
            "content": (
                "ORDEN DEL DIA\n"
                "SESION ORDINARIA DEL {{session_date}}\n\n"
                "1. IZAMIENTO DE LA BANDERA NACIONAL\n\n"
                "2. CONSIDERACION DEL ACTA ANTERIOR\n"
                "   Acta correspondiente a la sesion anterior.\n\n"
                "3. COMUNICACIONES DE LA PRESIDENCIA\n"
                "   Lectura de notas y comunicaciones oficiales.\n\n"
                "4. DESPACHOS DE COMISION\n"
                "   4.1 Comision de Legislacion, Hacienda y Obras Publicas\n"
                "   4.2 Comision de Cultura, Educacion, Salud Publica, Accion Social,\n"
                "       Ecologia, Medio Ambiente, Mercosur, Deportes, Turismo, Prensa y Propaganda\n\n"
                "5. PROYECTOS\n"
                "   5.1 Proyectos de Ordenanza\n"
                "   5.2 Proyectos de Resolucion\n"
                "   5.3 Proyectos de Declaracion\n"
                "   5.4 Proyectos de Comunicacion\n\n"
                "6. DEBATE GENERAL\n"
                "   Discusion de temas generales de interes municipal.\n\n"
                "7. CLAUSURA\n"
                "   Arreo de la Bandera Nacional."
            ),
            "is_active": True,
        },
    ]
    for td in templates_data:
        session.add(DocumentTemplate(**td))
    session.commit()
    print("  Plantillas de Documentos creadas.")


def seed_db(session: OrmSession | None = None):
    if session is not None:
        _seed_data(session)
    else:
        print("Iniciando el sembrado de base de datos con datos reales del Concejo Deliberante de Paso de los Libres...")
        init_db()
        with Session(engine) as sess:
            _seed_data(sess)


if __name__ == "__main__":
    seed_db()
