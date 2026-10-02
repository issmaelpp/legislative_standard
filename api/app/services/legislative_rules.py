from datetime import date, timedelta


def add_business_days(start: date, days: int) -> date:
    """Suma dias habiles (lun-vie). Feriados NO contemplados (documentado)."""
    current = start
    added = 0
    while added < days:
        current += timedelta(days=1)
        if current.weekday() < 5:
            added += 1
    return current


def compute_report_deadline(notification_date: date, extended: bool = False) -> date:
    """Art. 28 RI: 30 dias habiles; con prorroga, +15 dias habiles."""
    base_days = 30
    if extended:
        base_days += 15
    return add_business_days(notification_date, base_days)


def validate_double_reading(session, motion_id: str, stage_date: date) -> None:
    """Art. 55 COM: exige first_reading previa y >= 10 dias corridos entre lecturas."""
    from fastapi import HTTPException, status
    from app.models.legislative_stage import LegislativeStage
    from app.models.motion import Motion
    from sqlmodel import select

    motion = session.get(Motion, motion_id)
    if not motion:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Motion with ID '{motion_id}' not found"
        )

    first_reading = session.exec(
        select(LegislativeStage).where(
            LegislativeStage.motion_id == motion_id,
            LegislativeStage.stage == "first_reading"
        )
    ).first()

    if not first_reading:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Art. 55 COM: la primera lectura debe existir antes de la segunda lectura"
        )

    if first_reading.date:
        first_date = date.fromisoformat(first_reading.date)
    else:
        first_date = first_reading.created_at.date()

    if (stage_date - first_date).days < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Art. 55 COM: deben mediar al menos 10 dias corridos entre la primera y segunda lectura"
        )