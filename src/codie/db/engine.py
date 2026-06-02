from __future__ import annotations

from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine

from codie.paths import db_file, ensure_dirs


def engine_url(path: Path | None = None) -> str:
    return f"sqlite:///{path or db_file()}"


def make_engine(path: Path | None = None):
    ensure_dirs()
    return create_engine(engine_url(path), echo=False)


def create_db_and_tables(path: Path | None = None) -> None:
    SQLModel.metadata.create_all(make_engine(path))


def get_session(path: Path | None = None) -> Session:
    return Session(make_engine(path))
