"""HubSpot read-only client. The key comes from the environment variable the scope names, else the macOS Keychain,
and is never printed."""
import json, os, subprocess, time, urllib.error, urllib.parse, urllib.request
from typing import Optional

BASE = "https://api.hubapi.com"
TOKEN_ENV = "CRM_API_KEY"
SEARCH_GAP = 0.25
MAX_RETRIES = 5
CALL_GAP = 0.11
PAGE = 200


class HubSpotError(Exception):
    def __init__(self, status: int, path: str):
        super().__init__(f"HubSpot answered {status} on {path}")
        self.status, self.path = status, path


class NoKey(Exception):
    """No key where the scope says to look. The message names the variable, never a value."""


def keychain_token(service: str) -> str:
    return subprocess.run(["security", "find-generic-password", "-s", service, "-w"],
                          capture_output=True, text=True, check=True).stdout.strip()


def read_token(scope: dict) -> str:
    """The variable first; the Keychain only when the variable is absent or empty and the scope names a service."""
    name = scope.get("token_env") or TOKEN_ENV
    value = os.environ.get(name, "").strip()
    if value:
        return value
    service = scope.get("keychain_service")
    if not service:
        raise NoKey(f"no key: set the environment variable {name}")
    try:
        value = keychain_token(service)
    except (OSError, subprocess.CalledProcessError):
        value = ""
    if not value:
        raise NoKey(f"no key: {name} is not set and the Keychain holds no item for service {service}")
    return value


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """urllib copies the Authorization header onto a redirect, so a redirect is refused."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def urllib_transport(token: str):
    opener = urllib.request.build_opener(NoRedirect())
    def send(method, url, body):
        req = urllib.request.Request(url, data=body, method=method,
                                     headers={"Authorization": f"Bearer {token}",
                                              "Content-Type": "application/json"})
        try:
            with opener.open(req, timeout=60) as r:
                return r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), e.read()
    return send


class Client:
    def __init__(self, transport=None, sleep=time.sleep, token: Optional[str] = None, gap: float = CALL_GAP):
        self.sleep, self.gap = sleep, gap
        if transport is None and not token:
            raise NoKey("no key: the client needs a token, read with read_token(scope)")
        self.transport = transport or urllib_transport(token)

    def _call(self, method: str, path: str, params: Optional[dict] = None, body: Optional[dict] = None) -> dict:
        url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
        data = json.dumps(body).encode() if body is not None else None
        if self.gap:
            self.sleep(self.gap)
        for attempt in range(MAX_RETRIES + 1):
            try:
                status, headers, payload = self.transport(method, url, data)
            except (urllib.error.URLError, OSError):
                status, headers, payload = 0, {}, b""
            if (status == 429 or status == 0 or status >= 500) and attempt < MAX_RETRIES:
                self.sleep(float(headers.get("Retry-After") or 10))
                continue
            if status == 0 or status >= 300:
                raise HubSpotError(status, path)
            return json.loads(payload or b"{}")
        raise HubSpotError(status, path)

    def get(self, path: str, params: Optional[dict] = None) -> dict:
        return self._call("GET", path, params)

    def post(self, path: str, body: dict) -> dict:
        return self._call("POST", path, body=body)

    def search_page(self, object_type: str, body: dict) -> dict:
        self.sleep(SEARCH_GAP)
        return self._call("POST", f"/crm/v3/objects/{object_type}/search", body=body)

    def search_total(self, object_type: str, filters: Optional[list] = None) -> int:
        body = {"filterGroups": [{"filters": filters}] if filters else [],
                "properties": ["hs_object_id"], "limit": 1}
        return int(self.search_page(object_type, body).get("total", 0))

    def search_ids(self, object_type: str, filters: list) -> list:
        """Every id matching the filters. The search API stops paging at 10,000 results, so each page is a fresh
        search over the ids above the last one read, never an `after` cursor."""
        ids, last = [], "0"
        while True:
            body = {"filterGroups": [{"filters": filters + [{"propertyName": "hs_object_id", "operator": "GT", "value": last}]}],
                    "properties": ["hs_object_id"],
                    "sorts": [{"propertyName": "hs_object_id", "direction": "ASCENDING"}],
                    "limit": PAGE}
            batch = [str(r["id"]) for r in self.search_page(object_type, body).get("results", [])]
            ids.extend(batch)
            if len(batch) < PAGE:
                return ids
            last = batch[-1]

    def paged(self, path: str, params: Optional[dict] = None) -> list:
        params, out = dict(params or {}), []
        while True:
            page = self.get(path, params)
            out.extend(page.get("results", []))
            after = ((page.get("paging") or {}).get("next") or {}).get("after")
            if not after:
                return out
            params["after"] = after


def connect(scope: dict) -> Client:
    return Client(token=read_token(scope))
