# Comprehensive Test Case Generation Instructions

## 🚨 **CRITICAL MCP CODE GENERATION RULES** 🚨

**MANDATORY FOR ALL MCP-GENERATED CODE**: These prevention guidelines MUST be followed to prevent syntax errors in generated Python files.

### **PRIMARY RULE**: NO LITERAL ESCAPE SEQUENCES
- **NEVER** generate literal `\n` characters in Python code
- **NEVER** generate literal `\t` characters in Python code  
- **NEVER** generate literal `\"` characters in Python code
- **ALWAYS** use actual newlines, tabs, and quotes instead

### **VALIDATION REQUIREMENT**
Every generated Python file MUST pass syntax validation:
```python
import ast
ast.parse(generated_code)  # Must not raise SyntaxError
```

### **MCP GENERATION SAFETY CHECKLIST**
Before delivering any Python code via MCP:
- ✅ All multi-line strings use triple quotes `"""`
- ✅ All newlines are actual line breaks, not `\n`
- ✅ All print statements use separate calls or triple quotes
- ✅ Syntax validated with `ast.parse()`
- ✅ No literal escape sequences anywhere in the code

---

## Overview
This document provides detailed instructions for generating production-ready, executable test cases and test scripts from JIRA stories and epics. These instructions must be followed to ensure the generated test framework is immediately exec## MANDATORY COMPREHENSIVE TEST COVERAGE REQUIREMENTS

### 1. COMPLETE ACCEPTANCE CRITERIA COVERAGE
- **CRITICAL**: Generate test cases for EVERY SINGLE acceptance criteria in the JIRA data
- **Scenario-Based Coverage**: Generate test cases based on actual scenarios needed for each AC:
  - **Positive test cases**: Valid inputs and expected behavior (minimum 1 per AC)
  - **Negative test cases**: Invalid inputs, edge cases, error conditions (minimum 1 per AC)  
  - **Boundary test cases**: Test limits, thresholds, maximum/minimum values (as applicable)
  - **Integration test cases**: Test AC interaction with other components (as applicable)
  - **Security test cases**: Test AC for security vulnerabilities (as applicable)
- **Dynamic Count**: Total test cases = sum of all scenario-based test cases (not arbitrary multiplication)
- **Coverage tracking**: Maintain traceability matrix showing AC-to-test-case mapping

### 2. TEST SCENARIO ANALYSIS PER ACCEPTANCE CRITERIA
For each acceptance criteria, analyze and generate test cases for:

#### A. Functional Scenarios
- **Happy Path**: Normal user flow with valid inputs
- **Alternative Paths**: Different valid ways to achieve the same outcome
- **Error Handling**: Invalid inputs, missing data, malformed requests
- **Boundary Conditions**: Min/max values, empty fields, character limits
- **State Transitions**: Different system states and valid transitions

#### B. Integration Scenarios (where applicable)
- **API Integration**: External service calls, data exchange
- **Database Integration**: Data persistence, retrieval, updates
- **UI Integration**: Frontend-backend interaction
- **Third-party Integration**: Payment gateways, email services, etc.

#### C. Security Scenarios (where applicable)
- **Authentication**: Login, logout, session management
- **Authorization**: Access control, permissions, role-based access
- **Input Validation**: SQL injection, XSS, CSRF prevention
- **Data Protection**: Encryption, sensitive data handling

#### D. Performance Scenarios (where applicable)
- **Load Testing**: Multiple concurrent users
- **Response Time**: API response within acceptable limits
- **Resource Usage**: Memory, CPU, database query optimization
- **Scalability**: System behavior under increasing load
### 3. TEST TYPE GROUPINGS (MANDATORY)
Generate separate test scripts and classes for each test type:

#### A. Functional Tests
- Basic functionality validation
- Positive and negative test scenarios  
- Input validation and boundary testing
- Business logic verification
- User workflow testing

#### B. Integration Tests
- API integration testing
- Database integration
- Third-party service integration
- Cross-component communication
- End-to-end workflows

#### C. Security Tests
- Authentication and authorization
- Input sanitization and XSS prevention
- SQL injection prevention
- Rate limiting and brute force protection
- Data encryption validation
- Session management security

#### D. Performance Tests
- Load testing scenarios
- Response time validation
- Concurrent user handling
- Database query performance
- Resource utilization testing

#### E. UI/UX Tests
- User interface validation
- Cross-browser compatibility
- Mobile responsiveness
- Accessibility compliance
- Usability testing

#### F. Exploratory Tests
- Edge case scenarios
- Usability testing
- Error handling validation
- Unexpected user behavior
- System recovery testing

#### G. BDD Tests
- Given-When-Then scenarios
- User journey testing
- Acceptance testing from business perspective
- Stakeholder-readable test scenarios
- Given-When-Then scenarios
- User journey testing
- Acceptance testing from business perspective

### 4. FILE STRUCTURE REQUIREMENTS
Generate the following files based on actual test case count (not arbitrary numbers):

#### Test Case Files (Per Grouping):
- `comprehensive_test_cases_all.json` - ALL test cases in one file
- `functional_test_cases.json` - Functional tests only
- `integration_test_cases.json` - Integration tests only  
- `security_test_cases.json` - Security tests only
- `performance_test_cases.json` - Performance tests only
- `ui_test_cases.json` - UI/UX tests only
- `exploratory_test_cases.json` - Exploratory tests only
- `bdd_test_cases.json` - BDD tests only

#### Test Script Files (Per Grouping):
- `run_functional_tests.py` - Execute functional tests
- `run_integration_tests.py` - Execute integration tests
- `run_security_tests.py` - Execute security tests
- `run_performance_tests.py` - Execute performance tests
- `run_ui_tests.py` - Execute UI tests
- `run_exploratory_tests.py` - Execute exploratory tests
- `run_bdd_tests.py` - Execute BDD tests
- `run_all_tests.py` - Master execution script

