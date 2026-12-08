"""Names and the sandbox image. Everything in Modal is prefixed so it can't
collide with other projects in the same workspace."""
from pathlib import Path

import modal

APP = "aiaf-optimizer"
VOLUME = "aiaf-optimizer-data"
DICT = "aiaf-optimizer-state"
CLAUDE_SECRET = "aiaf-optimizer-claude"
TELEGRAM_SECRET = "aiaf-optimizer-telegram"  # bot token, your chat ID, webhook secret, relay token
RELAY_SECRET = "aiaf-optimizer-relay"        # for the sandbox: relay URL and token only


def grant_secret(var: str) -> str:
    """One Modal Secret per key granted with ./opt grant."""
    return "aiaf-optimizer-grant-" + var.lower().replace("_", "-")
SANDBOX_NAME = "active"  # one fixed name: Modal refuses a second running one

# Pinned: the rate_limit_event fields we rely on were checked on this version.
CLAUDE_VERSION = "2.1.332"
AGENT_UID = 1000

RUNTIME = Path(__file__).resolve().parent.parent / "runtime"

# The lab: deployed functions the agent runs experiments in (agentctl lab), and their storage.
LAB_VOLUME = "aiaf-optimizer-lab"


def volume() -> modal.Volume:
    return modal.Volume.from_name(VOLUME, create_if_missing=True, version=2)


def lab_volume() -> modal.Volume:
    return modal.Volume.from_name(LAB_VOLUME, create_if_missing=True, version=2)


def base_image() -> modal.Image:
    return (
        modal.Image.debian_slim(python_version="3.12")
        .apt_install("curl", "git", "ca-certificates", "procps", "build-essential", "jq")
        .run_commands(
            f"curl -fsSL https://claude.ai/install.sh | bash -s {CLAUDE_VERSION}",
            "cp -L /root/.local/bin/claude /usr/local/bin/claude && chmod 755 /usr/local/bin/claude",
            f"useradd -m -u {AGENT_UID} -s /bin/bash agent",
            "claude --version",
        )
        # common tools for analysis in the agent's own (CPU) sandbox
        .pip_install("numpy", "pandas", "scipy", "matplotlib", "scikit-learn", "requests", "openai", "tqdm")
    )


def sandbox_image() -> modal.Image:
    # Copied into the image so the tick can reuse it by ID, without these files.
    return (
        base_image()
        .add_local_dir(str(RUNTIME), "/opt/runtime", copy=True, ignore=["__pycache__", "*.pyc"])
        .run_commands("chmod 755 /opt/runtime/agentctl && ln -sf /opt/runtime/agentctl /usr/local/bin/agentctl")
    )


def lab_image() -> modal.Image:
    """What lab jobs run in: GPU-ready PyTorch with the usual tools for small open models."""
    return (
        modal.Image.debian_slim(python_version="3.12")
        .apt_install("git", "curl", "build-essential")
        .run_commands("useradd -m -u 1000 job")
        .pip_install(
            "vllm", "transformers", "accelerate", "peft", "trl", "datasets", "bitsandbytes",
            "sentencepiece", "safetensors", "huggingface_hub", "numpy", "pandas", "scipy",
            "scikit-learn", "matplotlib", "openai", "tqdm",
        )
        .env({"HF_HOME": "/lab/hf", "HF_XET_HIGH_PERFORMANCE": "1", "PYTHONUNBUFFERED": "1"})
        .add_local_python_source("control")
    )
