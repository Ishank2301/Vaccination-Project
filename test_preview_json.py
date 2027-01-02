import json
import re
import subprocess
import sys
from pathlib import Path


def test_preview_parser():
	workflow = Path(".github/workflows/deploy-docs.yml").read_text(encoding="utf-8")
	script = re.search(r"preview=\$\(python -c '([^']+)'", workflow).group(1)
	url = "https://example.vercel.app"
	ready = {"url": url, "readyState": "READY"}
	cases = [ready, {"deployment": ready}, {**ready, "readyState": "BUILDING"}, {}, {"deployment": None}]
	for i, data in enumerate(cases):
		result = subprocess.run([sys.executable, "-c", script], input=json.dumps(data), text=True, capture_output=True)
		if i < 3:
			assert result.returncode == 0, result.stderr
			assert result.stdout.strip() == (url if i < 2 else "")
		else:
			assert result.returncode != 0

if __name__ == "__main__":
	test_preview_parser()
