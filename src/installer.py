import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Dict
from src.detector import get_os_name
from src.logger import get_logger

logger = get_logger()


def run_tool_action(
    tool_name: str, tool_cfg: Dict, action: str = "install", dry_run: bool = False
) -> bool:
    os_name = get_os_name()
    commands_map = tool_cfg.get(action, {})
    cmd = commands_map.get(os_name)

    if not cmd:
        logger.error(
            f"No '{action}' command configured for {tool_name} on OS '{os_name}'."
        )
        return False

    cmd_str = " ".join(cmd)
    logger.info(f"[{action.upper()}] Target: {tool_name} | OS: {os_name} | Command: {cmd_str}")

    if dry_run:
        logger.info(f"[DRY-RUN] Simulated execution of: {cmd_str}")
        return True

    if shutil.which(cmd[0]) is None:
        logger.error(f"Package manager or runner '{cmd[0]}' is not installed on this system.")
        return False

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0:
            logger.info(f"Successfully completed '{action}' for {tool_name}.")
            if proc.stdout:
                logger.debug(proc.stdout.strip())
            return True
        logger.error(f"Failed to {action} {tool_name} (exit code {proc.returncode}).")
        if proc.stderr:
            logger.error(proc.stderr.strip())
        return False
    except Exception as exc:
        logger.exception(f"Unexpected error during {action} of {tool_name}: {exc}")
        return False


def generate_esim_config(manifest: Dict, output_path: Path) -> Path:
    os_name = get_os_name()
    config_data = {
        "esim_version": manifest.get("esim_version", "2.4"),
        "platform": os_name,
        "tools": {},
    }
    for tool_name, cfg in manifest.get("tools", {}).items():
        exe = cfg["version_cmd"][0]
        resolved_path = shutil.which(exe)
        config_data["tools"][tool_name] = {
            "executable": exe,
            "resolved_path": resolved_path or "NOT_INSTALLED",
            "min_version": cfg["min_version"],
        }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(config_data, f, indent=2)

    logger.info(f"Generated eSim tool path configuration at: {output_path}")
    return output_path
