from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))

from app.db.seed import seed_all  # noqa: E402
from app.db.session import Base, SessionLocal, engine  # noqa: E402
from app.models import entities  # noqa: F401,E402


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_all(db)
    print("Seed data generated successfully.")


if __name__ == "__main__":
    main()
