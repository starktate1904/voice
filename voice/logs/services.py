import re
import pandas as pd
from collections import Counter, defaultdict
from typing import Iterable

from .exceptions import (
    InvalidCSVException,
    MissingColumnsException,
    EmptyDataException
)

# =====================================================
# CONFIGURATION
# =====================================================

CHUNK_SIZE = 200_000  # Safe for low-RAM servers

# Canonical VOICE fields
CANONICAL_COLUMNS = {
    "calling_number",
    "called_number",
    "date",
    "duration",
}

# ISP column aliases (REAL-WORLD SAFE)
COLUMN_ALIASES = {
    "calling_number": [
        "callingnumber", "caller", "callerid", "a_number",
        "anumber", "origin", "source", "src", "from"
    ],
    "called_number": [
        "callednumber", "callee", "b_number", "bnumber",
        "destination", "dest", "dst", "to"
    ],
    "date": [
        "date", "call_date", "startdate", "start_time",
        "timestamp", "calltime", "time","start date","starting date"
    ],
    "duration": [
        "duration", "call_duration", "billsec",
        "seconds", "secs", "length"
    ],
}

# =====================================================
# NORMALIZATION HELPERS
# =====================================================

def normalize_column(name: str) -> str:
    """
    Normalize column names by removing spaces, punctuation, underscores.
    """
    return re.sub(r"[^a-z0-9]", "", name.lower())


def auto_map_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Auto-detect ISP column names and map them to canonical VOICE fields.
    """

    normalized = {
        normalize_column(col): col for col in df.columns
    }

    resolved = {}

    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            alias_norm = normalize_column(alias)
            if alias_norm in normalized:
                resolved[normalized[alias_norm]] = canonical
                break

    missing = CANONICAL_COLUMNS - set(resolved.values())
    if missing:
        raise MissingColumnsException(
            f"Missing required fields after auto-detection: {', '.join(missing)}"
        )

    return df.rename(columns=resolved)


# =====================================================
# MAIN ANALYZER
# =====================================================

def analyze_call_log(file) -> dict:
    """
    High-performance VOICE Call Log Analyzer.

    ✔ CSV & Excel support
    ✔ ISP column auto-detection
    ✔ Large file streaming
    ✔ Constant memory usage
    ✔ Forensic-grade aggregation
    """

    filename = file.name.lower()

    # -----------------------------
    # Load file (NO early filtering)
    # -----------------------------
    try:
        if filename.endswith(".csv"):
            reader: Iterable[pd.DataFrame] = pd.read_csv(
                file,
                chunksize=CHUNK_SIZE,
                encoding="utf-8",
                on_bad_lines="skip",
                low_memory=True
            )
        elif filename.endswith((".xls", ".xlsx")):
            df = pd.read_excel(file)
            reader = [df]
        else:
            raise InvalidCSVException("Unsupported file format.")

    except UnicodeDecodeError:
        raise InvalidCSVException(
            "Unsupported file encoding. Please use UTF-8."
        )
    except Exception as e:
        raise InvalidCSVException(f"Unable to read file: {str(e)}")

    # -----------------------------
    # Aggregation containers
    # -----------------------------
    total_calls = 0
    total_minutes = 0.0

    call_frequency = Counter()
    calls_per_day = Counter()
    duration_by_number = defaultdict(float)

    validated = False

    # -----------------------------
    # Streamed analysis
    # -----------------------------
    for chunk in reader:

        # 🔥 First chunk: auto-detect columns
        if not validated:
            chunk = auto_map_columns(chunk)
            validated = True

        # Coerce & clean
        chunk["date"] = pd.to_datetime(chunk["date"], errors="coerce")

        chunk["duration"] = pd.to_numeric(
            chunk["duration"],
            errors="coerce",
            downcast="float"
        )

        chunk = chunk.dropna(subset=[
            "calling_number",
            "called_number",
            "date",
            "duration"
        ])

        if chunk.empty:
            continue

        total_calls += len(chunk)
        total_minutes += float(chunk["duration"].sum())

        # Frequency
        call_frequency.update(chunk["called_number"].astype(str))

        # Calls per day
        calls_per_day.update(chunk["date"].dt.date)

        # Duration aggregation (vectorized)
        grouped = chunk.groupby("called_number")["duration"].sum()
        for number, dur in grouped.items():
            duration_by_number[str(number)] += float(dur)

    # -----------------------------
    # Final validation
    # -----------------------------
    if total_calls == 0:
        raise EmptyDataException(
            "File contains no valid call records after processing."
        )

    # -----------------------------
    # Intelligence synthesis
    # -----------------------------
    most_called_number, _ = call_frequency.most_common(1)[0]
    busiest_day, _ = calls_per_day.most_common(1)[0]

    longest_call_receiver, longest_duration = max(
        duration_by_number.items(),
        key=lambda x: x[1]
    )

    


    return {
        "total_calls": total_calls,
        "total_minutes": round(total_minutes, 2),
        "most_called_number": most_called_number,
        "busiest_day": busiest_day,
        "longest_call_receiver": longest_call_receiver,
        "longest_call_duration": round(longest_duration, 2),
        "top_called_numbers": dict(call_frequency.most_common(10)),
    }
