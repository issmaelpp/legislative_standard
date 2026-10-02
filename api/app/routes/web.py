from typing import Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlmodel import Session, select

from app.db import get_session
from app.core.auth import AuthService
from app.models.person import Person
from app.models.user import User
from app.dependencies.auth import get_current_user_from_cookie


router = APIRouter(tags=["Web"])


@router.get("/")
def index(request: Request, user: Optional[User] = Depends(get_current_user_from_cookie)):
    return request.app.state.templates.TemplateResponse(
        "index.html", {"request": request, "current_user": user}
    )


@router.get("/auth/login")
def login_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        "auth/login.html", {"request": request}
    )


@router.post("/auth/login")
def login_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session)
):
    auth_service = AuthService(session)
    try:
        tokens = auth_service.login(email, password)
    except HTTPException as e:
        return request.app.state.templates.TemplateResponse(
            "auth/login.html", {"request": request, "error": e.detail}, status_code=e.status_code
        )

    response = RedirectResponse(url="/", status_code=302)
    response.set_cookie(
        key="access_token",
        value=tokens.access_token,
        httponly=True,
        max_age=1800,
        samesite="lax"
    )
    return response


@router.get("/auth/register")
def register_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        "auth/register.html", {"request": request}
    )


@router.post("/auth/register")
def register_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(""),
    session: Session = Depends(get_session)
):
    auth_service = AuthService(session)
    try:
        auth_service.register(email, password, full_name or None)
    except HTTPException as e:
        return request.app.state.templates.TemplateResponse(
            "auth/register.html", {"request": request, "error": e.detail}, status_code=e.status_code
        )

    return RedirectResponse(url="/auth/login?registered=1", status_code=302)


@router.get("/auth/logout")
def logout():
    response = RedirectResponse(url="/", status_code=302)
    response.delete_cookie("access_token")
    return response


@router.get("/people")
def people_list(
    request: Request,
    name: Optional[str] = None,
    session: Session = Depends(get_session),
    user: Optional[User] = Depends(get_current_user_from_cookie)
):
    statement = select(Person)
    if name:
        statement = statement.where(Person.name.contains(name))
    statement = statement.order_by(Person.name).limit(100)
    people = session.exec(statement).all()

    return request.app.state.templates.TemplateResponse(
        "people/list.html", {
            "request": request,
            "current_user": user,
            "people": people,
            "search": name
        }
    )


@router.get("/people/{person_id}")
def person_detail(
    request: Request,
    person_id: str,
    session: Session = Depends(get_session),
    user: Optional[User] = Depends(get_current_user_from_cookie)
):
    person = session.get(Person, person_id)
    if not person:
        raise HTTPException(status_code=404, detail="Legislador no encontrado")

    return request.app.state.templates.TemplateResponse(
        "people/detail.html", {
            "request": request,
            "current_user": user,
            "person": person
        }
    )
