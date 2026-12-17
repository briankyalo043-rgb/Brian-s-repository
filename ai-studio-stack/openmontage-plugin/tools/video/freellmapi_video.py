"""Free text-to-video and image-to-video through a FreeLLMAPI gateway.

FreeLLMAPI serves ``POST /v1/videos/generations`` from free-tier video
providers and returns the finished MP4 in the response body. A job can run for
minutes and the gateway bounds it to about five minutes, so this tool waits up
to 330 seconds and reports a clear error if the provider does not finish.
"""

from __future__ import annotations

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


def looks_like_mp4(data: bytes) -> bool:
    """MP4 and MOV containers carry an 'ftyp' box right after the size field."""
    return len(data) > 12 and data[4:8] == b"ftyp"


class FreeLLMAPIVideo(BaseTool):
    name = "freellmapi_video"
    version = "0.1.0"
    tier = ToolTier.GENERATE
    capability = "video_generation"
    provider = "freellmapi"
    stability = ToolStability.EXPERIMENTAL
    execution_mode = ExecutionMode.SYNC
    determinism = Determinism.STOCHASTIC
    runtime = ToolRuntime.API

    dependencies = []  # readiness is probed in get_status()
    install_instructions = gateway.INSTALL_INSTRUCTIONS
    fallback = None
    agent_skills = ["voicestudio-freellmapi"]

    capabilities = ["generate_video", "text_to_video", "image_to_video"]
    supports = {
        "text_to_video": True,
        "image_to_video": True,
        "seed": True,
        "native_audio": False,
        "automatic_failover": True,
    }
    best_for = [
        "free b-roll and short atmospheric clips",
        "drafting shots before paying for a premium video model",
    ]
    not_good_for = [
        "long clips",
        "consistent characters across shots",
        "predictable latency (free providers queue)",
    ]

    input_schema = {
        "type": "object",
        "required": ["prompt"],
        "properties": {
            "prompt": {"type": "string"},
            "model": {"type": "string", "default": "auto"},
            "duration": {"type": "integer", "minimum": 1, "maximum": 120, "default": 5},
            "aspect_ratio": {"type": "string", "enum": ["16:9", "9:16"], "default": "16:9"},
            "image_url": {
                "type": "string",
                "description": "https:// URL of a start frame for image-to-video. The gateway does not accept local files here.",
            },
            "seed": {"type": "integer", "minimum": -1, "maximum": 2147483647},
            "audio": {"type": "boolean", "default": False},
            "output_path": {"type": "string"},
        },
    }

    resource_profile = ResourceProfile(
        cpu_cores=1, ram_mb=512, vram_mb=0, disk_mb=200, network_required=True
    )
    retry_policy = RetryPolicy(max_retries=0, retryable_errors=[])
    idempotency_key_fields = ["prompt", "model", "duration", "aspect_ratio", "image_url", "seed"]
    side_effects = ["writes video file to output_path", "calls the FreeLLMAPI gateway"]
    user_visible_verification = ["Watch the clip for motion quality, artifacts and prompt match"]

    def get_status(self) -> ToolStatus:
        return ToolStatus.AVAILABLE if gateway.gateway_ready() else ToolStatus.UNAVAILABLE

    def estimate_cost(self, inputs: dict[str, Any]) -> float:
        return 0.0

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        import requests

        prompt = (inputs.get("prompt") or "").strip()
        if not prompt:
            return ToolResult(success=False, error="prompt is required")
        if not gateway.api_key():
            return ToolResult(success=False, error="FREELLMAPI_API_KEY is not set. " + self.install_instructions)
        image_url = inputs.get("image_url")
        if image_url and not str(image_url).startswith("https://"):
            return ToolResult(success=False, error="image_url must be an https:// URL")

        start = time.time()
        body: dict[str, Any] = {
            "prompt": prompt,
            "model": inputs.get("model") or "auto",
            "duration": int(inputs.get("duration", 5)),
            "aspect_ratio": inputs.get("aspect_ratio", "16:9"),
        }
        if image_url:
            body["image"] = image_url
        if inputs.get("seed") is not None:
            body["seed"] = int(inputs["seed"])
        if inputs.get("audio"):
            body["audio"] = True

        try:
            resp = requests.post(
                f"{gateway.base_url()}/v1/videos/generations",
                headers={**gateway.auth_headers(), "Content-Type": "application/json"},
                json=body,
                timeout=330,
            )
            if resp.status_code != 200:
                return ToolResult(success=False, error=f"FreeLLMAPI video failed: {gateway.error_message(resp)}")
            if not looks_like_mp4(resp.content):
                return ToolResult(success=False, error="FreeLLMAPI returned bytes that are not an MP4 video")

            output_path = Path(inputs.get("output_path") or "generated_video.mp4")
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(resp.content)
        except Exception as exc:
            return ToolResult(success=False, error=f"FreeLLMAPI video generation failed: {exc}")

        routed_provider = resp.headers.get("X-Provider")
        routed_model = resp.headers.get("X-Model") or body["model"]
        return ToolResult(
            success=True,
            data={
                "provider": self.provider,
                "routed_provider": routed_provider,
                "routed_model": routed_model,
                "prompt": prompt,
                "output": str(output_path),
                "format": "mp4",
                "duration_requested": body["duration"],
                "aspect_ratio": body["aspect_ratio"],
            },
            artifacts=[str(output_path)],
            cost_usd=0.0,
            duration_seconds=round(time.time() - start, 2),
            seed=body.get("seed"),
            model=f"freellmapi/{routed_model}",
        )
