import os
import sys
import importlib
import pkgutil
import argparse
import logging

# Import our new reporting engine
from core.reporter import ReportEngine

# Set up standard logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def load_and_run_module(package_name):
    """Dynamically loads and executes controls for a specific suite."""
    results = []
    try:
        package = importlib.import_module(package_name)
    except ModuleNotFoundError:
        logger.warning(f"Suite directory '{package_name}' not found. Skipping.")
        return results

    # Iterate through all files in the target directory
    for _, module_name, _ in pkgutil.iter_modules(package.__path__):
        full_module_name = f"{package_name}.{module_name}"
        try:
            module = importlib.import_module(full_module_name)
            if hasattr(module, 'run_check'):
                logger.debug(f"Executing: {full_module_name}")
                result = module.run_check()
                results.append(result)
        except Exception as e:
            logger.error(f"Failed to execute {full_module_name}: {e}")
            results.append({"Module": module_name, "Status": "ERROR", "Details": str(e)})
            
    return results

def main():
    # 1. Setup Command Line Arguments
    parser = argparse.ArgumentParser(description="Docker CIS Benchmark Compliance Scanner")
    parser.add_argument('--suite', choices=['host', 'daemon', 'socket', 'container', 'all'], 
                        default='all', help="Specific suite of checks to run")
    parser.add_argument('--format', choices=['json', 'table'], 
                        default='table', help="Output format (default: table)")
    parser.add_argument('--output', type=str, help="File path to save the report")
    parser.add_argument('--debug', action='store_true', help="Enable verbose debug logging")
    
    args = parser.parse_args()

    if args.debug:
        logger.setLevel(logging.DEBUG)

    # 2. Enforce Privileges
    if hasattr(os, 'geteuid') and os.geteuid() != 0:
        logger.error("This compliance tool must be run as root (sudo). Exiting.")
        sys.exit(1)

    logger.info("Starting Docker CIS Compliance Scan...")
    report = {}

    # 3. Execute Selected Suites
    if args.suite in ['host', 'all']:
        logger.info("Scanning Host Configuration...")
        report["Host_Configuration"] = load_and_run_module("core.host")

    if args.suite in ['daemon', 'all']:
        logger.info("Scanning Daemon Configuration...")
        report["Daemon_Configuration"] = load_and_run_module("core.daemon")

    if args.suite in ['socket', 'all']:
        logger.info("Scanning Socket Configuration...")
        report["Socket_Configuration"] = load_and_run_module("core.socket")

    if args.suite in ['container', 'all']:
        logger.info("Scanning Container Runtime...")
        report["Container_Runtime"] = load_and_run_module("core.container")

    # 4. Generate Output
    logger.info("Scan complete. Generating report...")
    engine = ReportEngine(format_type=args.format, output_file=args.output)
    engine.generate(report)

if __name__ == "__main__":
    main()