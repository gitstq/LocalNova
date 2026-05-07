"""
LocalNova - Core Engine
本地开发域名智能管理核心引擎

Provides domain mapping, port allocation, reverse proxy,
framework detection, traffic monitoring, and service management.
"""

import http.server
import http.client
import json
import os
import re
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# ─── Constants ────────────────────────────────────────────────────────────────

VERSION = "1.0.0"
DEFAULT_PORT_RANGE = (4000, 4999)
DEFAULT_PROXY_PORT = 19688
CONFIG_DIR = Path.home() / ".localnova"
CONFIG_FILE = CONFIG_DIR / "config.yaml"
HISTORY_FILE = CONFIG_DIR / "history.json"
HOSTS_FILE = Path("/etc/hosts") if sys.platform != "win32" else Path(
    r"C:\Windows\System32\drivers\etc\hosts"
)

# ─── Color Output ─────────────────────────────────────────────────────────────

class Colors:
    """ANSI color codes for terminal output."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"

    @staticmethod
    def style(text, *codes):
        return "".join(codes) + text + Colors.RESET


# ─── Framework Detection ──────────────────────────────────────────────────────

FRAMEWORK_PATTERNS = {
    "next": {
        "files": ["next.config.js", "next.config.mjs", "next.config.ts"],
        "scripts": {"dev": "next dev"},
        "cmd": "next dev",
        "port_arg": "--port",
        "host_arg": "--hostname",
    },
    "vite": {
        "files": ["vite.config.js", "vite.config.ts", "vite.config.mjs"],
        "scripts": {"dev": "vite"},
        "cmd": "npx vite",
        "port_arg": "--port",
        "host_arg": "--host",
    },
    "nuxt": {
        "files": ["nuxt.config.js", "nuxt.config.ts"],
        "scripts": {"dev": "nuxt dev"},
        "cmd": "nuxt dev",
        "port_arg": "--port",
        "host_arg": "--host",
    },
    "astro": {
        "files": ["astro.config.js", "astro.config.ts", "astro.config.mjs"],
        "scripts": {"dev": "astro dev"},
        "cmd": "npx astro dev",
        "port_arg": "--port",
        "host_arg": "--host",
    },
    "react": {
        "files": [],
        "scripts": {"start": "react-scripts start"},
        "cmd": "npx react-scripts start",
        "port_arg": "--port",
        "host_arg": "",
        "env_port": "PORT",
    },
    "angular": {
        "files": ["angular.json"],
        "scripts": {"start": "ng serve"},
        "cmd": "npx ng serve",
        "port_arg": "--port",
        "host_arg": "--host",
    },
    "vue": {
        "files": ["vue.config.js"],
        "scripts": {"serve": "vue-cli-service serve"},
        "cmd": "npx vue-cli-service serve",
        "port_arg": "--port",
        "host_arg": "",
    },
    "svelte": {
        "files": ["svelte.config.js"],
        "scripts": {"dev": "svelte-kit dev"},
        "cmd": "npx svelte-kit dev",
        "port_arg": "--port",
        "host_arg": "--host",
    },
    "express": {
        "files": [],
        "scripts": {"start": "node", "dev": "nodemon"},
        "cmd": "node",
        "port_arg": "",
        "host_arg": "",
        "env_port": "PORT",
    },
    "flask": {
        "files": [],
        "scripts": {"run": "flask run"},
        "cmd": "flask run",
        "port_arg": "--port",
        "host_arg": "--host",
        "env_port": "FLASK_RUN_PORT",
    },
    "django": {
        "files": ["manage.py"],
        "scripts": {"runserver": "python manage.py runserver"},
        "cmd": "python manage.py runserver",
        "port_arg": "",
        "host_arg": "",
        "env_port": "",
    },
    "remix": {
        "files": ["remix.config.js"],
        "scripts": {"dev": "remix dev"},
        "cmd": "npx remix dev",
        "port_arg": "--port",
        "host_arg": "",
    },
    "gatsby": {
        "files": ["gatsby-config.js", "gatsby-config.ts"],
        "scripts": {"develop": "gatsby develop"},
        "cmd": "npx gatsby develop",
        "port_arg": "--port",
        "host_arg": "--host",
    },
    "expo": {
        "files": ["app.json", "app.config.js", "app.config.ts"],
        "scripts": {"start": "expo start"},
        "cmd": "npx expo start",
        "port_arg": "--port",
        "host_arg": "",
    },
}


class FrameworkDetector:
    """Detect the development framework used in a project directory."""

    def __init__(self, project_dir: str):
        self.project_dir = Path(project_dir).resolve()
        self._pkg_json = None

    @property
    def package_json(self):
        if self._pkg_json is None:
            pkg_path = self.project_dir / "package.json"
            if pkg_path.exists():
                with open(pkg_path, "r", encoding="utf-8") as f:
                    self._pkg_json = json.load(f)
            else:
                self._pkg_json = {}
        return self._pkg_json

    def detect(self) -> dict:
        """Detect framework and return framework info dict."""
        # Check config files first
        for name, info in FRAMEWORK_PATTERNS.items():
            for cfg_file in info["files"]:
                if (self.project_dir / cfg_file).exists():
                    return {"name": name, **info}

        # Check package.json scripts
        scripts = self.package_json.get("scripts", {})
        for name, info in FRAMEWORK_PATTERNS.items():
            for script_key, script_val in info.get("scripts", {}).items():
                if script_key in scripts and script_val in scripts[script_key]:
                    return {"name": name, **info}

        # Check dependencies
        deps = {
            **self.package_json.get("dependencies", {}),
            **self.package_json.get("devDependencies", {}),
        }
        if "next" in deps:
            return {"name": "next", **FRAMEWORK_PATTERNS["next"]}
        if "vite" in deps:
            return {"name": "vite", **FRAMEWORK_PATTERNS["vite"]}
        if "nuxt" in deps:
            return {"name": "nuxt", **FRAMEWORK_PATTERNS["nuxt"]}
        if "@astrojs/core" in deps or "astro" in deps:
            return {"name": "astro", **FRAMEWORK_PATTERNS["astro"]}
        if "react-scripts" in deps:
            return {"name": "react", **FRAMEWORK_PATTERNS["react"]}
        if "@angular/core" in deps:
            return {"name": "angular", **FRAMEWORK_PATTERNS["angular"]}
        if "@vue/cli-service" in deps:
            return {"name": "vue", **FRAMEWORK_PATTERNS["vue"]}
        if "@sveltejs/kit" in deps:
            return {"name": "svelte", **FRAMEWORK_PATTERNS["svelte"]}

        # Check for Python frameworks
        if (self.project_dir / "manage.py").exists():
            return {"name": "django", **FRAMEWORK_PATTERNS["django"]}
        if (self.project_dir / "requirements.txt").exists():
            req_content = (self.project_dir / "requirements.txt").read_text(errors="ignore")
            if "flask" in req_content.lower():
                return {"name": "flask", **FRAMEWORK_PATTERNS["flask"]}

        return {"name": "generic", "cmd": "", "port_arg": "", "host_arg": "", "env_port": "PORT"}

    def get_project_name(self) -> str:
        """Extract project name from package.json or directory name."""
        name = self.package_json.get("name", "")
        if name and not name.startswith("@"):
            return re.sub(r"[^a-z0-9-]", "-", name.lower()).strip("-")
        return self.project_dir.name.lower().replace("_", "-").replace(" ", "-")


# ─── Port Allocator ───────────────────────────────────────────────────────────

class PortAllocator:
    """Intelligent port allocation with conflict detection."""

    def __init__(self, port_range=None):
        self.port_range = port_range or DEFAULT_PORT_RANGE
        self._allocated = set()
        self._lock = threading.Lock()

    def is_port_free(self, port: int) -> bool:
        """Check if a port is available for use."""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.1)
                result = s.connect_ex(("127.0.0.1", port))
                return result != 0  # Connection refused means port is free
        except (OSError, socket.error):
            return False

    def allocate(self, preferred_port: int = None) -> int:
        """Allocate a free port. If preferred_port is given, try it first."""
        with self._lock:
            if preferred_port:
                if self.is_port_free(preferred_port) and preferred_port not in self._allocated:
                    self._allocated.add(preferred_port)
                    return preferred_port

            for port in range(self.port_range[0], self.port_range[1] + 1):
                if port not in self._allocated and self.is_port_free(port):
                    self._allocated.add(port)
                    return port

            raise RuntimeError(
                f"No free ports available in range {self.port_range[0]}-{self.port_range[1]}"
            )

    def release(self, port: int):
        """Release an allocated port."""
        with self._lock:
            self._allocated.discard(port)


# ─── Traffic Monitor ──────────────────────────────────────────────────────────

class TrafficStats:
    """Real-time traffic statistics collector."""

    def __init__(self):
        self._lock = threading.Lock()
        self.requests = []
        self._start_time = time.time()

    def record(self, method: str, path: str, status: int, duration_ms: float, domain: str):
        """Record a single request."""
        with self._lock:
            self.requests.append({
                "time": datetime.now().isoformat(),
                "method": method,
                "path": path,
                "status": status,
                "duration_ms": round(duration_ms, 2),
                "domain": domain,
            })
            # Keep only last 1000 requests in memory
            if len(self.requests) > 1000:
                self.requests = self.requests[-500:]

    def get_summary(self) -> dict:
        """Get traffic summary statistics."""
        with self._lock:
            if not self.requests:
                return {
                    "total_requests": 0,
                    "uptime_seconds": round(time.time() - self._start_time),
                    "requests_per_second": 0,
                    "avg_duration_ms": 0,
                    "status_codes": {},
                    "top_paths": [],
                    "methods": {},
                    "recent_requests": [],
                }

            total = len(self.requests)
            durations = [r["duration_ms"] for r in self.requests]
            status_codes = defaultdict(int)
            methods = defaultdict(int)
            paths = defaultdict(int)

            for r in self.requests:
                status_codes[r["status"]] += 1
                methods[r["method"]] += 1
                paths[r["path"]] += 1

            top_paths = sorted(paths.items(), key=lambda x: x[1], reverse=True)[:10]

            return {
                "total_requests": total,
                "uptime_seconds": round(time.time() - self._start_time),
                "requests_per_second": round(total / max(time.time() - self._start_time, 0.001), 2),
                "avg_duration_ms": round(sum(durations) / len(durations), 2),
                "p50_duration_ms": round(sorted(durations)[len(durations) // 2], 2),
                "p99_duration_ms": round(sorted(durations)[int(len(durations) * 0.99)], 2) if len(durations) > 10 else round(max(durations), 2),
                "status_codes": dict(sorted(status_codes.items())),
                "top_paths": [{"path": p, "count": c} for p, c in top_paths],
                "methods": dict(methods),
                "recent_requests": self.requests[-20:],
            }

    def reset(self):
        """Reset all statistics."""
        with self._lock:
            self.requests.clear()
            self._start_time = time.time()


# ─── Reverse Proxy Handler ────────────────────────────────────────────────────

class ReverseProxyHandler(http.server.BaseHTTPRequestHandler):
    """Lightweight HTTP reverse proxy with domain-based routing."""

    services = {}       # domain -> {port, name, framework}
    traffic = None      # TrafficStats instance
    verbose = False

    def log_message(self, format, *args):
        """Suppress default logging."""
        pass

    def do_request(self):
        """Handle all HTTP methods via proxy."""
        host = self.headers.get("Host", "")
        domain = host.split(":")[0].lower()
        subdomain = domain.replace(".localhost", "").replace(".test", "").replace(".local", "")

        # Find matching service
        target = None
        for svc_domain, svc_info in self.services.items():
            if subdomain == svc_domain or domain == svc_domain:
                target = svc_info
                break

        if not target:
            # Try default/root service
            target = self.services.get("app") or self.services.get("default")
            if not target:
                self.send_error(502, f"No service found for domain: {domain}")
                self._record("UNKNOWN", self.path, 502, 0, domain)
                return

        start_time = time.time()
        target_port = target["port"]

        try:
            # Read request body
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length) if content_length > 0 else None

            # Build target URL
            target_url = f"http://127.0.0.1:{target_port}{self.path}"

            # Forward headers
            headers = {}
            for key, value in self.headers.items():
                if key.lower() not in ("host", "connection", "transfer-encoding"):
                    headers[key] = value
            headers["X-Forwarded-For"] = self.client_address[0]
            headers["X-Forwarded-Host"] = host
            headers["X-Forwarded-Proto"] = "http"

            # Make proxied request
            parsed = urllib.parse.urlparse(target_url)
            conn = http.client.HTTPConnection("127.0.0.1", target_port, timeout=30)
            conn.request(self.command, parsed.path + ("?" + parsed.query if parsed.query else ""),
                        body=body, headers=headers)

            resp = conn.getresponse()
            resp_body = resp.read()

            # Send response
            self.send_response(resp.status)
            for key, value in resp.getheaders():
                if key.lower() not in ("transfer-encoding", "connection"):
                    self.send_header(key, value)
            self.send_header("X-Proxy", "LocalNova")
            self.end_headers()
            self.wfile.write(resp_body)

            duration = (time.time() - start_time) * 1000
            self._record(self.command, self.path, resp.status, duration, domain)

            if self.verbose:
                status_color = Colors.GREEN if resp.status < 400 else Colors.YELLOW if resp.status < 500 else Colors.RED
                print(f"  {Colors.DIM}{self.command}{Colors.RESET} {self.path} → "
                      f"{status_color}{resp.status}{Colors.RESET} "
                      f"{Colors.DIM}{duration:.0f}ms{Colors.RESET}")

        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.send_error(502, f"Proxy error: {str(e)}")
            self._record(self.command, self.path, 502, duration, domain)
            if self.verbose:
                print(f"  {Colors.RED}PROXY ERROR{Colors.RESET} {self.path}: {e}")

    def _record(self, method, path, status, duration, domain):
        if self.traffic:
            self.traffic.record(method, path, status, duration, domain)

    # Handle all HTTP methods
    do_GET = do_request
    do_POST = do_request
    do_PUT = do_request
    do_DELETE = do_request
    do_PATCH = do_request
    do_HEAD = do_request
    do_OPTIONS = do_request


# ─── Service Manager ──────────────────────────────────────────────────────────

class ServiceManager:
    """Manage multiple development services."""

    def __init__(self):
        self.services = {}       # domain -> service info
        self.processes = {}      # domain -> subprocess.Popen
        self.port_allocator = PortAllocator()
        self.traffic = TrafficStats()
        self._lock = threading.Lock()

    def register(self, domain: str, port: int, name: str = "", framework: str = "",
                 project_dir: str = ""):
        """Register a service for domain routing."""
        with self._lock:
            self.services[domain] = {
                "port": port,
                "name": name or domain,
                "framework": framework,
                "project_dir": project_dir,
                "registered_at": datetime.now().isoformat(),
            }

    def unregister(self, domain: str):
        """Unregister a service."""
        with self._lock:
            self.services.pop(domain, None)
            proc = self.processes.pop(domain, None)
            if proc and proc.poll() is None:
                proc.terminate()

    def start_process(self, domain: str, command: str, env: dict = None):
        """Start a service process."""
        with self._lock:
            if domain in self.processes:
                proc = self.processes[domain]
                if proc.poll() is None:
                    print(f"  {Colors.YELLOW}⚠ Service '{domain}' is already running{Colors.RESET}")
                    return False

            full_env = os.environ.copy()
            if env:
                full_env.update(env)

            try:
                proc = subprocess.Popen(
                    command, shell=True, env=full_env,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    cwd=self.services.get(domain, {}).get("project_dir", os.getcwd())
                )
                self.processes[domain] = proc
                return True
            except Exception as e:
                print(f"  {Colors.RED}✗ Failed to start '{domain}': {e}{Colors.RESET}")
                return False

    def stop_all(self):
        """Stop all running services."""
        with self._lock:
            for domain, proc in self.processes.items():
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
            self.processes.clear()

    def list_services(self) -> list:
        """List all registered services."""
        result = []
        for domain, info in self.services.items():
            proc = self.processes.get(domain)
            result.append({
                "domain": domain,
                "url": f"http://{domain}.localhost:{DEFAULT_PROXY_PORT}",
                "port": info["port"],
                "name": info["name"],
                "framework": info["framework"],
                "running": proc is not None and proc.poll() is None,
                "project_dir": info.get("project_dir", ""),
            })
        return result


# ─── Configuration Manager ────────────────────────────────────────────────────

class ConfigManager:
    """Manage LocalNova configuration (YAML-like, zero dependencies)."""

    DEFAULT_CONFIG = {
        "proxy_port": DEFAULT_PROXY_PORT,
        "port_range": list(DEFAULT_PORT_RANGE),
        "default_domain": "app",
        "auto_open_browser": True,
        "verbose": False,
        "services": {},
    }

    def __init__(self):
        self.config = self.DEFAULT_CONFIG.copy()
        self._ensure_config_dir()

    def _ensure_config_dir(self):
        """Create config directory if not exists."""
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    def load(self):
        """Load configuration from file."""
        if CONFIG_FILE.exists():
            try:
                content = CONFIG_FILE.read_text(encoding="utf-8")
                self.config.update(self._parse_simple_yaml(content))
            except Exception:
                pass  # Use defaults on parse error

    def save(self):
        """Save configuration to file."""
        self._ensure_config_dir()
        content = self._to_simple_yaml(self.config)
        CONFIG_FILE.write_text(content, encoding="utf-8")

    def get(self, key, default=None):
        return self.config.get(key, default)

    def set(self, key, value):
        self.config[key] = value

    def _parse_simple_yaml(self, content: str) -> dict:
        """Parse a simplified YAML format (no external dependency)."""
        result = {}
        current_section = None

        for line in content.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            if line.startswith("  ") and current_section:
                # Nested value
                if ":" in stripped:
                    k, v = stripped.split(":", 1)
                    v = v.strip()
                    if v:
                        try:
                            v = int(v) if v.isdigit() else \
                                float(v) if "." in v and v.replace(".", "").isdigit() else \
                                v.lower() == "true" if v.lower() in ("true", "false") else v
                        except ValueError:
                            pass
                        result[current_section][k.strip()] = v
            elif ":" in stripped:
                k, v = stripped.split(":", 1)
                v = v.strip()
                if v:
                    try:
                        v = int(v) if v.isdigit() else \
                            float(v) if "." in v and v.replace(".", "").isdigit() else \
                            v.lower() == "true" if v.lower() in ("true", "false") else v
                    except ValueError:
                        pass
                    result[k.strip()] = v
                else:
                    result[k.strip()] = {}
                    current_section = k.strip()

        return result

    def _to_simple_yaml(self, data: dict, indent: int = 0) -> str:
        """Convert dict to simplified YAML string."""
        lines = []
        prefix = "  " * indent

        for k, v in data.items():
            if isinstance(v, dict):
                lines.append(f"{prefix}{k}:")
                lines.append(self._to_simple_yaml(v, indent + 1))
            elif isinstance(v, list):
                lines.append(f"{prefix}{k}: [{', '.join(map(str, v))}]")
            elif isinstance(v, bool):
                lines.append(f"{prefix}{k}: {'true' if v else 'false'}")
            else:
                lines.append(f"{prefix}{k}: {v}")

        return "\n".join(lines)


# ─── TUI Dashboard ────────────────────────────────────────────────────────────

class Dashboard:
    """Terminal UI dashboard for service management."""

    @staticmethod
    def render_services(services: list):
        """Render service list in terminal."""
        if not services:
            print(f"\n  {Colors.DIM}No services registered. Use 'localnova add' to add one.{Colors.RESET}")
            return

        print(f"\n  {Colors.BOLD}{'Domain':<20} {'URL':<40} {'Port':<8} {'Framework':<12} {'Status':<10}{Colors.RESET}")
        print(f"  {'─' * 90}")

        for svc in services:
            status = f"{Colors.GREEN}● Running{Colors.RESET}" if svc["running"] else f"{Colors.DIM}○ Stopped{Colors.RESET}"
            print(f"  {svc['domain']:<20} {svc['url']:<40} {svc['port']:<8} {svc['framework']:<12} {status}")

    @staticmethod
    def render_traffic(stats: dict):
        """Render traffic statistics in terminal."""
        print(f"\n  {Colors.BOLD}📊 Traffic Statistics{Colors.RESET}")
        print(f"  {'─' * 50}")
        print(f"  Total Requests:    {Colors.CYAN}{stats['total_requests']}{Colors.RESET}")
        print(f"  Uptime:            {Colors.CYAN}{stats['uptime_seconds']}s{Colors.RESET}")
        print(f"  Req/sec:           {Colors.CYAN}{stats['requests_per_second']}{Colors.RESET}")
        print(f"  Avg Duration:      {Colors.CYAN}{stats['avg_duration_ms']}ms{Colors.RESET}")

        if stats.get("p50_duration_ms"):
            print(f"  P50 Duration:     {Colors.CYAN}{stats['p50_duration_ms']}ms{Colors.RESET}")
        if stats.get("p99_duration_ms"):
            print(f"  P99 Duration:     {Colors.CYAN}{stats['p99_duration_ms']}ms{Colors.RESET}")

        if stats["status_codes"]:
            print(f"\n  {Colors.BOLD}Status Codes:{Colors.RESET}")
            for code, count in stats["status_codes"].items():
                color = Colors.GREEN if int(code) < 400 else Colors.YELLOW if int(code) < 500 else Colors.RED
                print(f"    {color}{code}{Colors.RESET}: {count}")

        if stats["methods"]:
            print(f"\n  {Colors.BOLD}Methods:{Colors.RESET}")
            for method, count in stats["methods"].items():
                print(f"    {Colors.CYAN}{method}{Colors.RESET}: {count}")

        if stats["top_paths"]:
            print(f"\n  {Colors.BOLD}Top Paths:{Colors.RESET}")
            for item in stats["top_paths"][:5]:
                path = item["path"][:50]
                print(f"    {Colors.DIM}{item['count']:>5}{Colors.RESET}  {path}")


# ─── Proxy Server ─────────────────────────────────────────────────────────────

class ProxyServer:
    """LocalNova proxy server with integrated dashboard."""

    def __init__(self, manager: ServiceManager, config: ConfigManager):
        self.manager = manager
        self.config = config
        self.server = None
        self._running = False

    def start(self):
        """Start the proxy server."""
        port = self.config.get("proxy_port", DEFAULT_PROXY_PORT)
        ReverseProxyHandler.services = self.manager.services
        ReverseProxyHandler.traffic = self.manager.traffic
        ReverseProxyHandler.verbose = self.config.get("verbose", False)

        self.server = http.server.HTTPServer(("127.0.0.1", port), ReverseProxyHandler)
        self._running = True

        thread = threading.Thread(target=self._serve, daemon=True)
        thread.start()

        return port

    def _serve(self):
        """Server loop."""
        while self._running:
            self.server.handle_request()

    def stop(self):
        """Stop the proxy server."""
        self._running = False
        if self.server:
            self.server.server_close()

    def handle_dashboard_request(self, path: str) -> str:
        """Handle dashboard API requests."""
        if path == "/api/services":
            return json.dumps(self.manager.list_services(), indent=2)
        elif path == "/api/stats":
            return json.dumps(self.manager.traffic.get_summary(), indent=2)
        elif path == "/api/health":
            return json.dumps({"status": "ok", "version": VERSION})
        return ""


# ─── Main CLI ─────────────────────────────────────────────────────────────────

class LocalNovaCLI:
    """LocalNova command-line interface."""

    def __init__(self):
        self.config = ConfigManager()
        self.config.load()
        self.manager = ServiceManager()
        self.proxy = ProxyServer(self.manager, self.config)

    def run(self, args=None):
        """Main entry point."""
        if args is None:
            args = sys.argv[1:]

        if not args or args[0] in ("-h", "--help", "help"):
            self._print_help()
        elif args[0] in ("-v", "--version", "version"):
            print(f"LocalNova v{VERSION}")
        elif args[0] == "dev":
            self._cmd_dev(args[1:])
        elif args[0] == "add":
            self._cmd_add(args[1:])
        elif args[0] == "remove" or args[0] == "rm":
            self._cmd_remove(args[1:])
        elif args[0] == "list" or args[0] == "ls":
            self._cmd_list()
        elif args[0] == "start":
            self._cmd_start(args[1:])
        elif args[0] == "stop":
            self._cmd_stop()
        elif args[0] == "stats":
            self._cmd_stats()
        elif args[0] == "config":
            self._cmd_config(args[1:])
        elif args[0] == "serve":
            self._cmd_serve()
        else:
            print(f"  {Colors.RED}Unknown command: {args[0]}{Colors.RESET}")
            print(f"  Run {Colors.CYAN}localnova help{Colors.RESET} for available commands")

    def _cmd_dev(self, args):
        """Start development server with auto-detection."""
        project_dir = args[0] if args else "."
        project_dir = str(Path(project_dir).resolve())

        if not Path(project_dir).exists():
            print(f"  {Colors.RED}✗ Directory not found: {project_dir}{Colors.RESET}")
            sys.exit(1)

        # Detect framework
        detector = FrameworkDetector(project_dir)
        framework = detector.detect()
        project_name = detector.get_project_name()

        print(f"\n  {Colors.BOLD}🚀 LocalNova v{VERSION}{Colors.RESET}")
        print(f"  {Colors.DIM}{'─' * 50}{Colors.RESET}")
        print(f"  {Colors.CYAN}Project:{Colors.RESET}     {project_name}")
        print(f"  {Colors.CYAN}Framework:{Colors.RESET}   {framework['name'] or 'generic'}")
        print(f"  {Colors.CYAN}Directory:{Colors.RESET}   {project_dir}")

        # Allocate port
        port = self.manager.port_allocator.allocate()
        print(f"  {Colors.CYAN}Port:{Colors.RESET}        {port}")

        domain = project_name
        proxy_port = self.config.get("proxy_port", DEFAULT_PROXY_PORT)

        # Register service
        self.manager.register(domain, port, project_name, framework["name"], project_dir)

        # Build start command
        env_vars = {}
        if framework.get("env_port"):
            env_vars[framework["env_port"]] = str(port)

        cmd_parts = []
        if framework.get("cmd"):
            cmd_parts.append(framework["cmd"])
        if framework.get("port_arg") and not framework.get("env_port"):
            cmd_parts.append(f"{framework['port_arg']} {port}")
        if framework.get("host_arg"):
            cmd_parts.append(f"{framework['host_arg']} 0.0.0.0")

        start_cmd = " ".join(cmd_parts) if cmd_parts else ""

        # Start proxy
        actual_proxy_port = self.proxy.start()
        print(f"  {Colors.CYAN}Proxy Port:{Colors.RESET}  {actual_proxy_port}")

        url = f"http://{domain}.localhost:{actual_proxy_port}"
        print(f"\n  {Colors.GREEN}✓ Service registered!{Colors.RESET}")
        print(f"  {Colors.BOLD}{Colors.GREEN}→ {url}{Colors.RESET}")
        print(f"\n  {Colors.DIM}Press Ctrl+C to stop{Colors.RESET}\n")

        # Start dev process if command available
        if start_cmd:
            print(f"  {Colors.DIM}Starting: {start_cmd}{Colors.RESET}")
            self.manager.start_process(domain, start_cmd, env_vars)

        # Open browser
        if self.config.get("auto_open_browser", True):
            try:
                webbrowser.open(url)
            except Exception:
                pass

        # Wait for interrupt
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print(f"\n  {Colors.YELLOW}Shutting down...{Colors.RESET}")
            self.manager.stop_all()
            self.proxy.stop()
            self.manager.port_allocator.release(port)
            print(f"  {Colors.GREEN}✓ LocalNova stopped{Colors.RESET}")

    def _cmd_add(self, args):
        """Manually add a service."""
        if len(args) < 2:
            print(f"  {Colors.YELLOW}Usage: localnova add <domain> <port> [name] [framework]{Colors.RESET}")
            return

        domain = args[0].lower().replace(".localhost", "")
        try:
            port = int(args[1])
        except ValueError:
            print(f"  {Colors.RED}✗ Invalid port number: {args[1]}{Colors.RESET}")
            return

        name = args[2] if len(args) > 2 else domain
        framework = args[3] if len(args) > 3 else "manual"

        self.manager.register(domain, port, name, framework)
        print(f"  {Colors.GREEN}✓ Service added:{Colors.RESET} {domain}.localhost → localhost:{port}")

    def _cmd_remove(self, args):
        """Remove a service."""
        if not args:
            print(f"  {Colors.YELLOW}Usage: localnova remove <domain>{Colors.RESET}")
            return

        domain = args[0].lower().replace(".localhost", "")
        self.manager.unregister(domain)
        print(f"  {Colors.GREEN}✓ Service removed:{Colors.RESET} {domain}")

    def _cmd_list(self):
        """List all registered services."""
        services = self.manager.list_services()
        Dashboard.render_services(services)

    def _cmd_start(self, args):
        """Start the proxy server only."""
        proxy_port = self.proxy.start()
        print(f"  {Colors.GREEN}✓ Proxy server started on port {proxy_port}{Colors.RESET}")
        print(f"  {Colors.DIM}Press Ctrl+C to stop{Colors.RESET}")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.proxy.stop()
            print(f"\n  {Colors.GREEN}✓ Proxy stopped{Colors.RESET}")

    def _cmd_stop(self):
        """Stop all services."""
        self.manager.stop_all()
        self.proxy.stop()
        print(f"  {Colors.GREEN}✓ All services stopped{Colors.RESET}")

    def _cmd_stats(self):
        """Show traffic statistics."""
        stats = self.manager.traffic.get_summary()
        Dashboard.render_traffic(stats)

    def _cmd_config(self, args):
        """Manage configuration."""
        if not args or args[0] == "show":
            self._show_config()
        elif args[0] == "set" and len(args) >= 3:
            self.config.set(args[1], args[2])
            self.config.save()
            print(f"  {Colors.GREEN}✓ Config updated: {args[1]} = {args[2]}{Colors.RESET}")
        elif args[0] == "reset":
            self.config.config = ConfigManager.DEFAULT_CONFIG.copy()
            self.config.save()
            print(f"  {Colors.GREEN}✓ Config reset to defaults{Colors.RESET}")
        else:
            print(f"  {Colors.YELLOW}Usage: localnova config [show|set <key> <value>|reset]{Colors.RESET}")

    def _cmd_serve(self):
        """Start proxy with dashboard API."""
        proxy_port = self.proxy.start()
        print(f"\n  {Colors.BOLD}🚀 LocalNova Proxy + Dashboard{Colors.RESET}")
        print(f"  {Colors.DIM}{'─' * 50}{Colors.RESET}")
        print(f"  Proxy:      {Colors.CYAN}http://127.0.0.1:{proxy_port}{Colors.RESET}")
        print(f"  API:        {Colors.CYAN}http://127.0.0.1:{proxy_port}/api/health{Colors.RESET}")
        print(f"  Services:   {Colors.CYAN}http://127.0.0.1:{proxy_port}/api/services{Colors.RESET}")
        print(f"  Stats:      {Colors.CYAN}http://127.0.0.1:{proxy_port}/api/stats{Colors.RESET}")
        print(f"\n  {Colors.DIM}Press Ctrl+C to stop{Colors.RESET}\n")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.proxy.stop()
            print(f"\n  {Colors.GREEN}✓ Proxy stopped{Colors.RESET}")

    def _show_config(self):
        """Display current configuration."""
        print(f"\n  {Colors.BOLD}⚙ LocalNova Configuration{Colors.RESET}")
        print(f"  {'─' * 50}")
        for k, v in self.config.config.items():
            if isinstance(v, dict):
                print(f"  {Colors.CYAN}{k}:{Colors.RESET}")
                for sk, sv in v.items():
                    print(f"    {sk}: {sv}")
            else:
                print(f"  {Colors.CYAN}{k}:{Colors.RESET} {v}")

    def _print_help(self):
        """Print help message."""
        help_text = f"""
  {Colors.BOLD}🚀 LocalNova v{VERSION}{Colors.RESET}
  {Colors.DIM}Lightweight Local Development Domain Intelligence Management Engine{Colors.RESET}
  {Colors.DIM}轻量级本地开发域名智能管理引擎{Colors.RESET}

  {Colors.BOLD}Commands:{Colors.RESET}

  {Colors.CYAN}localnova dev [path]       {Colors.RESET} Start dev server with auto-detection
  {Colors.CYAN}localnova add <domain> <port> [name] [framework]{Colors.RESET}
                             Manually register a service
  {Colors.CYAN}localnova remove <domain>  {Colors.RESET} Remove a registered service
  {Colors.CYAN}localnova list             {Colors.RESET} List all registered services
  {Colors.CYAN}localnova start            {Colors.RESET} Start proxy server only
  {Colors.CYAN}localnova stop             {Colors.RESET} Stop all services
  {Colors.CYAN}localnova stats            {Colors.RESET} Show traffic statistics
  {Colors.CYAN}localnova serve            {Colors.RESET} Start proxy with dashboard API
  {Colors.CYAN}localnova config [show|set|reset]{Colors.RESET}
                             Manage configuration

  {Colors.BOLD}Examples:{Colors.RESET}

  {Colors.DIM}$ localnova dev ./my-react-app{Colors.RESET}
  {Colors.DIM}$ localnova add api 3001 "API Server" express{Colors.RESET}
  {Colors.DIM}$ localnova list{Colors.RESET}
  {Colors.DIM}$ localnova config set verbose true{Colors.RESET}

  {Colors.BOLD}How it works:{Colors.RESET}
  Maps {Colors.GREEN}http://myapp.localhost:19688{Colors.RESET} → {Colors.DIM}http://localhost:3000{Colors.RESET}
  No more remembering port numbers!
"""
        print(help_text)


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main():
    """Main entry point for LocalNova CLI."""
    cli = LocalNovaCLI()
    cli.run()


if __name__ == "__main__":
    main()
