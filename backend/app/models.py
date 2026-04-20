"""SQLAlchemy models.

Schema is kept Postgres-compatible (no SQLite-only types, no AUTOINCREMENT
quirks). Nullable columns for handedness, sprint speed, and platoon splits
are reserved for v2 features so no migration is required later.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    abbreviation: Mapped[str] = mapped_column(String(8), nullable=False)

    players: Mapped[list["Player"]] = relationship(back_populates="team")


class Player(Base):
    __tablename__ = "players"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    team_id: Mapped[int | None] = mapped_column(ForeignKey("teams.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)

    # YTD slash-line components used by the simulator.
    pa: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    bb: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    h: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    doubles: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    triples: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    hr: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Reserved for v2; nullable on purpose.
    bats: Mapped[str | None] = mapped_column(String(1), nullable=True)  # 'L','R','S'
    throws: Mapped[str | None] = mapped_column(String(1), nullable=True)
    sprint_speed: Mapped[float | None] = mapped_column(Float, nullable=True)
    platoon_splits: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    team: Mapped[Team | None] = relationship(back_populates="players")


class SimResultRow(Base):
    __tablename__ = "sim_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lineup_json: Mapped[list] = mapped_column(JSON, nullable=False)
    sims: Mapped[int] = mapped_column(Integer, nullable=False)
    seed: Mapped[int | None] = mapped_column(Integer, nullable=True)
    avg_runs: Mapped[float] = mapped_column(Float, nullable=False)
    std: Mapped[float] = mapped_column(Float, nullable=False)
    p10: Mapped[int] = mapped_column(Integer, nullable=False)
    p50: Mapped[int] = mapped_column(Integer, nullable=False)
    p90: Mapped[int] = mapped_column(Integer, nullable=False)
    distribution: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
