import http.server
import json
import threading
from pathlib import Path

import pytest

import profile_audit as pa

EXAMPLE = Path(__file__).parent.parent / "examples" / "profiles.json"


def rules_found(findings):
    return {(f["seq"], f["rule"]) for f in findings}


def test_example_file():
    rows = [{k: r.get(k) for k in pa.KEEP} for r in json.loads(EXAMPLE.read_text())]
    assert rules_found(pa.audit(rows, pa.DEFAULTS)) == {
        (1, "duplicate-name"), (2, "duplicate-name"), (2, "name-pattern"),
        (2, "empty-note"), (3, "empty-name"), (5, "secret-in-note"),
    }


def test_token_only_goes_to_this_computer():
    with pytest.raises(SystemExit):
        pa.check_base_url("http://example.com:54345")


@pytest.fixture
def fake_api():
    calls = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            calls.append((self.path, body["page"], self.headers["x-api-key"]))
            start = body["page"] * body["pageSize"]
            rows = [{"id": str(i), "seq": i, "name": f"CL-{i}", "remark": "ok", "proxyPassword": "x"}
                    for i in range(1, 131)][start:start + body["pageSize"]]
            reply = json.dumps({"success": True, "data": {"list": rows}}).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(reply)

    srv = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}", calls
    srv.shutdown()


def test_paging_and_only_list_endpoint(fake_api):
    url, calls = fake_api
    rows = pa.fetch_all(url, "t0ken", pause=0)
    assert len(rows) == 130
    assert {c[0] for c in calls} == {"/browser/list"}
    assert [c[1] for c in calls] == [0, 1]
    assert "proxyPassword" not in rows[0]