#### Documentation Files (Per Grouping):
- `test_execution_report.md` - Comprehensive test report
- `test_coverage_matrix.csv` - AC to test case mapping
- `test_suite_documentation.md` - Complete test suite docs
- `functional_test_documentation.md` - Functional tests documentation
- `integration_test_documentation.md` - Integration tests documentation
- `security_test_documentation.md` - Security tests documentation
- `performance_test_documentation.md` - Performance tests documentation
- `ui_test_documentation.md` - UI/UX tests documentation
- `exploratory_test_documentation.md` - Exploratory tests documentation
- `bdd_test_documentation.md` - BDD tests documentation

#### MANDATORY: Per-Grouping Export Requirements
**CRITICAL**: For each test type grouping, BOTH test case JSON export AND documentation must be created:

1. **Export test cases per grouping** using MCP database export tool:
   ```
   mcp_database_export_test_data_to_file(
       test_data=functional_test_cases, 
       export_format="json", 
       file_path="functional_test_cases.json"
   )
   ```

2. **Create documentation per grouping** covering all stories in that test type:
   - Test case count and coverage for that grouping
   - Execution instructions specific to that test type
   - Expected outcomes and validation criteria
   - Troubleshooting guide for that test type
   - Story-to-test mapping for that grouping

### 2. TEST SCRIPT VERBOSE OUTPUT AND LOGGING REQUIREMENTS

#### MANDATORY: Verbose Output Configuration
All test scripts MUST include comprehensive verbose output and logging:

```python
import logging
import sys
from datetime import datetime

# Configure comprehensive logging
def setup_verbose_logging():
    """Setup detailed logging for test execution with multiple levels"""
    
    # Create formatters for different log levels
    detailed_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s'
    )
    
    simple_formatter = logging.Formatter(
        '%(levelname)s: %(message)s'
    )
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    
    # Console handler for INFO and above
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    root_logger.addHandler(console_handler)
    
    # File handler for DEBUG and above
    log_filename = f"test_execution_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    file_handler = logging.FileHandler(log_filename)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(file_handler)
    
    return root_logger

# Test class logging setup
class VerboseTestBase:
    """Base class for all test classes with comprehensive logging"""
    
    @pytest.fixture(autouse=True)
    def setup_verbose_test_logging(self):
        """Setup verbose logging for each test method"""
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.DEBUG)
        
        # Log test start
        test_method = self._testMethodName if hasattr(self, '_testMethodName') else 'unknown'
        self.logger.info(f"🚀 STARTING TEST: {test_method}")
        self.logger.debug(f"Test class: {self.__class__.__name__}")
        self.logger.debug(f"Test configuration: {getattr(self, 'config', 'No config found')}")
        
        yield
        
        # Log test completion
        self.logger.info(f"✅ COMPLETED TEST: {test_method}")
```

#### MANDATORY: Detailed Failure Reporting
All test failures MUST include comprehensive failure analysis:

```python
def enhanced_assert_with_logging(condition, message, logger, test_context=None):
    """Enhanced assertion with detailed failure logging"""
    try:
        assert condition, message
        logger.debug(f"✅ Assertion passed: {message}")
    except AssertionError as e:
        # Detailed failure logging
        logger.error(f"❌ ASSERTION FAILED: {message}")
        logger.error(f"💥 Failure details: {str(e)}")
        
        if test_context:
            logger.error(f"🔍 Test context: {test_context}")
            
        # Log stack trace for debugging
        import traceback
        logger.debug(f"📚 Stack trace:\n{traceback.format_exc()}")
        
        # Re-raise with enhanced message
        raise AssertionError(f"{message}\nFailure context: {test_context}")

# Example usage in test methods
def test_user_registration_with_verbose_logging(self):
    """Test with comprehensive verbose logging and failure reporting"""
    
    self.logger.info("🧪 Testing user registration functionality")
    
    # Log test data
    test_data = {
        "email": self.faker.email(),
        "password": "SecurePass123!",
        "first_name": self.faker.first_name(),
        "last_name": self.faker.last_name()
    }
    self.logger.debug(f"📋 Test data prepared: {test_data}")
    
    try:
        # Log API call details
        api_url = f"{self.config.api_url}/auth/register"
        self.logger.info(f"🌐 Making API call to: {api_url}")
        self.logger.debug(f"📤 Request payload: {test_data}")
        
        # Make API call with timing
        start_time = time.time()
        response = requests.post(
            api_url,
            json=test_data,
            timeout=self.config.test_timeout
        )
        response_time = time.time() - start_time
        
        # Log response details
        self.logger.info(f"📥 Response received in {response_time:.2f}s")
        self.logger.debug(f"📊 Response status: {response.status_code}")
        self.logger.debug(f"📋 Response headers: {dict(response.headers)}")
        self.logger.debug(f"📄 Response body: {response.text}")
        
        # Enhanced assertions with context
        test_context = {
            "api_url": api_url,
            "test_data": test_data,
            "response_status": response.status_code,
            "response_time": response_time,
            "response_body": response.text[:500] + "..." if len(response.text) > 500 else response.text
        }
        
        enhanced_assert_with_logging(
            response.status_code == 201,
            f"Expected status code 201, got {response.status_code}",
            self.logger,
            test_context
        )
        
        # Validate response data
        response_data = response.json()
        enhanced_assert_with_logging(
            "user_id" in response_data,
            "Response should contain user_id field",
            self.logger,
            {**test_context, "response_data": response_data}
        )
        
        self.logger.info("✅ User registration test completed successfully")
        
    except requests.exceptions.ConnectionError as e:
        self.logger.warning(f"🔌 Connection error - API server not available: {str(e)}")
        pytest.skip("API server not available - expected in test environment")
        
    except requests.exceptions.Timeout as e:
        self.logger.error(f"⏰ Request timeout after {self.config.test_timeout}s: {str(e)}")
        pytest.fail(f"Request timed out - check API performance. Timeout: {self.config.test_timeout}s")
        
    except ValueError as e:
        self.logger.error(f"💥 JSON parsing error: {str(e)}")
        self.logger.error(f"📄 Raw response: {response.text}")
        pytest.fail(f"Invalid JSON response: {str(e)}")
        
    except Exception as e:
        self.logger.error(f"💥 Unexpected error: {str(e)}")
        self.logger.debug(f"📚 Full traceback:\n{traceback.format_exc()}")
        pytest.fail(f"Unexpected error in test: {str(e)}")
```

