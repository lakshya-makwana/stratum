from collections import defaultdict, deque
from threading import Lock
from time import monotonic


class AuthLimiter:
    def __init__(self, limit: int) -> None:
        self.limit = limit
        self.attempts: dict[str, deque[float]] = defaultdict(deque)
        self.lock = Lock()

    def allows(self, key: str) -> bool:
        now = monotonic()
        with self.lock:
            expired = [ip for ip, times in self.attempts.items() if times[-1] <= now - 60]
            for ip in expired:
                del self.attempts[ip]
            times = self.attempts[key]
            while times and times[0] <= now - 60:
                times.popleft()
            if len(times) >= self.limit:
                return False
            times.append(now)
            return True

