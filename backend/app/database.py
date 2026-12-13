import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@127.0.0.1:5432/el_pizarron",
)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

_SCHEMA_CHECKED = False


def ensure_hierarchy_columns() -> None:
    global _SCHEMA_CHECKED
    if _SCHEMA_CHECKED:
        return
    with engine.begin() as conn:
        dialect = engine.dialect.name
        if dialect == "postgresql":
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS username VARCHAR(100)"))
            conn.execute(
                text(
                    """
                    UPDATE users
                    SET username = CASE
                        WHEN EXISTS (
                            SELECT 1 FROM users u2
                            WHERE lower(split_part(u2.email, '@', 1)) = lower(split_part(users.email, '@', 1))
                              AND u2.id < users.id
                        )
                        THEN lower(split_part(email, '@', 1)) || '_' || id::text
                        ELSE lower(split_part(email, '@', 1))
                    END
                    WHERE username IS NULL OR btrim(username) = ''
                    """
                )
            )
            conn.execute(text("ALTER TABLE users ALTER COLUMN username SET NOT NULL"))
            conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_username ON users (username)"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS club VARCHAR(50) NOT NULL DEFAULT 'FC Barcelona'"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS manager_id INTEGER REFERENCES users(id) ON DELETE SET NULL"))
            conn.execute(text("ALTER TABLE tactics ADD COLUMN IF NOT EXISTS opponent_lineup_analysis TEXT"))
        elif dialect == "sqlite":
            user_cols = [row[1] for row in conn.execute(text("PRAGMA table_info(users)"))]
            if "username" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN username VARCHAR(100) NOT NULL DEFAULT ''"))
                conn.execute(text("UPDATE users SET username = substr(email, 1, instr(email, '@') - 1) || '_' || id WHERE username = ''"))
            if "club" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN club VARCHAR(50) NOT NULL DEFAULT 'FC Barcelona'"))
            if "manager_id" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN manager_id INTEGER REFERENCES users(id)"))
            tactic_cols = [row[1] for row in conn.execute(text("PRAGMA table_info(tactics)"))]
            if "opponent_lineup_analysis" not in tactic_cols:
                conn.execute(text("ALTER TABLE tactics ADD COLUMN opponent_lineup_analysis TEXT"))
    _SCHEMA_CHECKED = True


def get_db():
    ensure_hierarchy_columns()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
