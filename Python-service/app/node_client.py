"""
Thin HTTP client over the Node.js backend.

The service is NOT allowed to talk to PostgreSQL directly — it only consumes the
Node.js REST API. The tricky part is authentication:

    * POST /auth/login sets httpOnly `accessToken` / `refreshToken` cookies plus a
      readable `csrfToken` cookie.
    * Every protected route requires those cookies AND an `x-csrf-token` header whose
      value hashes (HMAC) to the `csrf_hmac` claim embedded in the access token.

The login cookies are issued with the `Secure` attribute. Browsers happily send
`Secure` cookies to `http://localhost` (localhost is a secure context), but the
Python `requests` library does NOT make that exception — it refuses to resend a
`Secure` cookie over plain http://. To work around that without weakening the
backend, we read the cookie values from the login response once and replay them
manually via the `Cookie` header, which bypasses the cookie-jar's Secure check.
"""

import threading

import requests
from pydantic import ValidationError

from .config import settings
from .models import Student


class NodeApiError(Exception):
    """Raised when the Node.js API cannot satisfy a request."""

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(message)


class StudentNotFoundError(NodeApiError):
    """Raised when the requested student does not exist."""


class NodeApiClient:
    def __init__(self, base_url=None, prefix=None, email=None, password=None, timeout=None):
        self.base_url = (base_url or settings.node_base_url).rstrip("/")
        self.prefix = prefix or settings.node_api_prefix
        self.email = email or settings.service_email
        self.password = password or settings.service_password
        self.timeout = timeout or settings.request_timeout

        self._creds = None  # {"accessToken", "refreshToken", "csrfToken"}
        self._lock = threading.Lock()

    # -- internals ---------------------------------------------------------

    def _url(self, path: str) -> str:
        return f"{self.base_url}{self.prefix}{path}"

    def _login(self) -> None:
        """Authenticate and cache the auth cookie values."""
        with self._lock:
            try:
                resp = requests.post(
                    self._url("/auth/login"),
                    json={"username": self.email, "password": self.password},
                    timeout=self.timeout,
                )
            except requests.exceptions.RequestException as exc:
                raise NodeApiError(503, f"Cannot reach Node.js API at {self.base_url}: {exc}") from exc

            if resp.status_code != 200:
                raise NodeApiError(
                    502,
                    f"Login to Node.js API failed (HTTP {resp.status_code}): {resp.text[:300]}",
                )

            jar = resp.cookies.get_dict()
            creds = {name: jar.get(name) for name in ("accessToken", "refreshToken", "csrfToken")}
            missing = [name for name, value in creds.items() if not value]
            if missing:
                raise NodeApiError(502, f"Login response is missing cookies: {', '.join(missing)}")

            self._creds = creds

    def _auth_headers(self) -> dict:
        creds = self._creds
        cookie_header = "; ".join(f"{name}={value}" for name, value in creds.items())
        return {"x-csrf-token": creds["csrfToken"], "Cookie": cookie_header}

    def _get(self, path: str):
        try:
            return requests.get(self._url(path), headers=self._auth_headers(), timeout=self.timeout)
        except requests.exceptions.RequestException as exc:
            raise NodeApiError(503, f"Cannot reach Node.js API at {self.base_url}: {exc}") from exc

    # -- public API --------------------------------------------------------

    def get_student(self, student_id) -> Student:
        """Fetch a single student's detail from the Node.js API as a validated model."""
        if self._creds is None:
            self._login()

        resp = self._get(f"/students/{student_id}")
        if resp.status_code == 401:
            # Access token likely expired — re-authenticate once and retry.
            self._login()
            resp = self._get(f"/students/{student_id}")

        if resp.status_code == 404:
            raise StudentNotFoundError(404, f"Student with id {student_id} was not found")
        if resp.status_code != 200:
            raise NodeApiError(
                resp.status_code if 400 <= resp.status_code < 600 else 502,
                f"Node.js API returned HTTP {resp.status_code}: {resp.text[:300]}",
            )

        try:
            return Student.model_validate(resp.json())
        except ValidationError as exc:
            raise NodeApiError(502, f"Unexpected student payload from Node.js API: {exc}") from exc
