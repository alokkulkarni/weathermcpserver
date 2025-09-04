#!/usr/bin/env python3
"""
Master Test Runner for E-commerce Platform
Comprehensive test execution framework for all test types

This script orchestrates the execution of all test suites:
- Functional Tests (run_functional_tests.py)
- Integration Tests (run_integration_tests.py)
- Security Tests (run_security_tests.py)
- Performance Tests (run_performance_tests.py)
- UI Tests (run_ui_tests.py)
- Exploratory Tests (run_exploratory_tests.py)
- BDD Tests (run_bdd_tests.py)
"""

import os
import sys
import json
import time
import subprocess
import logging
import traceback
from datetime import datetime
from typing import Dict, List, Any, Optional

# Import test configuration
from test_config import config, test_data_loader, setup_test_logging

# Setup logging
logger = setup_test_logging()

class ComprehensiveTestRunner:
    """
    Master test execution framework that runs all test types
    """
    
    def __init__(self):
        self.test_suites = [
            ("functional", "run_functional_tests.py", "Functional Tests"),
            ("integration", "run_integration_tests.py", "Integration Tests"),
            ("security", "run_security_tests.py", "Security Tests"),
            ("performance", "run_performance_tests.py", "Performance Tests"),
            ("ui", "run_ui_tests.py", "UI Tests"),
            ("exploratory", "run_exploratory_tests.py", "Exploratory Tests"),
            ("bdd", "run_bdd_tests.py", "BDD Tests")
        ]
        self.results = {}
        self.start_time = None
        self.end_time = None
        
    def run_all_test_suites(self, selected_suites=None):
        """Execute all test type groups and generate comprehensive report"""
        
        self.start_time = time.time()
        
        print("🚀 Starting Comprehensive E-commerce Platform Test Execution")
        print("=" * 80)
        print(f"⏰ Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🏗️  Test Environment: {config.api_url}")
        print(f"📊 Test Data Directory: {config.test_data_dir}")
        
        # Load test case counts for reporting
        test_data = test_data_loader.load_all_test_cases()
        total_test_cases = sum(len(cases) for cases in test_data.values())
        
        print(f"📋 Total Test Cases Available: {total_test_cases}")
        for test_type, cases in test_data.items():
            if cases:
                print(f"   • {test_type.title()}: {len(cases)} test cases")
        
        print("\n" + "=" * 80)
        
        # Determine which test suites to run
        suites_to_run = selected_suites if selected_suites else self.test_groups.keys()
        
        for test_type in suites_to_run:
            if test_type in self.test_groups:
                script_name = self.test_groups[test_type]
                print(f"\n🧪 Executing {test_type.upper()} Tests...")
                self.results[test_type] = self.execute_test_group_with_verbose_output(script_name, test_type)
            else:
                print(f"⚠️  Unknown test type: {test_type}")
        
        self.end_time = time.time()
        self.generate_comprehensive_report()
        self.generate_junit_report()
        return self.results
    
    def execute_test_group_with_verbose_output(self, script_name, test_type):
        """Execute test group with comprehensive verbose output"""
        
        print(f"\n🧪 EXECUTING {test_type.upper()} TESTS")
        print("=" * 80)
        print(f"📋 Script: {script_name}")
        print(f"⏰ Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        start_time = time.time()
        
        # Check if script exists
        if not os.path.exists(script_name):
            print(f"❌ Script not found: {script_name}")
            return {
                "status": "ERROR",
                "return_code": -2,
                "error": f"Script not found: {script_name}",
                "execution_time": 0
            }
        
        try:
            # Execute with verbose pytest options
            result = subprocess.run([
                sys.executable, script_name
            ], capture_output=True, text=True, timeout=1800)  # 30 minute timeout
            
            execution_time = time.time() - start_time
            
            # Detailed result logging
            print(f"⏱️  Execution time: {execution_time:.2f} seconds")
            print(f"🔄 Return code: {result.returncode}")
            
            if result.stdout:
                print(f"\n📤 STDOUT OUTPUT:")
                print("-" * 40)
                # Show last 50 lines of stdout to avoid overwhelming output
                stdout_lines = result.stdout.split('\n')
                display_lines = stdout_lines[-50:] if len(stdout_lines) > 50 else stdout_lines
                print('\n'.join(display_lines))
            
            if result.stderr:
                print(f"\n📥 STDERR OUTPUT:")
                print("-" * 40)
                # Show first 20 lines of stderr for error analysis
                stderr_lines = result.stderr.split('\n')[:20]
                print('\n'.join(stderr_lines))
                if len(result.stderr.split('\n')) > 20:
                    print("... (stderr truncated)")
            
            # Status summary
            if result.returncode == 0:
                print(f"✅ {test_type.upper()} TESTS - PASSED")
            else:
                print(f"❌ {test_type.upper()} TESTS - FAILED")
                print(f"💥 Failure analysis:")
                
                # Parse failure details from stdout
                if "FAILURES" in result.stdout or "FAILED" in result.stdout:
                    self.analyze_test_failures(result.stdout, test_type)
            
            return {
                "status": "PASSED" if result.returncode == 0 else "FAILED",
                "return_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "execution_time": execution_time,
                "start_time": start_time,
                "end_time": time.time()
            }
            
        except subprocess.TimeoutExpired:
            print(f"⏰ TIMEOUT - {test_type.upper()} tests exceeded 30 minutes")
            return {
                "status": "TIMEOUT",
                "return_code": -1,
                "error": "Test execution exceeded 30 minutes",
                "execution_time": 1800
            }
        
        except Exception as e:
            print(f"💥 EXECUTION ERROR: {str(e)}")
            return {
                "status": "ERROR",
                "return_code": -2,
                "error": str(e),
                "execution_time": time.time() - start_time
            }
    
    def analyze_test_failures(self, test_output, test_type):
        """Analyze and report specific test failures"""
        
        lines = test_output.split('\n')
        failures_section = False
        failure_details = []
        
        for line in lines:
            if "FAILURES" in line:
                failures_section = True
                continue
            elif failures_section and line.startswith("="):
                break
            elif failures_section and line.strip():
                failure_details.append(line)
        
        if failure_details:
            print(f"🔍 Specific {test_type} failures:")
            for detail in failure_details[:10]:  # Show first 10 failure lines
                if "FAILED" in detail or "AssertionError" in detail:
                    print(f"   • {detail.strip()}")
        
        # Extract failed test names
        failed_tests = []
        for line in lines:
            if "FAILED" in line and "::" in line:
                test_name = line.split("::")[1].split()[0] if "::" in line else "unknown"
                failed_tests.append(test_name)
        
        if failed_tests:
            print(f"📋 Failed test methods: {', '.join(failed_tests[:5])}")
            if len(failed_tests) > 5:
                print(f"   ... and {len(failed_tests) - 5} more")
    
    def generate_comprehensive_report(self):
        """Generate detailed test execution report"""
        
        total_execution_time = self.end_time - self.start_time if self.end_time and self.start_time else 0
        
        print("\n" + "=" * 80)
        print("📊 COMPREHENSIVE TEST EXECUTION SUMMARY")
        print("=" * 80)
        print(f"⏰ Total Execution Time: {total_execution_time:.2f} seconds ({total_execution_time/60:.1f} minutes)")
        print(f"🏁 Completion Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Calculate overall statistics
        total_suites = len(self.results)
        passed_suites = sum(1 for r in self.results.values() if r.get("status") == "PASSED")
        failed_suites = sum(1 for r in self.results.values() if r.get("status") == "FAILED")
        timeout_suites = sum(1 for r in self.results.values() if r.get("status") == "TIMEOUT")
        error_suites = sum(1 for r in self.results.values() if r.get("status") == "ERROR")
        
        print(f"\n📈 OVERALL STATISTICS:")
        print(f"   Total Test Suites: {total_suites}")
        print(f"   ✅ Passed: {passed_suites}")
        print(f"   ❌ Failed: {failed_suites}")
        print(f"   ⏰ Timeout: {timeout_suites}")
        print(f"   💥 Error: {error_suites}")
        
        if total_suites > 0:
            success_rate = (passed_suites / total_suites) * 100
            print(f"   📊 Overall Success Rate: {success_rate:.1f}%")
        
        # Detailed results by test type
        print(f"\n📋 DETAILED RESULTS BY TEST TYPE:")
        print("-" * 60)
        
        for test_type, result in self.results.items():
            status = result.get("status", "UNKNOWN")
            execution_time = result.get("execution_time", 0)
            
            status_icon = {
                "PASSED": "✅",
                "FAILED": "❌", 
                "TIMEOUT": "⏰",
                "ERROR": "💥"
            }.get(status, "❓")
            
            print(f"   {status_icon} {test_type.title():15} | {status:8} | {execution_time:6.1f}s")
            
            # Show error details for failed tests
            if status in ["FAILED", "ERROR", "TIMEOUT"]:
                error_msg = result.get("error", "")
                if error_msg:
                    print(f"      ↳ {error_msg[:80]}...")
        
        # Performance analysis
        print(f"\n⚡ PERFORMANCE ANALYSIS:")
        if self.results:
            slowest_suite = max(self.results.items(), key=lambda x: x[1].get("execution_time", 0))
            fastest_suite = min(self.results.items(), key=lambda x: x[1].get("execution_time", 0))
            
            print(f"   🐌 Slowest: {slowest_suite[0]} ({slowest_suite[1].get('execution_time', 0):.1f}s)")
            print(f"   🚀 Fastest: {fastest_suite[0]} ({fastest_suite[1].get('execution_time', 0):.1f}s)")
        
        # Failure analysis and recommendations
        if failed_suites > 0 or error_suites > 0 or timeout_suites > 0:
            print(f"\n💡 FAILURE ANALYSIS & RECOMMENDATIONS:")
            
            if timeout_suites > 0:
                print(f"   ⏰ {timeout_suites} suite(s) timed out - Consider increasing timeout or optimizing tests")
            
            if error_suites > 0:
                print(f"   💥 {error_suites} suite(s) had execution errors - Check script paths and dependencies")
            
            if failed_suites > 0:
                print(f"   ❌ {failed_suites} suite(s) failed - Review individual test failures")
                print(f"      • Check API server availability and configuration")
                print(f"      • Verify test data and environment setup")
                print(f"      • Review application logs for system issues")
        
        # Environment information
        print(f"\n🌍 TEST ENVIRONMENT INFORMATION:")
        print(f"   API Base URL: {config.api_url}")
        print(f"   Web Base URL: {config.web_url}")
        print(f"   Test Timeout: {config.test_timeout}s")
        print(f"   Headless Browser: {config.headless_browser}")
        print(f"   Test Data Directory: {config.test_data_dir}")
        
        # Generate recommendations based on results
        self.generate_recommendations()
        
        print("\n📋 For detailed logs, check test_execution_*.log files")
        print("📊 For JUnit reports, check *_test_results_*.xml files")
    
    def generate_recommendations(self):
        """Generate actionable recommendations based on test results"""
        
        print(f"\n🎯 ACTIONABLE RECOMMENDATIONS:")
        
        # Check for patterns in failures
        connection_errors = sum(1 for r in self.results.values() 
                              if "ConnectionError" in str(r.get("stderr", "")) or 
                                 "API server not available" in str(r.get("stdout", "")))
        
        if connection_errors > 0:
            print(f"   🔌 {connection_errors} suite(s) had connection issues:")
            print(f"      • Start the API server: Ensure the backend is running on {config.api_url}")
            print(f"      • Check network connectivity and firewall settings")
            print(f"      • Verify API server health endpoints")
        
        # Check test environment setup
        passed_count = sum(1 for r in self.results.values() if r.get("status") == "PASSED")
        if passed_count == 0:
            print(f"   ⚠️  No test suites passed - Environment setup required:")
            print(f"      • Install dependencies: pip install -r requirements.txt")
            print(f"      • Configure environment variables (API_BASE_URL, etc.)")
            print(f"      • Set up test database and API server")
        elif passed_count < len(self.results) / 2:
            print(f"   📈 Improve test reliability:")
            print(f"      • Review failed test configurations")
            print(f"      • Update test data and expectations")
            print(f"      • Consider parallel test execution")
        
        # Security-specific recommendations
        if "security" in self.results:
            security_result = self.results["security"]
            if security_result.get("status") == "FAILED":
                print(f"   🔐 Security tests failed - Critical action required:")
                print(f"      • Review security vulnerability findings")
                print(f"      • Implement recommended security measures")
                print(f"      • Schedule security audit and penetration testing")
    
    def generate_junit_report(self):
        """Generate JUnit XML report for CI/CD integration"""
        
        try:
            junit_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<testsuites name="E-commerce Platform Test Suite" 
            tests="{len(self.results)}" 
            failures="{sum(1 for r in self.results.values() if r.get('status') == 'FAILED')}"
            errors="{sum(1 for r in self.results.values() if r.get('status') in ['ERROR', 'TIMEOUT'])}"
            time="{self.end_time - self.start_time if self.end_time and self.start_time else 0:.2f}">
"""
            
            for test_type, result in self.results.items():
                status = result.get("status", "UNKNOWN")
                execution_time = result.get("execution_time", 0)
                
                junit_content += f"""
    <testsuite name="{test_type}_tests" tests="1" time="{execution_time:.2f}">
        <testcase name="{test_type}_suite" classname="TestSuite" time="{execution_time:.2f}">
"""
                
                if status == "FAILED":
                    error_msg = result.get("stderr", "Test suite failed")[:500]
                    junit_content += f"""            <failure message="Test suite failed">{error_msg}</failure>
"""
                elif status in ["ERROR", "TIMEOUT"]:
                    error_msg = result.get("error", "Test suite error")[:500]
                    junit_content += f"""            <error message="Test suite error">{error_msg}</error>
"""
                
                junit_content += """        </testcase>
    </testsuite>"""
            
            junit_content += """
</testsuites>"""
            
            # Write JUnit report
            with open("comprehensive_test_results.xml", "w") as f:
                f.write(junit_content)
                
            print(f"📊 JUnit report generated: comprehensive_test_results.xml")
            
        except Exception as e:
            print(f"⚠️  Failed to generate JUnit report: {str(e)}")
    
    def run_specific_test_types(self, test_types: List[str]):
        """Run only specific test types"""
        return self.run_all_test_suites(selected_suites=test_types)
    
    def get_test_summary(self):
        """Get a summary of available test types and their status"""
        
        test_data = test_data_loader.load_all_test_cases()
        
        summary = {
            "available_test_types": list(self.test_groups.keys()),
            "test_case_counts": {test_type: len(cases) for test_type, cases in test_data.items()},
            "total_test_cases": sum(len(cases) for cases in test_data.values()),
            "scripts_available": {
                test_type: os.path.exists(script) 
                for test_type, script in self.test_groups.items()
            }
        }
        
        return summary

def main():
    """Main entry point for test execution"""
    
    runner = ComprehensiveTestRunner()
    
    if len(sys.argv) > 1:
        # Run specific test types
        requested_types = sys.argv[1:]
        
        # Validate requested types
        valid_types = []
        invalid_types = []
        
        for test_type in requested_types:
            if test_type in runner.test_groups:
                valid_types.append(test_type)
            else:
                invalid_types.append(test_type)
        
        if invalid_types:
            print(f"❌ Invalid test types: {', '.join(invalid_types)}")
            print(f"✅ Available test types: {', '.join(runner.test_groups.keys())}")
            return 1
        
        print(f"🎯 Running selected test types: {', '.join(valid_types)}")
        results = runner.run_specific_test_types(valid_types)
    else:
        # Run all test suites
        print("🚀 Running comprehensive test suite (all test types)")
        results = runner.run_all_test_suites()
    
    # Return appropriate exit code
    failed_tests = sum(1 for r in results.values() if r.get("status") != "PASSED")
    return 1 if failed_tests > 0 else 0

if __name__ == "__main__":
    exit_code = main()
