"""Small typed client for the SMS batch endpoint."""

from dataclasses import asdict, dataclass
import json
import os
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class SmsBatchRequest:
    recipients: tuple[str, ...]
    content: str
    signature: str


class InfraiError(RuntimeError):
    def __init__(self, code: str, details: Any, status: int):
        super().__init__(f"{code}: {details}")
        self.code = code
        self.details = details
        self.status = status


class _Sms:
    def __init__(self, client: "InfraiClient"):
        self._client = client

    @property
    def batch(self) -> "_Batch":
        return _Batch(self._client)


class _Batch:
    def __init__(self, client: "InfraiClient"):
        self._client = client

    def send(self, request: SmsBatchRequest) -> dict[str, Any]:
        idempotency_key = "course-deadline-" + str(abs(hash(request)))
        return self._client.request(
            "POST",
            "/v1/sms/batch/send",
            {"messages": [asdict(request)], "idempotency_key": idempotency_key},
            idempotency_key=idempotency_key,
        )


class InfraiClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")
        self.sms = _Sms(self)

    def request(
        self,
        method: str,
        path: str,
        body: dict[str, Any],
        idempotency_key: str,
    ) -> dict[str, Any]:
        for attempt in range(3):
            request = Request(
                self.base_url + path,
                data=json.dumps(body).encode("utf-8"),
                method=method,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "Idempotency-Key": idempotency_key,
                },
            )
            try:
                with urlopen(request, timeout=20) as response:
                    status = response.status
                    envelope = json.loads(response.read().decode("utf-8"))
            except HTTPError as error:
                status = error.code
                envelope = json.loads(error.read().decode("utf-8"))
            except URLError as error:
                if attempt == 2:
                    raise RuntimeError(f"transport error: {error.reason}") from error
                time.sleep(2**attempt)
                continue

            if not envelope.get("ok"):
                raise InfraiError(
                    envelope.get("error", {}).get("code", "REQUEST_REJECTED"),
                    envelope.get("error", {}),
                    status,
                )
            if status == 429:
                if attempt == 2:
                    raise InfraiError("RATE_LIMITED", envelope.get("error", {}), status)
                time.sleep(2**attempt)
                continue
            return envelope.get("data", {})
        raise RuntimeError("request did not complete")


infrai = InfraiClient