#### MANDATORY: Test Execution Verbose Output
All test execution scripts MUST include detailed progress reporting:

```python
def execute_test_group_with_verbose_output(self, script_name, test_type):
    """Execute test group with comprehensive verbose output"""
    
    print(f"\n🧪 EXECUTING {test_type.upper()} TESTS")
    print("=" * 80)
    print(f"📋 Script: {script_name}")
    print(f"⏰ Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    start_time = time.time()
    
    try:
        # Execute with verbose pytest options
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            script_name,
            "-v",               # Verbose output
            "--tb=long",        # Long traceback format
            "--durations=10",   # Show 10 slowest tests
            "--capture=no",     # Don't capture output
            "-s",               # Don't capture stdout
            "--show-capture=all", # Show captured output
            f"--junitxml=test_results_{test_type}.xml",  # JUnit XML output
            f"--html=test_report_{test_type}.html",      # HTML report
            "--self-contained-html"  # Self-contained HTML
        ], capture_output=True, text=True, timeout=1800)
        
        execution_time = time.time() - start_time
        
        # Detailed result logging
        print(f"⏱️  Execution time: {execution_time:.2f} seconds")
        print(f"🔄 Return code: {result.returncode}")
        
        if result.stdout:
            print(f"\n📤 STDOUT OUTPUT:")
            print("-" * 40)
            print(result.stdout)
        
        if result.stderr:
            print(f"\n📥 STDERR OUTPUT:")
            print("-" * 40)
            print(result.stderr)
        
        # Status summary
        if result.returncode == 0:
            print(f"✅ {test_type.upper()} TESTS - PASSED")
        else:
            print(f"❌ {test_type.upper()} TESTS - FAILED")
            print(f"💥 Failure analysis:")
            
            # Parse failure details from stderr
            if "FAILURES" in result.stdout:
                failures_section = result.stdout.split("FAILURES")[1] if "FAILURES" in result.stdout else ""
                print(f"🔍 Failure details:\n{failures_section[:1000]}...")
        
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
```

### 3. FALSE POSITIVE PREVENTION GUIDELINES

#### Do NOT Create Tests That:
- **Use fake/non-existent API endpoints** (e.g., `/api/fake-endpoint`)
- **Test against imaginary systems** not mentioned in the acceptance criteria
- **Create artificial failure scenarios** that don't reflect real business logic
- **Use generic assertions** that would pass regardless of actual functionality
- **Skip connection/availability** without legitimate technical reasons

#### DO Create Tests That:
- **Use realistic API endpoints** based on the acceptance criteria description
- **Test actual business scenarios** described in the user stories
- **Validate real error conditions** that users might encounter
- **Include proper setup and teardown** for integration tests
- **Use appropriate test data** that reflects actual use cases
- **Skip tests with clear reasons** (e.g., "requires mail server setup")

#### Example of Good vs Bad Test Cases:

**❌ BAD (False Positive):**
```python
def test_user_registration():
    # This always passes regardless of implementation
    response = {"status": "success"}
    assert response["status"] == "success"
```

**✅ GOOD (Realistic):**
```python
def test_user_registration():
    try:
        response = requests.post(
            f"{config.api_url}/auth/register",
            json=valid_user_data,
            timeout=30
        )
        assert response.status_code == 201
        assert "user_id" in response.json()
    except requests.exceptions.ConnectionError:
        pytest.skip("API server not available - expected in test environment")
```

### 4. MANDATORY FAILURE REASON REPORTING

#### Comprehensive Failure Analysis Requirements
All test failures MUST include detailed analysis of WHY the failure occurred:

```python
def analyze_test_failure(response, expected_result, test_context):
    """Analyze and report detailed failure reasons"""
    
    failure_analysis = {
        "timestamp": datetime.now().isoformat(),
        "test_context": test_context,
        "failure_category": None,
        "root_cause": None,
        "suggested_fixes": [],
        "debugging_info": {}
    }
    
    # Categorize failure type
    if hasattr(response, 'status_code'):
        if response.status_code == 404:
            failure_analysis["failure_category"] = "ENDPOINT_NOT_FOUND"
            failure_analysis["root_cause"] = f"API endpoint {test_context.get('api_url')} does not exist"
            failure_analysis["suggested_fixes"] = [
                "Verify API endpoint URL is correct",
                "Check if API server is running",
                "Confirm API route is properly configured"
            ]
        elif response.status_code == 500:
            failure_analysis["failure_category"] = "SERVER_ERROR"
            failure_analysis["root_cause"] = "Internal server error occurred"
            failure_analysis["suggested_fixes"] = [
                "Check server logs for error details",
                "Verify database connectivity",
                "Check for application configuration issues"
            ]
        elif response.status_code == 401:
            failure_analysis["failure_category"] = "AUTHENTICATION_ERROR"
            failure_analysis["root_cause"] = "Authentication failed or token expired"
            failure_analysis["suggested_fixes"] = [
                "Check authentication credentials",
                "Verify token is valid and not expired",
                "Confirm authentication endpoint is working"
            ]
        elif response.status_code == 422:
            failure_analysis["failure_category"] = "VALIDATION_ERROR"
            failure_analysis["root_cause"] = "Request data validation failed"
            failure_analysis["debugging_info"]["request_data"] = test_context.get('request_data')
            failure_analysis["debugging_info"]["response_body"] = response.text
            failure_analysis["suggested_fixes"] = [
                "Check required fields are present",
                "Verify data types and formats",
                "Review API documentation for requirements"
            ]
    
    # Log comprehensive failure analysis
    logger = logging.getLogger("FailureAnalysis")
    logger.error("🔍 FAILURE ANALYSIS REPORT:")
    logger.error(f"   Category: {failure_analysis['failure_category']}")
    logger.error(f"   Root Cause: {failure_analysis['root_cause']}")
    logger.error(f"   Suggested Fixes:")
    for fix in failure_analysis['suggested_fixes']:
        logger.error(f"     • {fix}")
    
    if failure_analysis['debugging_info']:
        logger.error(f"   Debugging Info:")
        for key, value in failure_analysis['debugging_info'].items():
            logger.error(f"     {key}: {str(value)[:200]}...")
    
    return failure_analysis

# Enhanced test method with failure analysis
def test_with_failure_analysis(self):
    """Test method with comprehensive failure reason reporting"""
    
    test_context = {
        "test_name": "test_with_failure_analysis",
        "api_url": f"{self.config.api_url}/endpoint",
        "request_data": {"key": "value"}
    }
    
    try:
        response = requests.post(
            test_context["api_url"],
            json=test_context["request_data"],
            timeout=self.config.test_timeout
        )
        
        # If assertion fails, analyze why
        if response.status_code != 200:
            failure_analysis = analyze_test_failure(response, 200, test_context)
            
            # Create detailed failure message
            failure_msg = f"""
TEST FAILURE ANALYSIS:
===================
❌ Expected: Status code 200
❌ Actual: Status code {response.status_code}
🔍 Category: {failure_analysis['failure_category']}
💡 Root Cause: {failure_analysis['root_cause']}
🛠️  Suggested Fixes:
{chr(10).join(f'   • {fix}' for fix in failure_analysis['suggested_fixes'])}

🔬 Response Details:
   • Headers: {dict(response.headers)}
   • Body: {response.text[:500]}{'...' if len(response.text) > 500 else ''}
"""
            
            pytest.fail(failure_msg)
            
    except requests.exceptions.ConnectionError as e:
        failure_msg = f"""
CONNECTION FAILURE ANALYSIS:
=========================
❌ Error: Connection to API server failed
🔍 Category: CONNECTIVITY_ERROR
💡 Root Cause: {str(e)}
🛠️  Suggested Fixes:
   • Check if API server is running on {self.config.api_url}
   • Verify network connectivity
   • Check firewall settings
   • Confirm server port is open and accessible
"""
        pytest.skip(failure_msg)
```

