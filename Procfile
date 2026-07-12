"""
Sentinel — persistence layer (V2)

Swappable by design: defaults to a local SQLite file so the app works with
zero setup, but reads DATABASE_URL if set, so pointing this at Supabase or
any other Postgres instance is a one-line env var change, not a rewrite.

    DATABASE_URL=postgresql://user:pass@host:5432/dbname   # e.g. Supabase

Logging is fire-and-forget from the request path (see app.py) — a DB
hiccup should never fail or slow down a prediction response.
"""

import os
import json
import hashlib
import threading
from datetime import datetime, timezone

from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Text, DateTime, func
)
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///sentinel.db")

# SQLite needs this connect_arg for multi-threaded Flask dev servers;
# harmless / ignored on Postgres.
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_connect_args)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    features_hash = Column(String(16))  # short hash, not raw features — avoid storing PII/raw card-derived data
    amount = Column(Float)
    probability = Column(Float)
    verdict = Column(String(10), index=True)
    latency_ms = Column(Float)
    top_factors = Column(Text)  # JSON-encoded list of {feature, shap_value}
    source = Column(String(10), default="single", index=True)  # "single" | "batch"


def init_db():
    Base.metadata.create_all(engine)
    _migrate_add_missing_columns()


def _migrate_add_missing_columns():
    """Lightweight, dependency-free migration for columns added after a
    table already exists (e.g. `source` added in V3). create_all() only
    creates missing *tables*, not missing *columns* on existing ones, so
    a V2 sentinel.db upgraded in place would otherwise crash on the first
    query that touches `source`. Handles SQLite and Postgres; anything
    else is skipped with a warning rather than raised, so the app never
    fails to boot over a migration nicety."""
    try:
        with engine.connect() as conn:
            dialect = engine.dialect.name
            if dialect == "sqlite":
                existing = {row[1] for row in conn.exec_driver_sql("PRAGMA table_info(predictions)")}
            elif dialect == "postgresql":
                existing = {
                    row[0] for row in conn.exec_driver_sql(
                        "SELECT column_name FROM information_schema.columns "
                        "WHERE table_name = 'predictions'"
                    )
                }
            else:
                print(f"[db] skipping auto-migration for unsupported dialect '{dialect}'")
                return

            if "source" not in existing:
                conn.exec_driver_sql(
                    "ALTER TABLE predictions ADD COLUMN source VARCHAR(10) DEFAULT 'single'"
                )
                conn.commit()
                print("[db] migrated: added predictions.source column")
    except Exception as e:
        print(f"[db] auto-migration check failed (non-fatal): {e}")


def _hash_features(features, amount):
    raw = json.dumps(features) + f"|{amount}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def log_prediction_async(features, amount, probability, verdict, latency_ms, top_factors, source="single"):
    """Fire-and-forget DB write on a background thread. Never raises into
    the caller — a logging failure must not affect the API response."""

    def _write():
        try:
            session = SessionLocal()
            row = Prediction(
                features_hash=_hash_features(features, amount),
                amount=amount,
                probability=probability,
                verdict=verdict,
                latency_ms=latency_ms,
                top_factors=json.dumps(top_factors),
                source=source,
            )
            session.add(row)
            session.commit()
            session.close()
        except Exception as e:
            print(f"[db] prediction logging failed (non-fatal): {e}")

    threading.Thread(target=_write, daemon=True).start()


def log_predictions_batch(rows, source="batch"):
    """Bulk insert for batch scans — one commit for the whole chunk instead
    of one thread+commit per row, so a 5,000-row CSV doesn't spawn 5,000
    threads. `rows` is a list of dicts with keys: features, amount,
    probability, verdict, latency_ms, top_factors. Fire-and-forget, same
    as log_prediction_async — never raises into the caller."""

    def _write():
        try:
            session = SessionLocal()
            session.bulk_save_objects([
                Prediction(
                    features_hash=_hash_features(r["features"], r["amount"]),
                    amount=r["amount"],
                    probability=r["probability"],
                    verdict=r["verdict"],
                    latency_ms=r.get("latency_ms", 0.0),
                    top_factors=json.dumps(r.get("top_factors", [])),
                    source=source,
                )
                for r in rows
            ])
            session.commit()
            session.close()
        except Exception as e:
            print(f"[db] batch prediction logging failed (non-fatal): {e}")

    threading.Thread(target=_write, daemon=True).start()


