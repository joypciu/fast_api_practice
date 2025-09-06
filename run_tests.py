#!/usr/bin/env python3
"""
Test Runner Script
Run different types of tests with various options
"""

import subprocess
import sys
import argparse


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🚀 Running: {description}")
    print(f"📝 Command: {' '.join(command)}")
    print("-" * 50)

    try:
        result = subprocess.run(command, check=True)
        print(f"✅ {description} completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed with exit code {e.returncode}")
        return False
    except FileNotFoundError:
        print(f"❌ Command not found: {command[0]}")
        print("💡 Make sure all dependencies are installed")
        return False


def main():
    parser = argparse.ArgumentParser(description="Run tests for Blog API")
    parser.add_argument(
        "test_type",
        choices=["all", "unit", "integration", "api", "e2e", "coverage"],
        help="Type of tests to run"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output"
    )
    parser.add_argument(
        "--fail-fast", "-x",
        action="store_true",
        help="Stop on first failure"
    )

    args = parser.parse_args()

    # Base pytest command
    base_cmd = [sys.executable, "-m", "pytest"]

    if args.verbose:
        base_cmd.append("-v")

    if args.fail_fast:
        base_cmd.append("-x")

    # Test type specific commands
    if args.test_type == "all":
        print("🧪 Running ALL tests...")
        cmd = base_cmd + ["tests/"]
        run_command(cmd, "All Tests")

    elif args.test_type == "unit":
        print("🔬 Running UNIT tests...")
        cmd = base_cmd + ["tests/test_models.py", "-m", "unit"]
        run_command(cmd, "Unit Tests")

    elif args.test_type == "integration":
        print("🔗 Running INTEGRATION tests...")
        cmd = base_cmd + ["tests/test_database.py", "-m", "integration"]
        run_command(cmd, "Integration Tests")

    elif args.test_type == "api":
        print("🌐 Running API tests...")
        cmd = base_cmd + ["tests/test_api.py", "-m", "api"]
        run_command(cmd, "API Tests")

    elif args.test_type == "e2e":
        print("🔗 Running API Integration tests...")
        cmd = base_cmd + ["tests/test_e2e.py", "-m", "e2e"]
        run_command(cmd, "API Integration Tests")

    elif args.test_type == "coverage":
        print("📊 Running tests with COVERAGE...")
        cmd = base_cmd + [
            "tests/",
            "--cov=.",
            "--cov-report=html",
            "--cov-report=term-missing"
        ]
        success = run_command(cmd, "Tests with Coverage")

        if success:
            print("\n📈 Coverage report generated!")
            print("🌐 Open htmlcov/index.html in your browser to view detailed coverage")

    print("\n" + "="*50)
    print("🎯 Test Runner Complete!")
    print("💡 Tip: Use --help to see all options")
    print("="*50)


if __name__ == "__main__":
    main()