#### Mandatory Failure Reporting in Test Execution Scripts
All test execution scripts MUST include failure summary reporting:

```python
def generate_failure_summary_report(self, test_results):
    """Generate comprehensive failure summary with root cause analysis"""
    
    failure_summary = {
        "total_failures": 0,
        "failure_categories": {},
        "common_issues": [],
        "recommended_actions": []
    }
    
    print("\n" + "="*80)
    print("📊 FAILURE ANALYSIS SUMMARY")
    print("="*80)
    
    for test_type, result in test_results.items():
        if result.get("status") == "FAILED":
            failure_summary["total_failures"] += 1
            
            # Analyze stderr for failure patterns
            stderr_content = result.get("stderr", "")
            stdout_content = result.get("stdout", "")
            
            # Common failure pattern detection
            if "ConnectionError" in stderr_content or "ConnectionError" in stdout_content:
                failure_summary["failure_categories"]["connectivity"] = \
                    failure_summary["failure_categories"].get("connectivity", 0) + 1
                
            if "AssertionError" in stderr_content or "AssertionError" in stdout_content:
                failure_summary["failure_categories"]["assertion"] = \
                    failure_summary["failure_categories"].get("assertion", 0) + 1
                
            if "TimeoutError" in stderr_content or "timeout" in stdout_content.lower():
                failure_summary["failure_categories"]["timeout"] = \
                    failure_summary["failure_categories"].get("timeout", 0) + 1
            
            # Print detailed failure analysis
            print(f"\n❌ {test_type.upper()} TEST FAILURES:")
            print(f"   Return Code: {result.get('return_code')}")
            print(f"   Execution Time: {result.get('execution_time', 0):.2f}s")
            
            # Extract specific failure reasons from output
            if "FAILED" in stdout_content:
                failed_tests = self.extract_failed_test_names(stdout_content)
                print(f"   Failed Tests: {', '.join(failed_tests)}")
            
            # Show stderr if present
            if stderr_content:
                print(f"   Error Details: {stderr_content[:300]}...")
    
    # Generate recommendations based on failure patterns
    if failure_summary["failure_categories"].get("connectivity", 0) > 0:
        failure_summary["recommended_actions"].append(
            "🔌 Multiple connectivity failures detected - Check API server status"
        )
    
    if failure_summary["failure_categories"].get("timeout", 0) > 0:
        failure_summary["recommended_actions"].append(
            "⏰ Multiple timeout failures detected - Increase timeout values or check performance"
        )
    
    # Print summary
    print(f"\n📈 FAILURE STATISTICS:")
    print(f"   Total Failures: {failure_summary['total_failures']}")
    for category, count in failure_summary["failure_categories"].items():
        print(f"   {category.title()} Failures: {count}")
    
    if failure_summary["recommended_actions"]:
        print(f"\n💡 RECOMMENDED ACTIONS:")
        for action in failure_summary["recommended_actions"]:
            print(f"   {action}")
    
    return failure_summary

def extract_failed_test_names(self, test_output):
    """Extract specific test names that failed from pytest output"""
    failed_tests = []
    lines = test_output.split('\n')
    
    for line in lines:
        if "FAILED" in line and "::" in line:
            # Extract test name from pytest output format
            test_name = line.split("::")[1].split()[0] if "::" in line else "unknown"
            failed_tests.append(test_name)
    
    return failed_tests[:10]  # Limit to first 10 for readability
```e without errors.

## Critical Requirements

### 1. Python Version Compatibility (Python 3.13+)
**Problem**: Python 3.13 has breaking changes in standard library imports
**Solution**: Always use try/catch blocks for potentially problematic imports

```python
# Email imports - Python 3.13 compatibility
try:
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    EMAIL_AVAILABLE = True
except ImportError:
    # Fallback for Python 3.13+ or missing email modules
    EMAIL_AVAILABLE = False
    class MIMEText:
        def __init__(self, *args, **kwargs):
            pass
    class MIMEMultipart:
        def __init__(self, *args, **kwargs):
            pass
```

