"""
HTTP Wrapper for MCP City Scorer Server

This exposes the MCP city scoring functions as a simple HTTP API
that can be consumed by n8n's HTTP Request node.
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from urllib.parse import urlparse, parse_qs
from city_scorer_server import find_city_score, list_cities

class CityScoreHandler(BaseHTTPRequestHandler):
    """HTTP request handler for city score API."""
    
    def _set_headers(self, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')  # CORS for n8n
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests."""
        self._set_headers()
    
    def do_GET(self):
        """Handle GET requests."""
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)
        
        try:
            if path == '/find_city_score':
                # Get city name from query params
                city_name = params.get('city', [None])[0]
                if not city_name:
                    self._set_headers(400)
                    self.wfile.write(json.dumps({
                        "error": "Missing 'city' parameter"
                    }).encode())
                    return
                
                result = find_city_score(city_name)
                self._set_headers()
                self.wfile.write(json.dumps(result).encode())
                
            elif path == '/list_cities':
                # Get limit from query params
                limit = int(params.get('limit', [20])[0])
                result = list_cities(limit)
                self._set_headers()
                self.wfile.write(json.dumps(result).encode())
                
            elif path == '/health':
                # Health check endpoint
                self._set_headers()
                self.wfile.write(json.dumps({"status": "ok"}).encode())
                
            else:
                self._set_headers(404)
                self.wfile.write(json.dumps({
                    "error": "Not found",
                    "available_endpoints": [
                        "/find_city_score?city=<city_name>",
                        "/list_cities?limit=<number>",
                        "/health"
                    ]
                }).encode())
                
        except Exception as e:
            self._set_headers(500)
            self.wfile.write(json.dumps({
                "error": str(e)
            }).encode())
    
    def log_message(self, format, *args):
        """Custom log format."""
        print(f"[CityScorer API] {args[0]}")


def run_server(port=8080):
    """Start the HTTP server."""
    server = HTTPServer(('0.0.0.0', port), CityScoreHandler)
    print(f"🏙️ City Scorer API running on http://localhost:{port}")
    print(f"   - GET /find_city_score?city=Berlin")
    print(f"   - GET /list_cities?limit=10")
    print(f"   - GET /health")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
