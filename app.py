"""Standalone HTTP app entrypoint for the generated product."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from fastapi import FastAPI
from pydantic import BaseModel, Field

from policy import handle_delivery
from runtime_lib import AppStateDB, WorldToolClient, pop_nlu_usage, reset_nlu_usage

APP_DIR = Path(__file__).resolve().parent
MOLD = yaml.safe_load((APP_DIR / "MOLD.yaml").read_text(encoding="utf-8"))
APP_VERSION = os.environ.get("APP_VERSION", str(MOLD.get("version", "v1")))
STATE_DB = AppStateDB(Path(os.environ.get("APP_STATE_DB", str(APP_DIR / "app_state.db"))))

WORLD_MCP_URL = os.environ.get("WORLD_MCP_URL", "")
WORLD_TOKEN = os.environ.get("WORLD_TOKEN", "")
DELIVERY_TIMEOUT_SECONDS = float(os.environ.get("APP_DELIVERY_TIMEOUT_SECONDS", "55.0"))
WORLD_RETRY_BUDGET_SECONDS = float(
    os.environ.get(
        "APP_WORLD_RETRY_BUDGET_SECONDS",
        str(max(12.0, min(28.0, DELIVERY_TIMEOUT_SECONDS * 0.5))),
    )
)
WORLD_TIMEOUT_SECONDS = float(
    os.environ.get(
        "APP_WORLD_TIMEOUT_SECONDS",
        str(min(15.0, max(8.0, DELIVERY_TIMEOUT_SECONDS * 0.22))),
    )
)
WORLD_MAX_RETRIES = int(os.environ.get("APP_WORLD_MAX_RETRIES", "4"))
IDEMPOTENT_TOOLS = {
    str(s.get("tool_name"))
    for s in (MOLD.get("services") or [])
    if isinstance(s, dict)
    and (
        s.get("requires_idempotency_key")
        or "idempotency_key" in (((s.get("input_schema") or {}).get("properties") or {}))
    )
}
WORLD_CLIENT = (
    WorldToolClient(
        WORLD_MCP_URL,
        WORLD_TOKEN,
        STATE_DB,
        max_retries=WORLD_MAX_RETRIES,
        timeout_seconds=WORLD_TIMEOUT_SECONDS,
        retry_budget_seconds=WORLD_RETRY_BUDGET_SECONDS,
        idempotent_tools=IDEMPOTENT_TOOLS,
    )
    if WORLD_MCP_URL and WORLD_TOKEN
    else None
)


class DeliverReq(BaseModel):
    request_id: str
    kind: str
    virtual_now: str
    payload: dict[str, Any] = Field(default_factory=dict)


app = FastAPI(title=str(MOLD.get("product_id", "product-app")), version=APP_VERSION)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": APP_VERSION}


@app.post("/deliver")
def deliver(req: DeliverReq) -> dict[str, Any]:
    reset_nlu_usage()
    try:
        status, summary = handle_delivery(
            request_id=req.request_id,
            kind=req.kind,
            virtual_now=req.virtual_now,
            payload=req.payload,
            mold=MOLD,
            state_db=STATE_DB,
            world=WORLD_CLIENT,
        )
    except Exception as exc:  # noqa: BLE001
        status, summary = "rejected", f"Delivery failed: {type(exc).__name__}"
    usage = pop_nlu_usage()
    return {
        "request_id": req.request_id,
        "status": status,
        "served_by_version": APP_VERSION,
        "summary": summary,
        "usage": usage,
    }