### 2. Optional Dependencies Management
**Problem**: Not all testing dependencies may be available in all environments
**Solution**: Implement graceful degradation with availability checks

```python
# Selenium WebDriver - Optional dependency
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

@pytest.fixture
def web_driver():
    if not SELENIUM_AVAILABLE:
        pytest.skip("Selenium not available")
    # WebDriver setup code here
```

### 3. File Structure and Execution Framework
**Problem**: Test scripts must be self-contained and executable
**Solution**: Use proper file references and execution patterns

```python
# Correct file reference for subprocess execution
current_file = __file__  # Use current file, not hardcoded file names

# Proper subprocess execution
result = subprocess.run([
    sys.executable, "-m", "pytest", 
    f"{current_file}::{test_class}",  # Use current file reference
    "-v", "--tb=short"
], capture_output=True, text=True, timeout=300)
```

### 4. Test Data Integration
**Problem**: Test scripts need access to generated test data
**Solution**: Create structured test data files and proper loading mechanisms

```python
# Test data loading with error handling
def load_test_data():
    try:
        with open("comprehensive_test_cases_generated_by_llm.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print("Warning: Test data file not found, using minimal test data")
        return {"test_cases": []}
```

### 5. Configuration Management
**Problem**: Tests need configurable endpoints and settings
**Solution**: Implement proper configuration classes with environment awareness

```python
class TestConfig:
    def __init__(self):
        # Use environment variables with sensible defaults
        self.api_url = os.getenv("API_BASE_URL", "http://localhost:8000/api")
        self.web_url = os.getenv("WEB_BASE_URL", "http://localhost:3000")
        self.test_timeout = int(os.getenv("TEST_TIMEOUT", "30"))
        self.headless_browser = os.getenv("HEADLESS", "true").lower() == "true"
```

## Mandatory Code Patterns

### 1. Import Section Template
```python
#!/usr/bin/env python3
"""
Comprehensive Test Scripts for All Stories
Generated from JIRA data with production-ready patterns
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
from dataclasses import dataclass

# Standard library imports with compatibility
import requests
import pytest
from faker import Faker

# Email imports with Python 3.13 compatibility
try:
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    EMAIL_AVAILABLE = True
except ImportError:
    EMAIL_AVAILABLE = False
    class MIMEText:
        def __init__(self, *args, **kwargs): pass
    class MIMEMultipart:
        def __init__(self, *args, **kwargs): pass

# Selenium imports with availability check
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options as ChromeOptions
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

# Async testing imports with availability check
try:
    import aiohttp
    import asyncio
    ASYNC_AVAILABLE = True
except ImportError:
    ASYNC_AVAILABLE = False

# Setup comprehensive logging
def setup_verbose_logging():
    """Setup detailed logging for test execution with multiple levels"""
    
    # Create formatters for different log levels
    detailed_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s'
    )
    
    simple_formatter = logging.Formatter(
        '%(levelname)s: %(message)s'
    )
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    
    # Console handler for INFO and above
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    root_logger.addHandler(console_handler)
    
    # File handler for DEBUG and above
    log_filename = f"test_execution_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    file_handler = logging.FileHandler(log_filename)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(file_handler)
    
    return root_logger

# Initialize logging at module level
setup_verbose_logging()
```

### 2. Test Class Structure Template
```python
class VerboseTestBase:
    """Base class for all test classes with comprehensive logging"""
    
    @pytest.fixture(autouse=True)
    def setup_verbose_test_logging(self):
        """Setup verbose logging for each test method"""
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.DEBUG)
        
        # Get current test method name
        test_method = getattr(self, '_pytestfixturefunction', {}).get('argname', 'unknown_test')
        
        # Log test start
        self.logger.info(f"🚀 STARTING TEST: {test_method}")
        self.logger.debug(f"Test class: {self.__class__.__name__}")
        self.logger.debug(f"Test configuration: {getattr(self, 'config', 'No config found')}")
        
        yield
        
        # Log test completion
        self.logger.info(f"✅ COMPLETED TEST: {test_method}")

class TestUserStory001Authentication(VerboseTestBase):
    """
    Test class for User Story 001: User Registration and Authentication
    
    Covers:
    - User registration with validation
    - Email verification process
    - Login authentication
    - Password security requirements
    - Account security features
    """
    
    @pytest.fixture(autouse=True)
    def setup_test_data(self):
        """Setup test data for each test method"""
        self.config = TestConfig()
        self.faker = Faker()
        self.test_user_data = {
            "email": self.faker.email(),
            "password": "SecurePass123!",
            "first_name": self.faker.first_name(),
            "last_name": self.faker.last_name()
        }
        
        self.logger.debug(f"📋 Test data prepared: {self.test_user_data}")
    
    def enhanced_assert_with_logging(self, condition, message, test_context=None):
        """Enhanced assertion with detailed failure logging"""
        try:
            assert condition, message
            self.logger.debug(f"✅ Assertion passed: {message}")
        except AssertionError as e:
            # Detailed failure logging
            self.logger.error(f"❌ ASSERTION FAILED: {message}")
            self.logger.error(f"💥 Failure details: {str(e)}")
            
            if test_context:
                self.logger.error(f"🔍 Test context: {test_context}")
                
            # Log stack trace for debugging
            self.logger.debug(f"📚 Stack trace:\n{traceback.format_exc()}")
            
            # Re-raise with enhanced message
            raise AssertionError(f"{message}\nFailure context: {test_context}")
    
    def test_tc_001_1_1_valid_user_registration(self):
        """TC-001-1.1: Valid User Registration with verbose logging"""
        
        self.logger.info("🧪 Testing user registration functionality")
        
        # Log test data
        self.logger.debug(f"📋 Test data prepared: {self.test_user_data}")
        
        try:
            # Log API call details
            api_url = f"{self.config.api_url}/auth/register"
            self.logger.info(f"🌐 Making API call to: {api_url}")
            self.logger.debug(f"📤 Request payload: {self.test_user_data}")
            
            # Make API call with timing
            start_time = time.time()
            response = requests.post(
                api_url,
                json=self.test_user_data,
                timeout=self.config.test_timeout
            )
            response_time = time.time() - start_time
            
            # Log response details
            self.logger.info(f"📥 Response received in {response_time:.2f}s")
            self.logger.debug(f"📊 Response status: {response.status_code}")
            self.logger.debug(f"📋 Response headers: {dict(response.headers)}")
            self.logger.debug(f"📄 Response body: {response.text}")
            
            # Enhanced assertions with context
            test_context = {
                "api_url": api_url,
                "test_data": self.test_user_data,
                "response_status": response.status_code,
                "response_time": response_time,
                "response_body": response.text[:500] + "..." if len(response.text) > 500 else response.text
            }
            
            self.enhanced_assert_with_logging(
                response.status_code == 201,
                f"Expected status code 201, got {response.status_code}",
                test_context
            )
            
            # Additional validations
            response_data = response.json()
            self.enhanced_assert_with_logging(
                "user_id" in response_data,
                "Response should contain user_id field",
                {**test_context, "response_data": response_data}
            )
            
            self.enhanced_assert_with_logging(
                response_data["email"] == self.test_user_data["email"],
                f"Expected email {self.test_user_data['email']}, got {response_data.get('email')}",
                {**test_context, "response_data": response_data}
            )
            
            self.logger.info("✅ User registration test completed successfully")
            
        except requests.exceptions.ConnectionError as e:
            self.logger.warning(f"🔌 Connection error - API server not available: {str(e)}")
            pytest.skip("API server not available - expected in test environment")
            
        except requests.exceptions.Timeout as e:
            self.logger.error(f"⏰ Request timeout after {self.config.test_timeout}s: {str(e)}")
            pytest.fail(f"Request timed out - check API performance. Timeout: {self.config.test_timeout}s")
            
        except ValueError as e:
            self.logger.error(f"💥 JSON parsing error: {str(e)}")
            self.logger.error(f"📄 Raw response: {response.text}")
            pytest.fail(f"Invalid JSON response: {str(e)}")
            
        except Exception as e:
            self.logger.error(f"💥 Unexpected error: {str(e)}")
            self.logger.debug(f"📚 Full traceback:\n{traceback.format_exc()}")
            pytest.fail(f"Unexpected error in test: {str(e)}")
```