def get_stats():
    """Aggregate stats for /api/stats. Returns zeros if the table is empty
    or unreachable, rather than erroring out the endpoint."""
    try:
        session = SessionLocal()
        total = session.query(func.count(Prediction.id)).scalar() or 0
        flagged = session.query(func.count(Prediction.id)).filter(
            Prediction.verdict == "flagged"
        ).scalar() or 0
        avg_latency = session.query(func.avg(Prediction.latency_ms)).scalar()
        avg_prob = session.query(func.avg(Prediction.probability)).scalar()
        session.close()
        return {
            "total_scans": total,
            "flagged_count": flagged,
            "flag_rate": round(flagged / total, 4) if total else 0.0,
            "avg_latency_ms": round(avg_latency, 2) if avg_latency else 0.0,
            "avg_probability": round(avg_prob, 4) if avg_prob else 0.0,
        }
    except Exception as e:
        print(f"[db] stats query failed (non-fatal): {e}")
        return {
            "total_scans": 0, "flagged_count": 0, "flag_rate": 0.0,
            "avg_latency_ms": 0.0, "avg_probability": 0.0,
        }


def get_recent_predictions(limit=20):
    try:
        session = SessionLocal()
        rows = (
            session.query(Prediction)
            .order_by(Prediction.created_at.desc())
            .limit(limit)
            .all()
        )
        session.close()
        return [
            {
                "created_at": r.created_at.isoformat(),
                "amount": r.amount,
                "probability": r.probability,
                "verdict": r.verdict,
                "latency_ms": r.latency_ms,
            }
            for r in rows
        ]
    except Exception as e:
        print(f"[db] recent predictions query failed (non-fatal): {e}")
        return []


def get_predictions_page(page=1, page_size=25, verdict=None, threshold=None,
                          date_from=None, date_to=None, amount_min=None, amount_max=None):
    """Paginated, filterable history for the V3 History tab.

    `verdict` + `threshold` are evaluated together: if both are given, we
    filter on `probability >= threshold` (or `< threshold`) rather than the
    stored `verdict` column. The stored column reflects whatever threshold
    was active *at scan time*; recomputing against the caller's threshold
    keeps the History view consistent with the adjustable-threshold slider
    instead of silently mixing verdicts from two different cutoffs.
    """
    try:
        session = SessionLocal()
        q = session.query(Prediction)

        if date_from is not None:
            q = q.filter(Prediction.created_at >= date_from)
        if date_to is not None:
            q = q.filter(Prediction.created_at <= date_to)
        if amount_min is not None:
            q = q.filter(Prediction.amount >= amount_min)
        if amount_max is not None:
            q = q.filter(Prediction.amount <= amount_max)

        if verdict in ("flagged", "clear"):
            t = threshold if threshold is not None else 0.5
            if verdict == "flagged":
                q = q.filter(Prediction.probability >= t)
            else:
                q = q.filter(Prediction.probability < t)

        total = q.order_by(None).count()
        page = max(1, page)
        page_size = max(1, min(page_size, 200))
        total_pages = max(1, (total + page_size - 1) // page_size)
        page = min(page, total_pages)

        rows = (
            q.order_by(Prediction.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        session.close()

        return {
            "items": [
                {
                    "id": r.id,
                    "created_at": r.created_at.isoformat(),
                    "amount": r.amount,
                    "probability": r.probability,
                    "verdict": r.verdict,
                    "latency_ms": r.latency_ms,
                    "source": r.source or "single",
                }
                for r in rows
            ],
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages,
        }
    except Exception as e:
        print(f"[db] history query failed (non-fatal): {e}")
        return {"items": [], "page": 1, "page_size": page_size, "total": 0, "total_pages": 1}
