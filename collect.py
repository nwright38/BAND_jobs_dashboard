import json
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta


start_date = "2026-11-01"
cmd = ["sacct", "-a", "-X", "-n", "-P",
       "--name=clas12sim", "-S", start_date,
       "-o", "User,State,End"]
out = subprocess.run(cmd, stdout=subprocess.PIPE,
                     universal_newlines=True).stdout

recent_window = 30
rate_cutoff = datetime.now() - timedelta(days=recent_window)
recent_completed = 0

rate_window_start = max(rate_cutoff, datetime.fromisoformat(start_date))
rate_window_days = (datetime.now() - rate_window_start).total_seconds() / 86400

counts = defaultdict(Counter)
for line in out.splitlines():
    user, state, end = line.split("|")
    state = state.split(" ")[0]
    counts[user][state] += 1
    if(state == "COMPLETED"):
        when_completed = datetime.fromisoformat(end)
        if when_completed >= rate_cutoff:
            recent_completed += 1

ranked = sorted(counts, key=lambda u: counts[u]["COMPLETED"], reverse=True)

data = {
    "updated": datetime.now().isoformat(timespec="minutes"),
    "users": [{"user": u, "states": dict(counts[u])} for u in ranked],
    "recent_completed": recent_completed,
    "recent_completed_per_day": recent_completed / rate_window_days,
    "recent_window_days": rate_window_days,
}

with open("leaderboard.json", "w") as f:
    json.dump(data, f, indent=2)

print("Wrote leaderboard.json")