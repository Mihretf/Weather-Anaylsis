import time

MAX_CALLS_PER_MINUTE = 50
CALLS = []

def check_limit():
    global CALLS
    now = time.time()
    CALLS = [t for t in CALLS if now - t < 60]
    if len(CALLS) >= MAX_CALLS_PER_MINUTE:
        return False
    CALLS.append(now)
    return True
