from alembic import context

from backend.app import db
from backend.app.intelligence import models, research_models, lab_models  # noqa: F401
from backend.app.intelligence.agents import records  # noqa: F401
from backend.app.intelligence.config import Config


def migrate(connection):
    context.configure(connection=connection, target_metadata=db.Base.metadata, render_as_batch=True)
    with context.begin_transaction():
        context.run_migrations()


supplied = context.config.attributes.get("connection")
if supplied is not None:
    migrate(supplied)
else:
    with db.make_engine(Config().database_url).begin() as connection:
        migrate(connection)
