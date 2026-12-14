import http.server
import json
import ssl
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import requests
from xtream_provider import export_playlist

class Fixture(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_GET(self):
        query = parse_qs(urlsplit(self.path).query)
        action = query.get("action", [""])[0]
        if query.get("username") != ["fixture"] or query.get("password") != ["fixture-only"]:
            self.send_error(403)
            return
        payload = {"get_live_categories": [{"category_id":"1","category_name":"Test"}], "get_live_streams":[{"stream_id":1,"category_id":"1","name":"Fixture channel"}]}.get(action)
        if payload is None:
            self.send_error(404)
            return
        body = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

class HTTPSFixtureTests(unittest.TestCase):
    def test_real_tls_requests(self):
        with tempfile.TemporaryDirectory() as folder:
            cert, key = Path(folder)/"cert.pem", Path(folder)/"key.pem"
            subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-days","1","-subj","/CN=localhost","-addext","subjectAltName=DNS:localhost","-keyout",str(key),"-out",str(cert)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            with http.server.ThreadingHTTPServer(("127.0.0.1",0),Fixture) as server:
                context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                context.load_cert_chain(cert,key)
                server.socket = context.wrap_socket(server.socket,server_side=True)
                thread = threading.Thread(target=server.serve_forever,daemon=True)
                thread.start()
                try:
                    with requests.Session() as session:
                        session.trust_env = False
                        session.verify = str(cert)
                        base = f"https://localhost:{server.server_port}"
                        result = export_playlist(base,"fixture","fixture-only",session)
                        self.assertIn('group-title="Test",Fixture channel',result)
                        self.assertIn(base+"/live/fixture/fixture-only/1.ts",result)
                        with self.assertRaises(RuntimeError):
                            export_playlist(base,"fixture","wrong",session)
                finally:
                    server.shutdown()
                    thread.join()
