import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

SETTINGS = {
    "greeting": os.environ.get("GREETING"),
    "warehouse_id_set": bool(os.environ.get("WAREHOUSE_ID")),
    "table_name": os.environ.get("ORDERS_TABLE"),
}
print("settings:", json.dumps(SETTINGS), flush=True)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(SETTINGS).encode())


HTTPServer(("0.0.0.0", int(os.environ.get("DATABRICKS_APP_PORT", "8000"))), Handler).serve_forever()
