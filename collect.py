import json
import subprocess
from collections import Counter, defaultdict
from datetime import datetime

cmd = ["sacct", "-a", "-X", "-n", "-P",
       "--name=clas12sim", "-S", "2026-11-30",
       "-o", "User,State"]
out = subprocess.run(cmd, stdout=subprocess.PIPE,
                     universal_newlines=True).stdout

counts = defaultdict(Counter)
for line in out.splitlines():
    user, state = line.split("|")
    state = state.split(" ")[0]
    counts[user][state] += 1

ranked = sorted(counts, key=lambda u: counts[u]["COMPLETED"], reverse=True)

data = {
    "updated": datetime.now().isoformat(timespec="minutes"),
    "users": [{"user": u, "states": dict(counts[u])} for u in ranked],
}

with open("leaderboard.json", "w") as f:
    json.dump(data, f, indent=2)

print("Wrote leaderboard.json")