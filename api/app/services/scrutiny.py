from sqlmodel import Session, select, func

from app.models.vote import Vote
from app.models.vote_event import VoteEvent, MotionResult
from app.models.enums import MotionRequirement
from app.models.motion import Motion


def recompute_counts(session: Session, vote_event_id: str) -> dict:
    """Cuenta votes por option y persiste en VoteEvent.counts (JSON)."""
    vote_event = session.get(VoteEvent, vote_event_id)
    if not vote_event:
        return {}

    votes = session.exec(
        select(Vote).where(Vote.vote_event_id == vote_event_id)
    ).all()

    counts: dict[str, int] = {}
    for v in votes:
        opt = v.option.value if hasattr(v.option, 'value') else str(v.option)
        counts[opt] = counts.get(opt, 0) + 1

    vote_event.counts = counts
    session.add(vote_event)
    session.commit()
    return counts


def derive_result(
    counts: dict,
    requirement: MotionRequirement | None,
    total_members: int
) -> tuple[MotionResult | None, bool]:
    """Devuelve (result, is_tie).

    simple_majority:     yes > no (emitidos = yes+no)
    absolute_majority:   yes > emitidos/2
    two_thirds:          yes >= ceil(2/3 * total_members)
    unanimity:           no == 0 y yes > 0
    double_reading/None: simple_majority (default documentado)
    """
    import math
    yes = counts.get("yes", 0)
    no = counts.get("no", 0)
    emitted = yes + no

    if emitted == 0:
        return None, False

    req = requirement or MotionRequirement.SIMPLE_MAJORITY

    if req == MotionRequirement.UNANIMITY:
        if no == 0 and yes > 0:
            return MotionResult.PASS, False
    elif req == MotionRequirement.TWO_THIRDS:
        threshold = math.ceil(2 / 3 * total_members)
        if yes >= threshold:
            return MotionResult.PASS, False
    elif req == MotionRequirement.ABSOLUTE_MAJORITY:
        if yes > emitted / 2:
            return MotionResult.PASS, False
    else:
        if yes > no:
            return MotionResult.PASS, False

    if yes == no:
        return None, True
    return MotionResult.FAIL, False


def get_total_members(session: Session, organization_id: str) -> int | None:
    """Obtiene total de miembros de la organizacion con membresias activas."""
    from app.models.membership import Membership
    count = session.exec(
        select(Membership).where(
            Membership.organization_id == organization_id,
        )
    )
    members = list(count)
    if members:
        return len(set(m.person_id for m in members))
    return None