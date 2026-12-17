import app as m
from sqlalchemy import inspect, text

app = getattr(m, "app", None) or m.create_app()

with app.app_context():
    db = app.extensions["sqlalchemy"]
    insp = inspect(db.engine)
    q = db.engine.dialect.identifier_preparer.quote

    with db.engine.begin() as conn:
        for table in db.metadata.tables.values():
            if not insp.has_table(table.name):
                print("Missing table:", table.name)
                continue
            existing = {c["name"].lower() for c in insp.get_columns(table.name)}
            for col in table.columns:
                if col.name.lower() not in existing:
                    col_type = col.type.compile(db.engine.dialect)
                    conn.execute(text(
                        f"ALTER TABLE {q(table.name)} ADD COLUMN {q(col.name)} {col_type} NULL"
                    ))
                    print("Added:", table.name, col.name)
print("Done")