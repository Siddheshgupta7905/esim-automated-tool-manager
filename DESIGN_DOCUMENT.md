# Design Document: eSim Automated Tool Manager

## 1. Problem Statement & Objectives
eSim is an open-source Electronic Design Automation (EDA) suite that integrates external tools such as **Ngspice**, **KiCad**, **GHDL**, and **Verilator** alongside Python GUI and plotting libraries. Manual installation and upgrades across Linux, Windows, and macOS frequently result in broken binary paths and version incompatibilities.

The **eSim Automated Tool Manager** automates:
1. **Tool Installation & Version Control:** Cross-platform installation and semantic version verification.
2. **Update & Upgrade Management:** Automated upgrades via native OS package managers (`apt-get`, `winget`, `choco`, `brew`).
3. **Configuration & Path Handling:** Exporting resolved executable paths to a structured configuration file (`esim_paths_config.json`) consumable by eSim.
4. **Dependency Auditing:** Verifying system binaries and required Python libraries (`PyQt5`, `matplotlib`, `numpy`).
5. **CLI User Interface & Action Logging:** Clean subcommands with `--dry-run` simulation and timestamped file logging (`esim_tool_manager.log`).

## 2. System Architecture
```text
+-------------------------------------------------------------------+
|                        CLI Interface (src/cli.py)                 |
|    Commands: status | check-deps | install | update | configure   |
+---------------------------------+---------------------------------+
                                  |
         +------------------------+------------------------+
         v                        v                        v
+-----------------+     +-------------------+     +-----------------+
| Manifest Loader |     |  Tool & Dep       |     |  Cross-Platform |
| (config/tools_  |     |  Detector         |     |  Installer &    |
|  manifest.json) |     |  (src/detector.py)|     |  Configurator   |
+-----------------+     +-------------------+     | (src/installer) |
                                  |               +-----------------+
                                  |                        |
                                  +-----------+------------+
                                              v
                                   +---------------------+
                                   | Structured Logger   |
                                   | (src/logger.py ->   |
                                   |  esim_tool_manager  |
                                   |  .log)              |
                                   +---------------------+
```

## 3. Module Breakdown
- **`config/tools_manifest.json`:** Declarative registry storing tool descriptions, minimum supported versions, version-extraction regex patterns, OS-specific package manager commands, and core Python dependencies. Decoupling metadata from code allows new EDA tools to be added without changing Python logic.
- **`src/detector.py`:** Detects host OS (`platform.system()`), locates executables via `shutil.which()`, invokes `--version` subprocesses with timeout protection, parses semantic version tuples, and checks Python modules via `importlib.util.find_spec()`.
- **`src/installer.py`:** Resolves OS-specific install/upgrade commands, supports `--dry-run` execution previews, captures stdout/stderr, and generates `esim_paths_config.json` mapping each tool to its resolved binary path.
- **`src/logger.py`:** Provides dual-handler logging—concise status updates to stdout and full timestamped audit records (`DEBUG`/`INFO`/`ERROR`) to `esim_tool_manager.log`.
- **`src/cli.py`:** `argparse`-based command dispatcher offering `status`, `check-deps`, `install`, `update`, `configure`, and `logs`.

## 4. Workflow & Error Handling
1. **Detection Workflow:** `status` reads `tools_manifest.json`, checks PATH presence, parses version strings, and flags each tool as `OK`, `OUTDATED`, `MISSING`, or `UNVERIFIED`.
2. **Safe Execution:** `install` and `update` verify that the underlying package manager exists before invoking subprocesses and log non-zero exit codes cleanly without crashing.
3. **Extensibility:** Designed using only the Python 3 standard library so `detector.py` and `installer.py` can be imported directly into eSim's PyQt5 desktop application in future releases.
