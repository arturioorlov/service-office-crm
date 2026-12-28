"""Service Office HTTP service and local intake CLI (Python standard library)."""

import argparse
import hmac
import json
import logging
import mimetypes
import os
import re
import socketserver
import sys
import threading
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import unquote, urlsplit

import identity
import storage


STATIC = (Path(__file__).resolve().parent / "static").resolve()
COOKIE = "service-office-session"
COOKIE_ATTRS = "; Path=/; HttpOnly; SameSite=Strict"
MAX_JSON = 65536


class Problem(Exception):
    def __init__(self, status, code, message):
        self.status, self.code, self.message = status, code, message


def missing():
    return Problem(404, "not_found", "This item could not be found.")


class Handler(BaseHTTPRequestHandler):
    server_version = "ServiceOffice"
    sys_version = ""
    timeout = 15

    def log_message(self, fmt, *args):
        pass

    def send_data(self, status, data, kind, extra=()):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "private, no-store")
        self.send_header("Vary", "Cookie")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Robots-Tag", "noindex, nofollow, noarchive")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self'; "
                         "img-src 'self' data:; connect-src 'self'; font-src 'self'; "
                         "object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        for key, val in extra:
            self.send_header(key, val)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def json(self, payload, status=200, extra=()):
        self.send_data(status, json.dumps(payload, separators=(",", ":")).encode(),
                       "application/json; charset=utf-8", extra)

    def read_object(self):
        try:
            lengths = self.headers.get_all("Content-Length", [])
            if len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,9}", lengths[0]):
                raise ValueError
            length = int(lengths[0])
        except ValueError:
            raise Problem(400, "invalid_request", "A content length is required.") from None
        if self.headers.get("Transfer-Encoding"):
            raise Problem(400, "invalid_request", "Invalid request encoding.")
        if length > MAX_JSON:
            raise Problem(413, "too_large", "The request is too large.")
        if self.headers.get_content_type() != "application/json":
            raise Problem(415, "invalid_type", "A JSON request is required.")
        try:
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
            if len(raw) != length or not isinstance(data, dict):
                raise ValueError
            # Reject lone surrogate escapes before storing strings.
            json.dumps(data, ensure_ascii=False).encode("utf-8")
        except (ValueError, RecursionError):
            raise Problem(400, "invalid_request", "Invalid JSON object.") from None
        return data

    def token(self, name=COOKIE):
        cookies = SimpleCookie()
        try:
            cookies.load(self.headers.get("Cookie", ""))
        except CookieError:
            return ""
        value = cookies[name].value if name in cookies else ""
        return value if identity.BROWSER_TOKEN.fullmatch(value) else ""

    def check_origin(self):
        if self.headers.get("Origin") != self.server.origin or self.headers.get(
                "Sec-Fetch-Site", "same-origin") not in ("none", "same-origin"):
            raise Problem(403, "forbidden", "Open the office and try again.")

    def login(self, old_token):
        data = self.read_object()
        user, password = data.get("email"), data.get("password")
        if not isinstance(user, str) or len(user) > 254 or not isinstance(password, str) or len(password) > 1024:
            raise Problem(400, "invalid_request", "Enter an email address and password.")
        user = user.strip().lower()
        passwords = self.server.passwords
        reservation = storage.reserve_attempt(user if user in passwords else "unknown", self.client_address[0])
        if reservation is None:
            raise Problem(429, "rate_limited", "Too many attempts. Try again in ten minutes.")
        valid = identity.verify(passwords, user, password)
        if not valid:
            raise Problem(401, "invalid_credentials", "Check the email address and password.")
        try:
            token, current = identity.create_session(user, storage.digest(old_token) if old_token else None)
        except identity.AccessError:
            raise Problem(401, "invalid_credentials", "Check the email address and password.") from None
        storage.release_attempt(reservation)
        self.json(current, extra=[("Set-Cookie", f"{COOKIE}={token}{COOKIE_ATTRS}; Max-Age={storage.SESSION_SECONDS}")])

    def static(self, path):
        name = unquote(path).lstrip("/") or "index.html"
        candidate = (STATIC / name).resolve()
        if not candidate.is_relative_to(STATIC) or not candidate.is_file():
            raise missing()
        kind = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
        self.send_data(200, candidate.read_bytes(), kind)

    def dispatch(self):
        if self.headers.get_all("Host") != [self.server.host]:
            raise Problem(403, "forbidden", "Open the local office and try again.")
        url = urlsplit(self.path)
        path = url.path
        method = "GET" if self.command == "HEAD" else self.command
        if not path.startswith("/api/"):
            if method != "GET":
                raise missing()
            return self.static(path)
        token = self.token()
        mutating = method in ("POST", "PATCH", "DELETE")
        if mutating:
            self.check_origin()
        if path == "/api/login" and method == "POST":
            return self.login(token)
        current = identity.session(token)
        if current and current["user"] not in self.server.passwords:
            current = None
        if path == "/api/session" and method == "GET":
            return self.json(current or {"user": None, "csrf": None, "role": None})
        if not current:
            raise Problem(401, "unauthorized", "Sign in to continue.")
        if mutating:
            provided = self.headers.get("X-CSRF-Token", "")
            if not provided.isascii() or not hmac.compare_digest(provided, current["csrf"]):
                raise Problem(403, "csrf", "Refresh the office and try again.")
        if path == "/api/logout" and method == "POST":
            storage.end_session(token)
            return self.json({"ok": True}, extra=[("Set-Cookie", f"{COOKIE}={COOKIE_ATTRS}; Max-Age=0")])
        if path == "/api/users" and method == "GET":
            return self.json({"users": identity.users(token)})
        if path == "/api/users" and method == "POST":
            data = self.read_object()
            return self.json({"user": identity.add_user(token, data.get("email"), data.get("role"), self.server.passwords)}, 201)
        user_path = re.fullmatch(r"/api/users/([^/]+)", path)
        if user_path and method == "DELETE":
            identity.remove_user(token, unquote(user_path[1], errors="strict"))
            return self.json({"ok": True})
        if path == "/api/leads" and method == "GET":
            return self.json({"leads": storage.leads()})
        match = re.fullmatch(r"/api/leads/([1-9][0-9]{0,17})", path)
        if match and method in ("GET", "PATCH"):
            changes = self.read_object() if method == "PATCH" else None
            val = storage.lead(int(match[1]), changes)
            if val is None:
                raise missing()
            return self.json({"lead": val})
        raise missing()

    def handle_request(self):
        try:
            self.dispatch()
            return
        except Problem as exc:
            error = exc
        except identity.AccessError as exc:
            errors = {
                "admin_required": Problem(403, "admin_required", "Administrator access is required."),
                "access_denied": Problem(403, "access_denied", "This account cannot access the office."),
                "user_exists": Problem(409, "user_exists", "This user already has access."),
                "self_remove": Problem(409, "self_remove", "You cannot remove your own access."),
                "last_admin": Problem(409, "last_admin", "The office must have an administrator."),
                "user_missing": missing(),
            }
            error = errors[exc.code]
        except storage.Conflict:
            error = Problem(409, "conflict", "The lead changed since you opened it. Review the latest version.")
        except (storage.Invalid, ValueError):
            error = Problem(400, "invalid_request", "Check the supplied fields.")
        except (BrokenPipeError, ConnectionResetError):
            return
        except (OSError, *storage.DatabaseError) as exc:
            logging.warning("Office dependency unavailable (%s)", type(exc).__name__)
            error = Problem(503, "unavailable", "Service temporarily unavailable. Try again shortly.")
        except Exception as exc:
            logging.error("Office request failed (%s)", type(exc).__name__)
            error = Problem(500, "server_error", "The request could not be completed.")
        extra = [("Retry-After", "600")] if error.status == 429 else []
        self.json({"error": error.message, "code": error.code}, error.status, extra)

    do_GET = do_HEAD = do_POST = do_PATCH = do_DELETE = handle_request