### 4. EXECUTION FRAMEWORK REQUIREMENTS

#### Master Test Runner Template:
```python
class ComprehensiveTestRunner:
    """
    Master test execution framework that runs all test types
    """
    
    def __init__(self):
        self.test_groups = {
            "functional": "run_functional_tests.py",
            "integration": "run_integration_tests.py", 
            "security": "run_security_tests.py",
            "performance": "run_performance_tests.py",
            "ui": "run_ui_tests.py",
            "exploratory": "run_exploratory_tests.py",
            "bdd": "run_bdd_tests.py"
        }
        self.results = {}
        
    def run_all_test_suites(self):
        """Execute all test type groups and generate comprehensive report"""
        print("🚀 Starting Comprehensive Test Execution")
        print("=" * 80)
        
        for test_type, script_name in self.test_groups.items():
            print(f"\n🧪 Executing {test_type.upper()} Tests...")
            self.results[test_type] = self.execute_test_group(script_name)
            
        self.generate_comprehensive_report()
        return self.results
    
    def execute_test_group(self, script_name):
        """Execute a specific test group"""
        try:
            result = subprocess.run([
                sys.executable, script_name
            ], capture_output=True, text=True, timeout=1800)  # 30 min timeout
            
            return {
                "status": "PASSED" if result.returncode == 0 else "FAILED",
                "return_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "execution_time": time.time()
            }
        except subprocess.TimeoutExpired:
            return {
                "status": "TIMEOUT",
                "return_code": -1,
                "error": "Test execution exceeded 30 minutes"
            }
    
    def generate_comprehensive_report(self):
        """Generate detailed test execution report"""
        # Implementation for comprehensive reporting
        pass
```

### 5. VALIDATION REQUIREMENTS

#### Pre-Generation Validation:
- Count total acceptance criteria in JIRA data
- Calculate expected test case count (AC count × 5)
- Verify all story IDs are accounted for

#### Post-Generation Validation:
- Verify total test case count matches expected
- Confirm all acceptance criteria have corresponding test cases
- Validate all test type groups are represented
- Ensure all required files are generated

### 6. REPORTING REQUIREMENTS

#### Test Execution Report Must Include:
- Total test cases executed by type
- Pass/fail rates for each test group
- Execution time statistics
- Coverage percentage by story and epic
- Failed test details with root cause analysis
- Performance metrics and trends
```python
class TestRunner:
    """Test execution and reporting framework"""
    
    @staticmethod
    def run_all_tests():
        """Run all test classes and generate comprehensive report"""
        test_classes = [
            "TestUserStory001Authentication",
            "TestUserStory002ProductCatalog", 
            "TestUserStory003ShoppingCart",
            # Add all test classes
        ]
        
        results = {}
        
        for test_class in test_classes:
            print(f"\n=== Running {test_class} ===")
            
            try:
                # Use current file reference, not hardcoded file names
                result = subprocess.run([
                    sys.executable, "-m", "pytest", 
                    f"{__file__}::{test_class}",  # Critical: use __file__
                    "-v", "--tb=short"
                ], capture_output=True, text=True, timeout=300)
                
                results[test_class] = {
                    "return_code": result.returncode,
                    "stdout": result.stdout,
                    "stderr": result.stderr
                }
                
                # Status reporting
                if result.returncode == 0:
                    print(f"✅ {test_class} - PASSED")
                else:
                    print(f"❌ {test_class} - FAILED")
                    if result.stderr:
                        print(f"Error: {result.stderr}")
                
            except subprocess.TimeoutExpired:
                print(f"⏰ {test_class} - TIMEOUT")
                results[test_class] = {
                    "return_code": -1,
                    "error": "Test execution timeout"
                }
        
        TestRunner.generate_report(results)
        return results

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        test_class = sys.argv[1]
        print(f"Running {test_class}")
        # Use current file reference
        subprocess.run([sys.executable, "-m", "pytest", f"{__file__}::{test_class}", "-v"])
    else:
        print("Running all test suites...")
        TestRunner.run_all_tests()
```

