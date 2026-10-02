from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlmodel import Session, select
from typing import List, Optional
import uuid
import hashlib

from app.db import get_session
from app.models.document_template import (
    DocumentTemplate, DocumentTemplateCreate, DocumentTemplateRead,
    DocumentTemplatePatch, TemplateRenderRequest, TemplateRenderResponse,
)
from app.models.citizen_note import CitizenNote
from app.models.motion import Motion
from app.models.generated_document import GeneratedDocument, GeneratedDocumentRead
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User
from app.services.templates import (
    build_note_context, build_motion_context,
    build_institutional_context, render_template,
)
from app.services.documents import generate_pdf

router = APIRouter(prefix="/templates", tags=["Document Templates"])


@router.get("/", response_model=List[DocumentTemplateRead])
def read_templates(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    template_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional),
):
    """Listar plantillas con filtros opcionales."""
    statement = select(DocumentTemplate)
    if template_type:
        statement = statement.where(DocumentTemplate.template_type == template_type)
    if is_active is not None:
        statement = statement.where(DocumentTemplate.is_active == is_active)
    statement = statement.offset(offset).limit(limit)
    templates = session.exec(statement).all()
    return templates


@router.get("/{template_id}", response_model=DocumentTemplateRead)
def read_template(
    template_id: str,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional),
):
    """Obtener una plantilla por ID."""
    template = session.get(DocumentTemplate, template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"DocumentTemplate with ID '{template_id}' not found"
        )
    return template


@router.post("/", response_model=DocumentTemplateRead, status_code=status.HTTP_201_CREATED)
def create_template(
    template: DocumentTemplateCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE)),
):
    """Crear una nueva plantilla de documento."""
    db_template = DocumentTemplate.model_validate(template)
    if not db_template.id:
        db_template.id = f"template-{uuid.uuid4().hex[:12]}"

    session.add(db_template)
    session.commit()
    session.refresh(db_template)
    return db_template


@router.put("/{template_id}", response_model=DocumentTemplateRead)
def update_template(
    template_id: str,
    template_data: DocumentTemplateCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE)),
):
    """Actualizar completamente una plantilla."""
    db_template = session.get(DocumentTemplate, template_id)
    if not db_template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"DocumentTemplate with ID '{template_id}' not found"
        )

    update_data = template_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_template, key, value)

    session.add(db_template)
    session.commit()
    session.refresh(db_template)
    return db_template


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(
    template_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE)),
):
    """Desactivar una plantilla (soft delete: is_active=False)."""
    db_template = session.get(DocumentTemplate, template_id)
    if not db_template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"DocumentTemplate with ID '{template_id}' not found"
        )
    db_template.is_active = False
    session.add(db_template)
    session.commit()
    return None


def _render_and_persist(
    template_id: str, render_request: TemplateRenderRequest,
    session: Session, current_user: User | None,
):
    template = session.get(DocumentTemplate, template_id)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"DocumentTemplate with ID '{template_id}' not found"
        )

    note_id = render_request.citizen_note_id
    motion_id = render_request.motion_id

    if note_id and motion_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide exactly one of citizen_note_id or motion_id, not both"
        )
    if not note_id and not motion_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either citizen_note_id or motion_id"
        )

    context = {}
    org_id = None
    source_type = ""
    source_id = ""
    source_tracking = None
    source_identifier = None

    if note_id:
        note = session.get(CitizenNote, note_id)
        if not note:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"CitizenNote with ID '{note_id}' not found"
            )
        org_id = note.organization_id
        context = build_note_context(session, note)
        source_type = "note"
        source_id = note_id
        source_tracking = note.tracking_number

    if motion_id:
        motion = session.get(Motion, motion_id)
        if not motion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Motion with ID '{motion_id}' not found"
            )
        org_id = motion.organization_id
        context = build_motion_context(session, motion)
        source_type = "motion"
        source_id = motion_id
        source_identifier = motion.identifier

    institutional = build_institutional_context(session, org_id)
    full_context = {**institutional, **context}

    rendered_text, unresolved = render_template(template.content, full_context)

    content_hash = hashlib.sha256(rendered_text.encode("utf-8")).hexdigest()

    doc_identifier = None
    if source_identifier:
        doc_identifier = f"{template.template_type.value.upper()}-{source_identifier}"
    elif source_tracking:
        doc_identifier = f"{template.template_type.value.upper()}-{source_tracking}"

    doc = GeneratedDocument(
        id=f"gendoc-{uuid.uuid4().hex[:12]}",
        template_id=template_id,
        citizen_note_id=note_id,
        motion_id=motion_id,
        document_identifier=doc_identifier,
        rendered_text=rendered_text,
        content_hash=content_hash,
        rendered_by_id=current_user.id if current_user else None,
    )
    session.add(doc)
    session.commit()
    session.refresh(doc)

    return TemplateRenderResponse(
        rendered_content=rendered_text,
        template_name=template.name,
        citizen_note_tracking=source_tracking,
        motion_identifier=source_identifier,
        unresolved_placeholders=unresolved,
        source_type=source_type,
        source_id=source_id,
    ), template, full_context, institutional


@router.post("/{template_id}/render", response_model=TemplateRenderResponse)
def render_template_endpoint(
    template_id: str,
    render_request: TemplateRenderRequest,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional),
):
    """Renderizar plantilla con los datos de una nota ciudadana o una mocion."""
    response, _template, _context, _inst = _render_and_persist(
        template_id, render_request, session, current_user
    )
    return response


@router.post("/{template_id}/render-pdf")
def render_template_pdf(
    template_id: str,
    render_request: TemplateRenderRequest,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional),
):
    """Renderizar plantilla y devolver PDF."""
    _resp, template, _context, institutional = _render_and_persist(
        template_id, render_request, session, current_user
    )

    doc_type = template.template_type.value
    doc_identifier = _resp.citizen_note_tracking or _resp.motion_identifier or "documento"

    pdf_bytes = generate_pdf(
        rendered_text=_resp.rendered_content,
        document_type=doc_type,
        identifier=doc_identifier,
        council_name=institutional.get("council_name", ""),
        president_name=institutional.get("president_name", ""),
        secretary_name=institutional.get("secretary_name", ""),
    )

    filename = f"{doc_type}-{doc_identifier}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/generated-documents/", response_model=List[GeneratedDocumentRead])
def list_generated_documents(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    motion_id: Optional[str] = None,
    citizen_note_id: Optional[str] = None,
    session: Session = Depends(get_session),
    _current_user: User | None = Depends(get_current_user_optional),
):
    """Listar documentos generados con filtros opcionales por origen."""
    statement = select(GeneratedDocument)
    if motion_id:
        statement = statement.where(GeneratedDocument.motion_id == motion_id)
    if citizen_note_id:
        statement = statement.where(GeneratedDocument.citizen_note_id == citizen_note_id)
    statement = statement.offset(offset).limit(limit).order_by(GeneratedDocument.created_at.desc())  # type: ignore[attr-defined]
    return session.exec(statement).all()


@router.get("/generated-documents/{doc_id}", response_model=GeneratedDocumentRead)
def read_generated_document(
    doc_id: str,
    session: Session = Depends(get_session),
    _current_user: User | None = Depends(get_current_user_optional),
):
    """Obtener un documento generado por ID."""
    doc = session.get(GeneratedDocument, doc_id)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"GeneratedDocument with ID '{doc_id}' not found"
        )
    return doc
