"""A server that receives the webhooks of Shiplico: python examples/webhook.py"""

import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from shiplico import SignatureVerificationError, construct_event


class Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        body = self.rfile.read(int(self.headers["Content-Length"]))
        try:
            event = construct_event(body, dict(self.headers), os.environ["SHIPLICO_WEBHOOK_SECRET"])
        except SignatureVerificationError:
            self.send_response(401)
        else:
            # The same message can arrive twice: save event.id and ignore the second one.
            if event.type == "label.created" and not event.data["simulated"]:
                print(event.data["order"]["reference"], "leaves with", event.data["trackingNumber"])
            self.send_response(204)
        self.end_headers()


HTTPServer(("", 3000), Handler).serve_forever()