## Test Data Generation Requirements

### 1. Structured Test Data Format
Generate test data in this exact JSON structure:

```json
{
  "test_generation_metadata": {
    "generated_by": "LLM",
    "generation_timestamp": "ISO-format-timestamp",
    "source_data": "source_file_reference",
    "test_types_generated": ["unit", "integration", "security", "performance"],
    "total_test_cases": 0,
    "story_coverage": "percentage",
    "acceptance_criteria_coverage": "percentage"
  },
  "test_cases": [
    {
      "test_id": "TC-XXX-XXX",
      "story_id": "STORY-XXX",
      "acceptance_criteria_id": "AC-XXX-X",
      "name": "Descriptive test name",
      "description": "Clear test description",
      "test_type": "unit|integration|security|performance|bdd|exploratory",
      "priority": "critical|high|medium|low",
      "preconditions": "Setup requirements",
      "test_steps": ["Step 1", "Step 2"],
      "expected_results": ["Result 1", "Result 2"],
      "test_data": {"key": "value"},
      "tags": ["tag1", "tag2"],
      "estimated_execution_time": "X minutes",
      "automation_status": "automated|manual"
    }
  ]
}
```

### 2. Test Coverage Requirements
- **Minimum 5 test cases per acceptance criteria**
- **Mix of test types**: 60% unit, 25% integration, 10% security, 5% performance
- **All priority levels**: Critical features must have multiple test types
- **Automation-first**: 90%+ of tests should be automatable

## Error Prevention Checklist

### Before Generation:
- [ ] Identify Python version compatibility requirements
- [ ] List all optional dependencies and create fallbacks
- [ ] Plan test data structure and loading mechanisms
- [ ] Design configuration management approach

### During Generation:
- [ ] Use try/catch blocks for all imports
- [ ] Implement availability checks for optional dependencies
- [ ] Use `__file__` reference instead of hardcoded file names
- [ ] Include proper error handling in all test methods
- [ ] Generate structured test data files
- [ ] Create comprehensive fixture setup

### After Generation:
- [ ] Validate all imports work without errors
- [ ] Test subprocess execution with correct file references
- [ ] Verify test data loading mechanisms
- [ ] Ensure configuration management works
- [ ] Run smoke test to validate basic functionality

## Package Requirements Template

Always generate a complete `requirements.txt` or `pyproject.toml` with these essential packages:

```toml
[project]
dependencies = [
    "pytest>=8.0.0",
    "requests>=2.31.0",
    "faker>=19.0.0",
    "aiohttp>=3.9.0",
    "pytest-asyncio>=0.23.0",
    "pytest-html>=4.0.0",
    "pytest-cov>=4.0.0",
    "pytest-xdist>=3.0.0",
    "pytest-mock>=3.12.0",
    "pytest-bdd>=7.0.0",
    "allure-pytest>=2.13.0",
    "selenium>=4.15.0",
    "webdriver-manager>=4.0.0",
]

[tool.pytest.ini_options]
markers = [
    "performance: marks tests as performance tests",
    "security: marks tests as security tests",
    "integration: marks tests as integration tests",
    "slow: marks tests as slow running",
    "ui: marks tests as UI/selenium tests"
]
```

## Integration with MCP Tools

When this instruction set is used with MCP database tools, ensure:

1. **Context Preservation**: This document should be included in every test generation request
2. **Story Mapping**: Each generated test class should map directly to JIRA story IDs
3. **Acceptance Criteria Coverage**: Every acceptance criterion must have corresponding test cases
4. **Traceability**: Maintain clear links between stories, acceptance criteria, and test cases
5. **Incremental Updates**: Support for updating existing test suites when stories change

### MANDATORY: MCP Export Per Test Type Grouping

**CRITICAL REQUIREMENT**: For each test type grouping, BOTH test case JSON export AND comprehensive documentation must be created using MCP tools:

#### Test Case Export Requirements:
```python
# Export functional test cases
mcp_database_export_test_data_to_file(
    test_data={
        "test_type": "functional",
        "test_cases": functional_test_cases,
        "story_coverage": story_coverage_functional,
        "total_count": len(functional_test_cases)
    }, 
    export_format="json", 
    file_path="functional_test_cases.json"
)

# Export integration test cases
mcp_database_export_test_data_to_file(
    test_data={
        "test_type": "integration", 
        "test_cases": integration_test_cases,
        "story_coverage": story_coverage_integration,
        "total_count": len(integration_test_cases)
    }, 
    export_format="json", 
    file_path="integration_test_cases.json"
)

# Export security test cases
mcp_database_export_test_data_to_file(
    test_data={
        "test_type": "security",
        "test_cases": security_test_cases, 
        "story_coverage": story_coverage_security,
        "total_count": len(security_test_cases)
    }, 
    export_format="json", 
    file_path="security_test_cases.json"
)

# Continue for all test types: performance, ui, exploratory, bdd
```

#### Documentation Generation Requirements:
Each test type grouping MUST have dedicated documentation covering:

1. **Test Type Overview**: Purpose and scope of this test type
2. **Story Coverage Matrix**: Which stories are covered by this test type
3. **Test Case Breakdown**: Count and distribution of test cases
4. **Execution Instructions**: Specific to this test type
5. **Expected Outcomes**: What success looks like for this test type
6. **Failure Analysis Guide**: Common failures and solutions for this test type
7. **Dependencies**: What's needed to run this test type
8. **Performance Benchmarks**: Expected execution times

