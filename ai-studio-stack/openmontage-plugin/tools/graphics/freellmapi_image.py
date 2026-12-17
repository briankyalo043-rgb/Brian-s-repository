"""Free image generation through a FreeLLMAPI gateway.

FreeLLMAPI routes ``POST /v1/images/generations`` across free-tier image
providers and falls over to the next one when a provider is rate limited. With
no paid image key configured, this gives OpenMontage's Remotion path real stills
to animate. Image editing rides the same endpoint through the ``image`` field.
"""

from __future__ import annotations

import base64
import time
from pathlib import Path
from typing import Any

from tools import _freellmapi as gateway
from tools.base_tool import (
    BaseTool,
    Determinism,
    ExecutionMode,
    ResourceProfile,
    RetryPolicy,
    ToolResult,
    ToolRuntime,
    ToolStability,
    ToolStatus,
    ToolTier,
)

_MAX_EDIT_BYTES = 8 * 1024 * 1024  # gateway limit per source image


class FreeLLMAPIImage(BaseTool):
    name = "freellmapi_image"
    version = "0.1.0"
    tier = ToolTier.GENERATE
    capability = "image_generation"
    provider = "freellmapi"
    stability = ToolStability.EXPERIMENTAL
    execution_mode = ExecutionMode.SYNC
    determinism = Determinism.STOCHASTIC
    runtime = ToolRuntime.API

    dependencies = []  # readiness is probed in get_status()
    install_instructions = gateway.INSTALL_INSTRUCTIONS
    fallback = "flux_image"
    agent_skills = ["voicestudio-freellmapi"]

    capabilities = ["generate_image", "generate_illustration", "text_to_image", "edit_image"]
    supports = {
        "negative_prompt": False,
        "seed": False,
        "custom_size": True,
        "image_edit": True,
        "automatic_failover": True,
    }
    best_for = [
        "zero-cost scene stills for Remotion-animated video",
        "storyboards and concept frames",
        "drafts before spending on a paid image provider",
    ]
    not_good_for = [
        "reproducible output (no seed control)",
        "exact size control (some free providers ignore size)",
        "text rendered inside the image",
    ]

    input_schema = {
        "type": "object",
        "required": ["prompt"],
        "properties": {
            "prompt": {"type": "string"},
            "width": {"type": "integer", "default": 1024},
            "height": {"type": "integer", "default": 1024},
            "model": {
                "type": "string",
                "default": "auto",
                "description": "'auto' lets the gateway router pick; or pin a model id from the dashboard's Image tab.",
            },
            "image_path": {
                "type": "string",
                "description": "Source image to edit (PNG, JPEG or WebP, up to 8 MB). Only some free providers can edit.",
            },
            "image_url": {"type": "string", "description": "https:// source image to edit."},
            "output_path": {"type": "string"},
        },
    }

    resource_profile = ResourceProfile(
        cpu_cores=1, ram_mb=256, vram_mb=0, disk_mb=50, network_required=True
    )
    retry_policy = RetryPolicy(max_retries=1, retryable_errors=["rate_limit", "timeout"])
    idempotency_key_fields = ["prompt", "width", "height", "model", "image_path", "image_url"]
    side_effects = ["writes image file to output_path", "calls the FreeLLMAPI gateway"]
    user_visible_verification = ["Inspect the image for relevance, artifacts and style consistency"]

    def get_status(self) -> ToolStatus:
        return ToolStatus.AVAILABLE if gateway.gateway_ready() else ToolStatus.UNAVAILABLE

    def estimate_cost(self, inputs: dict[str, Any]) -> float:
        return 0.0

    @staticmethod
    def _source_image(inputs: dict[str, Any]) -> str | None:
        if inputs.get("image_url"):
            url = str(inputs["image_url"])
            if not url.startswith("https://"):
                raise ValueError("image_url must be an https:// URL")
            return url
        if inputs.get("image_path"):
            path = Path(inputs["image_path"])
            if not path.is_file():
                raise ValueError(f"image_path not found: {path}")
            raw = path.read_bytes()
            if len(raw) > _MAX_EDIT_BYTES:
                raise ValueError("image_path is larger than the gateway's 8 MB limit")
            mime = {".png": "image/png", ".webp": "image/webp"}.get(path.suffix.lower(), "image/jpeg")
            return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"
        return None

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        import requests

        prompt = (inputs.get("prompt") or "").strip()
        if not prompt:
            return ToolResult(success=False, error="prompt is required")
        if not gateway.api_key():
            return ToolResult(success=False, error="FREELLMAPI_API_KEY is not set. " + self.install_instructions)

        start = time.time()
        model = inputs.get("model") or "auto"
        width = int(inputs.get("width", 1024))
        height = int(inputs.get("height", 1024))
        body: dict[str, Any] = {
            "prompt": prompt,
            "model": model,
            "n": 1,
            "size": f"{width}x{height}",
            "response_format": "b64_json",
        }

        try:
            source = self._source_image(inputs)
            if source:
                body["image"] = source

            resp = requests.post(
                f"{gateway.base_url()}/v1/images/generations",
                headers={**gateway.auth_headers(), "Content-Type": "application/json"},
                json=body,
                timeout=180,
            )
            if resp.status_code != 200:
                return ToolResult(success=False, error=f"FreeLLMAPI image failed: {gateway.error_message(resp)}")
            payload = resp.json()
            items = payload.get("data") or []
            if not items:
                return ToolResult(success=False, error="FreeLLMAPI returned no image data")
            item = items[0]

            if item.get("b64_json"):
                image_bytes = base64.b64decode(item["b64_json"])
            elif str(item.get("url", "")).startswith("data:"):
                image_bytes = base64.b64decode(item["url"].split(",", 1)[1])
            elif item.get("url"):
                download = requests.get(item["url"], timeout=60)
                download.raise_for_status()
                image_bytes = download.content
            else:
                return ToolResult(success=False, error="FreeLLMAPI image item had neither b64_json nor url")

            extension = gateway.sniff_image_extension(image_bytes)
            if extension is None:
                return ToolResult(success=False, error="FreeLLMAPI returned bytes that are not a PNG, JPEG or WebP image")

            if inputs.get("output_path"):
                output_path = Path(inputs["output_path"])
            else:
                output_path = Path(f"generated_image{extension}")
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(image_bytes)
        except Exception as exc:
            return ToolResult(success=False, error=f"FreeLLMAPI image generation failed: {exc}")

        routed_provider = payload.get("provider")
        routed_model = payload.get("model") or model
        return ToolResult(
            success=True,
            data={
                "provider": self.provider,
                "routed_provider": routed_provider,
                "routed_model": routed_model,
                "prompt": prompt,
                "output": str(output_path),
                "format": extension.lstrip("."),
                "edited": bool(inputs.get("image_path") or inputs.get("image_url")),
            },
            artifacts=[str(output_path)],
            cost_usd=0.0,
            duration_seconds=round(time.time() - start, 2),
            model=f"freellmapi/{routed_model}",
        )
