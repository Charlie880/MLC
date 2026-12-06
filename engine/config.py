"""Settings (from the environment / .env) and tenant config (from business_profile.json).

Nothing tenant-specific is hardcoded in the engine: branch names, lead fields, the business's
own phone numbers and the escalation contact all come from the tenant files.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent


def load_dotenv(path: Path = ROOT / ".env") -> None:
    """Minimal .env loader: KEY=VALUE lines, no overwrite of real env vars, empty values skipped."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.split(" #", 1)[0]  # allow trailing comments
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if value and key not in os.environ:
            os.environ[key] = value


# --------------------------------------------------------------------------- tenant


class LeadFieldSpec(BaseModel):
    key: str
    label: str
    type: str
    required: bool = False
    allowed_values: list[str] | None = None
    notes: str | None = None


class Escalation(BaseModel):
    email: str
    hours: str


class TenantConfig(BaseModel):
    tenant_id: str
    business_name: str
    industry: str
    languages: list[str]
    channels: list[str]
    lead_fields: list[LeadFieldSpec]
    business_contact_numbers: list[str]
    escalation: Escalation
    # Not in business_profile.json: spelling variants per branch, kept in a separate tenant file.
    branch_aliases: dict[str, list[str]] = {}

    @property
    def branches(self) -> list[str]:
        for f in self.lead_fields:
            if f.key == "preferred_branch" and f.allowed_values:
                return f.allowed_values
        return []

    @property
    def business_numbers_normalized(self) -> set[str]:
        return {"".join(ch for ch in n if ch.isdigit()) for n in self.business_contact_numbers}

    @classmethod
    def load(cls, profile_path: Path, aliases_path: Path | None = None) -> TenantConfig:
        data = json.loads(profile_path.read_text(encoding="utf-8"))
        if aliases_path and aliases_path.exists():
            data["branch_aliases"] = json.loads(aliases_path.read_text(encoding="utf-8"))["aliases"]
        tenant = cls.model_validate(data)
        unknown = set(tenant.branch_aliases) - set(tenant.branches)
        if unknown:
            raise ValueError(f"branch aliases for unknown branches: {sorted(unknown)}")
        return tenant


# --------------------------------------------------------------------------- engine settings

ProviderName = Literal["openai", "anthropic", "mock"]


class Settings(BaseModel):
    provider: ProviderName
    model: str
    temperature: float | None = 0.0
    reasoning_effort: str | None = None  # passed through only if set (OpenAI reasoning models)
    max_output_tokens: int = 600
    max_attempts: int = 2  # generate attempts per message; every attempt is logged as a call
    request_timeout_s: float = 20.0  # per HTTP request; a timeout is a logged failed attempt, then retried
    history_turns: int = 4  # recent turns sent to the model; the KB prefix is what gets cached
    validation_mode: Literal["flag", "enforce"] = "flag"  # flag = log only; enforce = fallback reply
    context: str = "full_kb"  # context strategy, see engine/context.py

    kb_dir: Path = ROOT / "kb"
    profile_path: Path = ROOT / "business_profile.json"
    aliases_path: Path = ROOT / "config" / "branch_aliases.json"
    pricing_path: Path = ROOT / "config" / "pricing.json"

    @classmethod
    def from_env(cls, mock: bool = False) -> Settings:
        load_dotenv()
        env = os.environ.get

        if mock:
            provider: ProviderName = "mock"
        else:
            requested = (env("ENGINE_PROVIDER") or env("PROVIDER") or "").strip().lower()
            if requested in ("openai", "anthropic"):
                provider = requested  # type: ignore[assignment]
            elif env("OPENAI_API_KEY"):
                provider = "openai"
            elif env("ANTHROPIC_API_KEY"):
                provider = "anthropic"
            else:
                raise SystemExit("No provider key found. Set OPENAI_API_KEY or ANTHROPIC_API_KEY, or use --mock.")
            key_var = "OPENAI_API_KEY" if provider == "openai" else "ANTHROPIC_API_KEY"
            if not env(key_var):
                raise SystemExit(f"ENGINE_PROVIDER={provider} but {key_var} is not set.")

        model = "mock" if mock else (env("ENGINE_MODEL") or "")
        if not model:
            raise SystemExit("Set ENGINE_MODEL in .env (the model is a measured choice, not a default).")

        temp = env("ENGINE_TEMPERATURE")
        return cls(
            provider=provider,
            model=model,
            temperature=None if temp in ("", "none", "None") else float(temp) if temp else 0.0,
            reasoning_effort=env("ENGINE_REASONING_EFFORT") or None,
            max_output_tokens=int(env("ENGINE_MAX_OUTPUT_TOKENS") or 600),
            max_attempts=int(env("ENGINE_MAX_ATTEMPTS") or 2),
            request_timeout_s=float(env("ENGINE_TIMEOUT_S") or 20),
            history_turns=int(env("ENGINE_HISTORY_TURNS") or 4),
            validation_mode=(env("ENGINE_VALIDATION_MODE") or "flag"),  # type: ignore[arg-type]
            context=env("ENGINE_CONTEXT") or "full_kb",
        )