#### Example Documentation Template Per Grouping:
```markdown
# {TEST_TYPE} Test Documentation

## Overview
{Description of test type purpose and scope}

## Story Coverage
| Story ID | Story Title | Test Cases | Coverage % |
|----------|-------------|------------|------------|
| STORY-001 | {Title} | {Count} | {Percentage} |

## Test Case Distribution
- Total Test Cases: {COUNT}
- Positive Test Cases: {COUNT}
- Negative Test Cases: {COUNT}
- Edge Case Test Cases: {COUNT}

## Execution Instructions
1. Prerequisites: {List}
2. Setup: {Steps}
3. Execution: {Commands}
4. Cleanup: {Steps}

## Expected Performance
- Average Execution Time: {TIME}
- Expected Pass Rate: {PERCENTAGE}
- Resource Requirements: {SPECIFICATIONS}

## Troubleshooting
### Common Issues
1. {Issue}: {Solution}
2. {Issue}: {Solution}

### Failure Analysis
- {Failure Pattern}: {Root Cause} -> {Fix}
```

## MCP Code Generation Prevention Guidelines

### **CRITICAL**: Escape Character Prevention Rules

**MANDATORY FOR ALL MCP-GENERATED PYTHON CODE**: These rules prevent syntax errors that occur when literal escape sequences are generated instead of actual formatting characters.

#### 1. **ESCAPE CHARACTER PREVENTION**

**CRITICAL**: When generating Python code through MCP tools, NEVER use literal escape characters that will be interpreted as literal strings rather than actual escape sequences.

**WRONG** ❌:
```python
print("Hello\nWorld")  # This creates literal \n in the file causing SyntaxError
```

**CORRECT** ✅:
```python
print("Hello
World")  # This creates actual newlines
```

#### 2. **String Formatting Best Practices for MCP**

When generating multi-line strings or code that needs newlines:

**Use actual line breaks instead of escape sequences:**
```python
# CORRECT - Use actual line breaks
message = """This is a
multi-line string
with actual newlines"""

# WRONG - Don't use literal \n (causes syntax errors)
message = "This is a\nmulti-line string\nwith literal backslash-n"
```

#### 3. **File Writing Operations via MCP**

When creating files with newlines through MCP tools:

**CORRECT**:
```python
content = """Line 1
Line 2
Line 3"""

with open('file.txt', 'w') as f:
    f.write(content)
```

**WRONG**:
```python
content = "Line 1\nLine 2\nLine 3"  # Creates literal \n causing errors
```

#### 4. **Print Statement Guidelines for MCP Generation**

**CORRECT**:
```python
print("Message 1")
print("Message 2")
# OR
print("""Multi-line
message here""")
```

**WRONG**:
```python
print("Message 1\nMessage 2")  # Literal escape sequences cause syntax errors
```

#### 5. **MCP Generation Detection and Prevention**

**MANDATORY PRE-GENERATION CHECKLIST**:
1. Ensure all newlines are actual line breaks, not `\n` literals
2. Ensure all tabs are actual tabs, not `\t` literals  
3. Ensure all quotes are properly escaped, not `\"` literals
4. Use triple quotes for multi-line strings
5. Avoid string concatenation with escape sequences

**MANDATORY VALIDATION CHECK**:
```python
# Always test syntax before delivery via MCP
import ast
try:
    ast.parse(generated_code)
    print("✅ Syntax valid")
except SyntaxError as e:
    print(f"❌ Syntax error: {e}")
    # MUST fix before delivering via MCP
```

#### 6. **Common MCP Problem Patterns to AVOID**

Watch out for these problematic patterns in MCP-generated code:

```python
# PROBLEMATIC - Literal escape sequences (NEVER generate this)
print("Error:\nSomething went wrong")
sys.exit(1)

# CORRECT - Actual newlines (ALWAYS generate this)
print("""Error:
Something went wrong""")
sys.exit(1)
```

#### 7. **MCP Tool Response Format Requirements**

When returning code via MCP tools:
- Use proper Python string formatting with actual characters
- Avoid concatenating strings with literal escape sequences
- Use triple quotes for all multi-line content
- Always validate syntax with `ast.parse()` before returning
- Never use `\n`, `\t`, `\"` as literal strings in generated code

#### 8. **Emergency Fix Procedure for MCP Syntax Errors**

If literal escape characters are detected in MCP-generated files:

```bash
# Quick fix using Python for MCP-generated files
python3 -c "
import re
with open('problematic_file.py', 'r') as f:
    content = f.read()
    
# Fix literal escape sequences from MCP generation
content = content.replace('\\\\n', '\n')
content = content.replace('\\\\t', '\t')
content = re.sub(r'\\\\\"', '\"', content)

with open('problematic_file.py', 'w') as f:
    f.write(content)

print('Fixed MCP-generated escape character issues')
"
```

#### 9. **MCP Generation Summary Rules**

**KEY RULE FOR MCP**: When generating Python code through MCP tools, always use actual formatting characters (newlines, tabs, quotes) rather than their literal escape sequence representations. This prevents syntax errors that occur when Python interprets `\n` as literal text instead of a newline character.

**VALIDATION REQUIREMENT**: Always test generated Python code with `ast.parse()` to ensure syntax validity before delivery through MCP tools.

**CRITICAL**: These MCP prevention guidelines are MANDATORY for all test generation requests and must be followed to prevent syntax errors in generated Python code.

## Validation Process

After generating any test framework via MCP tools:

1. **MCP Syntax Validation**: Ensure all Python code is syntactically correct using `ast.parse()`
2. **MCP Escape Character Check**: Verify no literal escape sequences exist in the code
3. **Import Validation**: Verify all imports work with try/catch fallbacks
4. **Execution Validation**: Test that the main execution framework runs without errors
5. **File Reference Validation**: Confirm subprocess calls use correct file references
6. **Test Discovery Validation**: Ensure pytest can discover all test classes and methods
7. **Configuration Validation**: Verify all configuration options work correctly
8. **MCP Prevention Compliance**: Confirm all MCP prevention guidelines were followed

This instruction set, combined with MCP prevention guidelines, ensures that any generated test framework will be immediately executable, production-ready, and maintainable without syntax errors.
