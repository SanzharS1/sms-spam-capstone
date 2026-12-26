"""SC-04 rehearsal: 200 sequential warm requests against a running server."""
import json
import platform
import sys
import time

import httpx
import numpy as np

from ml.data import prepare

url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
d = prepare()
texts = [d["texts"][i][:1000] for i in d["val"][:210]]
ms = []
with httpx.Client(base_url=url) as c:
    for t in texts:
        s = time.perf_counter()
        c.post("/api/v1/predictions", json={"text": t}).raise_for_status()
        ms.append((time.perf_counter() - s) * 1000)
ms = ms[10:]     # first 10 requests are warm-up
print(json.dumps({"n": len(ms), "p50_ms": round(float(np.percentile(ms, 50)), 1),
                  "p95_ms": round(float(np.percentile(ms, 95)), 1), "max_ms": round(max(ms), 1),
                  "platform": platform.platform()}, indent=1))
