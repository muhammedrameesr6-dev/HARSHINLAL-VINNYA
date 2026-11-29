import http.server
import socketserver
import os
import urllib.parse

PORT = 5500
DIRECTORY = "/Users/rameesr/Downloads/Hari&Vinnya"

class ResilientHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def do_GET(self):
        # Decode path
        clean_path = urllib.parse.unquote(self.path.split('?')[0])
        full_path = os.path.join(DIRECTORY, clean_path.lstrip('/'))

        # If file exists, serve normally
        if os.path.exists(full_path) and not os.path.isdir(full_path):
            return super().do_GET()
        
        # If it's a directory and has index.html
        if os.path.isdir(full_path) and os.path.exists(os.path.join(full_path, "index.html")):
            return super().do_GET()

        # If favicon requested and doesn't exist, return empty 204
        if clean_path.endswith("favicon.ico"):
            self.send_response(204)
            self.end_headers()
            return

        # For any malformed URL (like /**-ൽ or typos), serve index.html with 200
        self.path = "/index.html"
        return super().do_GET()

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("", PORT), ResilientHandler) as httpd:
    print(f"Resilient server serving at port {PORT}")
    httpd.serve_forever()
