# eSim Automated Tool Manager (FOSSEE Task 5)

A modular, zero-dependency Python CLI prototype for automating the installation, version verification, dependency auditing, path configuration, and updating of external EDA tools (`ngspice`, `kicad`, `ghdl`, `verilator`) for **eSim**.

## Implemented Screening Task Requirements
1. **Tool Installation Management:** Automatic OS detection (`Linux`, `Windows`, `Darwin`), package-manager integration (`apt-get`, `winget`, `choco`, `brew`), and semantic version verification.
2. **Update & Upgrade System:** Single-command upgrade support (`update <tool>` or `update all`) with `--dry-run` preview mode.
3. **Configuration Handling:** Automated binary path resolution and export to `esim_paths_config.json`.
4. **Dependency Checker:** Audits system executables and required Python packages (`PyQt5`, `matplotlib`, `numpy`).
5. **User Interface & Logging:** Intuitive CLI with persistent timestamped logs (`esim_tool_manager.log`) and a `logs` viewer subcommand.

## Prerequisites
- **Python 3.8+** (Uses only the Python standard library; no external `pip` packages required.)

## Quick Start & Execution Instructions
Open a terminal inside the repository root folder (`esim-automated-tool-manager/`) and run:

1. **Check installed EDA tools and version compatibility:**
   ```bash
   python3 -m src.cli status
   ```
2. **Check system and Python dependencies:**
   ```bash
   python3 -m src.cli check-deps
   ```
3. **Preview installation or upgrade commands safely (`--dry-run`):**
   ```bash
   python3 -m src.cli install ngspice --dry-run
   python3 -m src.cli update all --dry-run
   ```
4. **Install or update a tool:**
   ```bash
   python3 -m src.cli install ngspice
   python3 -m src.cli update ngspice
   ```
5. **Generate resolved tool path configuration for eSim:**
   ```bash
   python3 -m src.cli configure
   ```
6. **View recent action logs:**
   ```bash
   python3 -m src.cli logs
   ```
7. **Run unit tests:**
   ```bash
   python3 -m unittest discover -s tests
   ```

## Repository Structure
```text
esim-automated-tool-manager/
├── README.md                  # Setup, execution instructions & overview
├── DESIGN_DOCUMENT.md         # System architecture, modules & workflows
├── Design_Document_Task5.pdf  # Printable PDF version for email attachment
├── config/
│   └── tools_manifest.json    # Declarative tool versions & OS commands
├── src/
│   ├── __init__.py
│   ├── cli.py                 # CLI entry point & subcommands
│   ├── detector.py            # OS, version & dependency detection
│   ├── installer.py           # Cross-platform install, update & path config
│   └── logger.py              # File & console logging
└── tests/
    └── test_detector.py       # Unit tests for version comparison logic
```
