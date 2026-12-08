"""Session-based time window filter for paper krakenbot."""
from dataclasses import dataclass
from datetime import datetime, time, timezone
from typing import Optional


@dataclass(frozen=True)
class TradingSession:
    """Represents a trading session with start/end times in UTC."""
    name: str
    start: time
    end: time
    timezone: timezone = timezone.utc


DEFAULT_SESSIONS = (
    TradingSession("asian", time(0, 0), time(8, 0)),
    TradingSession("london", time(8, 0), time(16, 0)),
    TradingSession("ny", time(13, 0), time(21, 0)),
)


class SessionFilter:
    """Filters timestamps against configured trading sessions."""

    def __init__(self, sessions: tuple[TradingSession, ...] = DEFAULT_SESSIONS):
        self._sessions = sessions

    def is_active(self, dt: Optional[datetime] = None) -> bool:
        """Check if given datetime falls within any active session."""
        if dt is None:
            dt = datetime.now(timezone.utc)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        t = dt.astimezone(timezone.utc).time()
        return any(self._in_session(t, s) for s in self._sessions)

    def current_session(self, dt: Optional[datetime] = None) -> Optional[str]:
        """Return name of current active session, or None."""
        if dt is None:
            dt = datetime.now(timezone.utc)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        t = dt.astimezone(timezone.utc).time()
        for s in self._sessions:
            if self._in_session(t, s):
                return s.name
        return None

    @staticmethod
    def _in_session(t: time, session: TradingSession) -> bool:
        if session.start <= session.end:
            return session.start <= t < session.end
        return t >= session.start or t < session.end

    def next_session_start(self, dt: Optional[datetime] = None) -> Optional[datetime]:
        """Return datetime of next session start after given time."""
        if dt is None:
            dt = datetime.now(timezone.utc)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        base = dt.astimezone(timezone.utc)
        candidates = []
        for s in self._sessions:
            start_dt = datetime.combine(base.date(), s.start, tzinfo=timezone.utc)
            if start_dt <= base:
                from datetime import timedelta
                start_dt += timedelta(days=1)
            candidates.append(start_dt)
        return min(candidates) if candidates else None
