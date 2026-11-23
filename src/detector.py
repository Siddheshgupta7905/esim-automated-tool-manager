import importlib.util
import platform
import re
import shutil
import subprocess
from typing import Dict, List, Tuple


def get_os_name() -> str:
    return platform.system()


def parse_version(ver_str: str) -> Tuple[int, ...]:
    nums = re.findall(r"\d+", ver_str)
    return tuple(int(x) for x in nums) if nums else (0,)


def is_version_compatible(installed: str, minimum: str) -> bool:
    inst_tuple = parse_version(installed)
    min_tuple = parse_version(minimum)
    max_len = max(len(inst_tuple), len(min_tuple))
    inst_padded = inst_tuple + (0,) * (max_len - len(inst_tuple))
    min_padded = min_tuple + (0,) * (max_len - len(min_tuple))
    return inst_padded >= min_padded


def check_tool_status(tool_name: str, tool_cfg: Dict) -> Dict:
    version_cmd = tool_cfg["version_cmd"]
    exe = version_cmd[0]
    path = shutil.which(exe)
    if not path:
        return {
            "tool": tool_name,
            "installed": False,
            "version": None,
            "min_version": tool_cfg["min_version"],
            "status": "MISSING",
            "path": None,
        }

    try:
        proc = subprocess.run(
            version_cmd,
            capture_output=True,
            text=True,
            timeout=10,
        )
        output = (proc.stdout or "") + "\n" + (proc.stderr or "")
        match = re.search(tool_cfg["version_regex"], output)
        version = match.group(1) if match else "unknown"
        if version != "unknown" and is_version_compatible(version, tool_cfg["min_version"]):
            status = "OK"
        elif version == "unknown":
            status = "UNVERIFIED"
        else:
            status = "OUTDATED"
    except Exception:
        version = "error"
        status = "ERROR"

    return {
        "tool": tool_name,
        "installed": True,
        "version": version,
        "min_version": tool_cfg["min_version"],
        "status": status,
        "path": path,
    }


def check_dependencies(manifest: Dict) -> List[Dict]:
    results = []
    seen_binaries = set()
    for tool_name, cfg in manifest.get("tools", {}).items():
        for dep in cfg.get("dependencies", []):
            key = (dep, tool_name)
            if key in seen_binaries:
                continue
            seen_binaries.add(key)
            found = shutil.which(dep) is not None
            results.append({
                "type": "System Binary",
                "name": dep,
                "required_by": tool_name,
                "status": "OK" if found else "MISSING",
            })

    for pkg in manifest.get("python_dependencies", []):
        found = importlib.util.find_spec(pkg) is not None
        results.append({
            "type": "Python Package",
            "name": pkg,
            "required_by": "eSim Core",
            "status": "OK" if found else "MISSING",
        })
    return results