class LocalHTTP(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    request_queue_size = 32

    def __init__(self, port, passwords):
        self.host = f"127.0.0.1:{port}"
        self.origin = f"http://{self.host}"
        self.passwords = passwords
        self.workers = threading.BoundedSemaphore(24)
        super().__init__(("127.0.0.1", port), Handler)

    def process_request(self, request, client_address):
        self.workers.acquire()
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.workers.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.workers.release()

    def handle_error(self, request, client_address):
        logging.warning("Office connection interrupted")


def serve():
    passwords = identity.configure_credentials()
    identity.bootstrap(passwords)
    port = int(os.environ.get("OFFICE_PORT", "8000"))
    if not 1024 <= port <= 65535:
        raise RuntimeError("Set OFFICE_PORT to a port between 1024 and 65535.")
    with LocalHTTP(port, passwords) as server:
        storage.start_spool_importer()
        server.serve_forever()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action")
    sub.add_parser("serve")
    sub.add_parser("ingest", help="Import ready spool files")
    ingest = sub.add_parser("import", help="Import a single intake JSON object")
    ingest.add_argument("file", nargs="?", default="-", help="JSON file path, or - for stdin")
    args = cli.parse_args()
    os.umask(0o077)
    storage.initialize()
    if args.action == "ingest":
        print(storage.import_spool(force=True))
    elif args.action == "import":
        if args.file == "-":
            raw = sys.stdin.buffer.read(storage.INTAKE_LIMIT + 1)
        else:
            with open(args.file, "rb") as source:
                raw = source.read(storage.INTAKE_LIMIT + 1)
        if len(raw) > storage.INTAKE_LIMIT:
            cli.error("Intake is too large")
        try:
            with storage.db() as conn:
                count = storage.intake(conn, json.loads(raw))
        except (ValueError, RecursionError):
            cli.error("Invalid intake object")
        print(count)
    else:
        serve()


if __name__ == "__main__":
    main()
