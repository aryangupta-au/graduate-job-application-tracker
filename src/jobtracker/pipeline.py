from .errors import InvalidTransitionError
from .models import Stage

ALLOWED_TRANSITIONS = {
    Stage.SAVED: {Stage.APPLIED, Stage.REJECTED},
    Stage.APPLIED: {Stage.SCREENING, Stage.REJECTED},
    Stage.SCREENING: {Stage.INTERVIEW, Stage.REJECTED},
    Stage.INTERVIEW: {Stage.OFFER, Stage.REJECTED},
    Stage.OFFER: set(),
    Stage.REJECTED: {Stage.SAVED},  # reopen a mistakenly closed application
}

def can_transition(current, target):
    return Stage(target) in ALLOWED_TRANSITIONS[Stage(current)]

def transition(repo, application_id, target, today, note="", resume_version=None):
    """Move an application through the pipeline, recording a stage event.

    Dates are supplied by the caller so behaviour is deterministic in tests.
    """
    app = repo.get_application(application_id)
    target = Stage(target)
    if target == app.stage:
        raise InvalidTransitionError(f"Application is already in stage {target.value}")
    if not can_transition(app.stage, target):
        raise InvalidTransitionError(
            f"Cannot move from {app.stage.value} to {target.value}")
    previous = app.stage
    app.stage = target
    app.updated_date = today
    app.last_contact_date = today
    if target == Stage.APPLIED and app.applied_date is None:
        app.applied_date = today
    if resume_version:
        app.resume_version = resume_version
    repo.update_application(app)
    repo.add_stage_event(application_id, previous.value, target.value, today, note)
    return repo.get_application(application_id)

def next_stages(stage):
    return sorted(s.value for s in ALLOWED_TRANSITIONS[Stage(stage)])
