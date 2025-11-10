from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, Optional

from shared.utils import sign_payload

try:  # optional dependency
    import requests  # type: ignore
except ImportError:  # pragma: no cover - fallback to urllib
    requests = None


@dataclass
class UploadResult:
    success: bool
    status_code: int
    response: Dict[str, Any] | None = None
    error: Optional[str] = None


class CloudUploader:
    """Send anonymised payloads to the orchestrator."""

    def __init__(
        self,
        api_url: str,
        *,
        api_key: Optional[str] = None,
        signing_secret: Optional[bytes] = None,
        verify_ssl: bool = True,
        timeout: float = 10.0,
    ) -> None:
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.signing_secret = signing_secret
        self.verify_ssl = verify_ssl
        self.timeout = timeout

    def upload(self, payload: Dict[str, Any]) -> UploadResult:
        body, extra_headers = self._prepare_body(payload)
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        headers.update(extra_headers)

        endpoint = f"{self.api_url}/captures"

        if requests:
            try:
                response = requests.post(
                    endpoint,
                    data=body,
                    headers=headers,
                    timeout=self.timeout,
                    verify=self.verify_ssl,
                )
                parsed = self._safe_json(response.text)
                return UploadResult(
                    success=response.status_code in {200, 202},
                    status_code=response.status_code,
                    response=parsed,
                    error=None if response.ok else response.text,
                )
            except requests.RequestException as exc:  # pragma: no cover - network issues
                return UploadResult(False, 0, error=str(exc), response=None)

        # urllib fallback
        req = urllib.request.Request(endpoint, data=body.encode("utf-8"), headers=headers)
        context = None if self.verify_ssl else ssl._create_unverified_context()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=context) as response:
                status_code = response.getcode()
                text = response.read().decode("utf-8")
                parsed = self._safe_json(text)
                return UploadResult(success=status_code in {200, 202}, status_code=status_code, response=parsed)
        except urllib.error.HTTPError as exc:  # pragma: no cover - propagate error
            text = exc.read().decode("utf-8", errors="ignore")
            return UploadResult(False, exc.code, error=text)
        except urllib.error.URLError as exc:
            return UploadResult(False, 0, error=str(exc))

    # ------------------------------------------------------------------

    def _prepare_body(self, payload: Dict[str, Any]) -> tuple[str, Dict[str, str]]:
        headers: Dict[str, str] = {}
        if self.signing_secret:
            signature = sign_payload(payload, self.signing_secret)
            headers["X-Diary-Signature"] = signature
        body = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return body, headers

    def _safe_json(self, raw: str) -> Dict[str, Any] | None:
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return None
