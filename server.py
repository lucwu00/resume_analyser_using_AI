import http.server
import urllib.request
import urllib.parse
import urllib.error
import json
import os

from dotenv import load_dotenv
load_dotenv()

PORT = 8080

class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        if self.path == '/api/messages':
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length)
            api_key = self.headers.get('x-api-key', '')

            req = urllib.request.Request(
                'https://api.anthropic.com/v1/messages',
                data=body,
                headers={
                    'Content-Type': 'application/json',
                    'x-api-key': api_key,
                    'anthropic-version': '2023-06-01'
                },
                method='POST'
            )
            try:
                with urllib.request.urlopen(req) as res:
                    result = res.read()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(result)
            except urllib.error.HTTPError as e:
                error_body = e.read()
                self.send_response(e.code)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(error_body)
        elif self.path == '/api/jobs':
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            what = urllib.parse.quote(body.get('query', 'software engineer'))
            where = urllib.parse.quote(body.get('location', ''))
            country = body.get('country', 'sg')

            app_id = os.environ.get('ADZUNA_APP_ID', '')
            app_key = os.environ.get('ADZUNA_APP_KEY', '')

            url = (f'https://api.adzuna.com/v1/api/jobs/{country}/search/1'
                   f'?app_id={app_id}&app_key={app_key}'
                   f'&results_per_page=10&what={what}&where={where}')

            try:
                with urllib.request.urlopen(url) as res:
                    data = json.loads(res.read())
                jobs = [{
                    'title': j.get('title', ''),
                    'company': j.get('company', {}).get('display_name', 'Unknown'),
                    'location': j.get('location', {}).get('display_name', ''),
                    'url': j.get('redirect_url', ''),
                    'description': (j.get('description', '') or '')[:400],
                } for j in data.get('results', [])]
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'jobs': jobs}).encode())
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode())

        else:
            self.send_response(404)
            self.end_headers()

print(f'Serving on http://localhost:{PORT}')
with http.server.HTTPServer(('', PORT), Handler) as httpd:
    httpd.serve_forever()
