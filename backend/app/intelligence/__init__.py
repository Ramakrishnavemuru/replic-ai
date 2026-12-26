from fastapi import APIRouter

from . import claims, discovery, library, pipeline, research_api, studies, workspaces


def install(app, user, session, owned, owned_paper, delete_project, delete_paper):
    router = APIRouter(prefix="/api/v1", tags=["Paper intelligence"])
    pipeline.setup(app)
    workspaces.install(app, router, user, session, owned, delete_project)
    library.install(app, router, user, session, owned, owned_paper, delete_paper)
    claims.install(app, router, user, session, owned_paper)
    research_api.install(app, router, user, session, owned, owned_paper)
    studies.install(app, router, user, session, owned)
    discovery.install(app, router, user, session, owned, owned_paper)
    from . import datasets, lab_api, portfolio

    portfolio.install(app, router, user, session, owned)
    from . import publication

    publication.install(router, user, session, owned)

    datasets.install(app, router, user, session, owned, owned_paper)
    lab_api.install(app, router, user, session, owned, owned_paper)
    from .agents import api

    api.install(app, user, session, owned)
    app.include_router(router)
