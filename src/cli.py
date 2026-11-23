import argparse
import json
from pathlib import Path
from src.detector import check_dependencies, check_tool_status, get_os_name
from src.installer import generate_esim_config, run_tool_action
from src.logger import LOG_FILE, get_logger

logger = get_logger()
DEFAULT_MANIFEST = Path(__file__).resolve().parent.parent / "config" / "tools_manifest.json"
DEFAULT_CONFIG_OUT = Path("esim_paths_config.json")


def load_manifest(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def cmd_status(manifest: dict) -> None:
    print(f"\nDetected OS: {get_os_name()} | Target eSim Version: {manifest['esim_version']}")
    print("-" * 78)
    print(f"{'TOOL':<12} {'STATUS':<14} {'INSTALLED':<12} {'REQUIRED':<12} {'PATH'}")
    print("-" * 78)
    for tool_name, cfg in manifest["tools"].items():
        info = check_tool_status(tool_name, cfg)
        print(
            f"{info['tool']:<12} {info['status']:<14} "
            f"{str(info['version']):<12} >={info['min_version']:<10} {info['path'] or '-'}"
        )
    print("-" * 78)


def cmd_check_deps(manifest: dict) -> None:
    deps = check_dependencies(manifest)
    print("\nDependency Check Report")
    print("-" * 68)
    print(f"{'TYPE':<16} {'NAME':<16} {'REQUIRED BY':<16} {'STATUS'}")
    print("-" * 68)
    for d in deps:
        print(f"{d['type']:<16} {d['name']:<16} {d['required_by']:<16} {d['status']}")
    print("-" * 68)


def cmd_logs(lines: int) -> None:
    if not LOG_FILE.exists():
        print("No log file found yet.")
        return
    content = LOG_FILE.read_text(encoding="utf-8").splitlines()
    print(f"\nShowing last {min(lines, len(content))} log entries from {LOG_FILE}:")
    print("-" * 78)
    for line in content[-lines:]:
        print(line)
    print("-" * 78)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="esim-tool-manager",
        description="Automated Tool Manager for eSim external EDA tools and dependencies.",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
        help="Path to tools_manifest.json",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("status", help="Show installed tools and version compatibility")
    subparsers.add_parser("check-deps", help="Verify system and Python dependencies")

    install_p = subparsers.add_parser("install", help="Install a tool or all tools")
    install_p.add_argument("target", help="Tool name (e.g., ngspice, kicad, ghdl, verilator) or 'all'")
    install_p.add_argument("--dry-run", action="store_true", help="Simulate command without executing")

    update_p = subparsers.add_parser("update", help="Update a tool or all tools")
    update_p.add_argument("target", help="Tool name or 'all'")
    update_p.add_argument("--dry-run", action="store_true", help="Simulate command without executing")

    cfg_p = subparsers.add_parser("configure", help="Export resolved tool paths for eSim")
    cfg_p.add_argument("--output", type=Path, default=DEFAULT_CONFIG_OUT, help="Output JSON config path")

    log_p = subparsers.add_parser("logs", help="View recent action logs")
    log_p.add_argument("--lines", type=int, default=20, help="Number of recent log lines to display")

    args = parser.parse_args()
    manifest = load_manifest(args.manifest)

    if args.command == "status":
        logger.info("Running tool status check.")
        cmd_status(manifest)
    elif args.command == "check-deps":
        logger.info("Running dependency check.")
        cmd_check_deps(manifest)
    elif args.command in ("install", "update"):
        targets = list(manifest["tools"].keys()) if args.target == "all" else [args.target]
        for t in targets:
            if t not in manifest["tools"]:
                logger.error(f"Unknown tool '{t}'. Available: {', '.join(manifest['tools'].keys())}")
                continue
            run_tool_action(t, manifest["tools"][t], action=args.command, dry_run=args.dry_run)
    elif args.command == "configure":
        generate_esim_config(manifest, args.output)
    elif args.command == "logs":
        cmd_logs(args.lines)


if __name__ == "__main__":
    main()
