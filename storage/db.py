import json
import sqlite3
from pathlib import Path

from config import DB_PATH
from core.schemas import JobRequirement, MatchResult, ResumeProfile


def get_connection() -> sqlite3.Connection:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS job_descriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            raw_text TEXT,
            requirement_json TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER REFERENCES job_descriptions(id),
            name TEXT,
            raw_text TEXT,
            profile_json TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS match_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER REFERENCES candidates(id),
            overall_score INTEGER,
            result_json TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS interview_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER REFERENCES candidates(id),
            transcript_json TEXT,
            overall_score REAL,
            summary TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """
    )
    conn.commit()
    conn.close()


def save_job_description(title: str, raw_text: str, requirement: JobRequirement) -> int:
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO job_descriptions (title, raw_text, requirement_json) VALUES (?, ?, ?)",
        (title, raw_text, requirement.model_dump_json()),
    )
    conn.commit()
    job_id = cur.lastrowid
    conn.close()
    return job_id


def save_candidate(job_id: int, name: str, raw_text: str, profile: ResumeProfile) -> int:
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO candidates (job_id, name, raw_text, profile_json) VALUES (?, ?, ?, ?)",
        (job_id, name, raw_text, profile.model_dump_json()),
    )
    conn.commit()
    candidate_id = cur.lastrowid
    conn.close()
    return candidate_id


def save_match_result(candidate_id: int, result: MatchResult) -> int:
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO match_results (candidate_id, overall_score, result_json) VALUES (?, ?, ?)",
        (candidate_id, result.overall_score, result.model_dump_json()),
    )
    conn.commit()
    result_id = cur.lastrowid
    conn.close()
    return result_id


def get_candidates_for_job(job_id: int) -> list[sqlite3.Row]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT c.id, c.name, m.overall_score, m.result_json
        FROM candidates c
        JOIN match_results m ON m.candidate_id = c.id
        WHERE c.job_id = ?
        ORDER BY m.overall_score DESC
        """,
        (job_id,),
    ).fetchall()
    conn.close()
    return rows


def save_interview_session(candidate_id: int, transcript: list[dict], overall_score: float, summary: str) -> None:
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO interview_sessions (candidate_id, transcript_json, overall_score, summary)
        VALUES (?, ?, ?, ?)
        """,
        (candidate_id, json.dumps(transcript), overall_score, summary),
    )
    conn.commit()
    conn.close()
