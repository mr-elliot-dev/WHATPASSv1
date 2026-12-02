from database.models import SessionLocal, HistoryEntry

def record(action: str, details: str) -> None:
    with SessionLocal() as session:
        session.add(HistoryEntry(action=action, details=details[:1000]))
        session.commit()

def recent(limit: int = 20):
    with SessionLocal() as session:
        return session.query(HistoryEntry).order_by(HistoryEntry.created_at.desc()).limit(limit).all()
