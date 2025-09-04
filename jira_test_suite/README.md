# E-commerce Platform Test Suite

Comprehensive test framework generated from JIRA stories using MCP (Model Context Protocol) tools for automated test case creation and execution.

## 📋 Overview

This test suite provides comprehensive coverage for an e-commerce platform across multiple test types:

- **Functional Tests** - Core business logic validation
- **Integration Tests** - System integration point testing  
- **Security Tests** - Security vulnerability and compliance testing
- **Performance Tests** - Load testing and performance validation
- **UI Tests** - User interface and browser-based testing
- **Exploratory Tests** - Edge case and manual testing scenarios
- **BDD Tests** - Behavior-driven development scenarios

## 🏗️ Project Structure

```
jira_test_suite/
├── test_data/                          # Test case JSON files
│   ├── functional_test_cases.json      # 34 functional test cases
│   ├── integration_test_cases.json     # 14 integration test cases
│   ├── security_test_cases.json        # 12 security test cases
│   ├── performance_test_cases.json     # 11 performance test cases
│   ├── ui_test_cases.json              # 14 UI test cases
│   ├── exploratory_test_cases.json     # 14 exploratory test cases
│   └── bdd_test_cases.json             # 14 BDD test cases
├── run_functional_tests.py             # Functional test execution script
├── run_integration_tests.py            # Integration test execution script
├── run_security_tests.py               # Security test execution script
├── run_performance_tests.py            # Performance test execution script
├── run_ui_tests.py                     # UI test execution script
├── run_exploratory_tests.py            # Exploratory test execution script
├── run_bdd_tests.py                    # BDD test execution script
├── run_all_tests.py                    # Master test runner
├── test_config.py                      # Test configuration and utilities
├── requirements.txt                    # Python dependencies
└── README.md                           # This file
```

## 📊 Test Coverage

### Test Cases by Story

| Story ID | Story Title | Total Test Cases | Coverage |
|----------|-------------|------------------|----------|
| STORY-001 | User Registration and Authentication | 15 cases | 100% |
| STORY-002 | Product Catalog and Search | 14 cases | 100% |
| STORY-003 | Shopping Cart Management | 14 cases | 100% |
| STORY-004 | Checkout and Payment Processing | 14 cases | 100% |
| STORY-005 | Order Management and Tracking | 14 cases | 100% |
| STORY-006 | User Analytics and Privacy | 14 cases | 100% |
| STORY-007 | Product Reviews and Feedback | 14 cases | 100% |
| STORY-008 | Wishlist Management | 14 cases | 100% |

**Total: 113 test cases across 8 user stories**

### Test Cases by Type

| Test Type | Count | Coverage | Focus Area |
|-----------|-------|----------|------------|
| Functional | 34 | 81% AC | Core business logic |
| Integration | 14 | 33% AC | System integration |
| Security | 12 | 31% AC | Security compliance |
| Performance | 11 | 26% AC | Speed and scalability |
| UI | 14 | 36% AC | User interface |
| Exploratory | 14 | 36% AC | Edge cases |
| BDD | 14 | 36% AC | User workflows |

*AC = Acceptance Criteria coverage percentage*

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+** (tested with Python 3.13)
2. **API Server** running on configured endpoint
3. **Dependencies** installed

### Installation

```bash
# Navigate to test suite directory
cd jira_test_suite

# Install dependencies
pip install -r requirements.txt

# Verify installation
python test_config.py
```

### Running Tests

#### Run All Tests
```bash
python run_all_tests.py
```

#### Run Specific Test Types
```bash
# Functional tests only
python run_functional_tests.py

# Security tests only  
python run_security_tests.py

# Performance tests only
python run_performance_tests.py

# Integration tests only
python run_integration_tests.py

# Multiple specific types
python run_all_tests.py functional security performance
```

#### Run Individual Test Classes
```bash
# Run specific test class
python run_functional_tests.py TestUserStory001Authentication

# Run with pytest directly
pytest run_functional_tests.py::TestUserStory001Authentication -v
```

## ⚙️ Configuration

### Environment Variables

Set these environment variables to customize test execution:

```bash
# API Configuration
export API_BASE_URL="http://localhost:8000/api"
export WEB_BASE_URL="http://localhost:3000"

# Test Timeouts
export TEST_TIMEOUT="30"
export SELENIUM_TIMEOUT="10"

# Performance Configuration
export PERFORMANCE_THRESHOLD_MS="2000"
export LOAD_TEST_USERS="10"

# Browser Configuration (for UI tests)
export BROWSER="chrome"
export HEADLESS="true"

# Database Configuration (for integration tests)
export DB_HOST="localhost"
export DB_PORT="5432"
export DB_NAME="ecommerce_test"
export DB_USER="test_user"
export DB_PASSWORD="test_password"
```

### Test Configuration File

Modify `test_config.py` to adjust default settings:

```python
# API endpoints
self.api_url = "http://localhost:8000/api"
self.web_url = "http://localhost:3000"

# Performance thresholds
self.performance_threshold_ms = 2000
self.load_test_users = 10

# Security settings
self.test_timeout = 30
```

## 📋 Test Data Structure

Each test case JSON file follows this structure:

```json
{
  "test_generation_metadata": {
    "generated_by": "MCP LLM Agent",
    "generation_timestamp": "2025-09-04T00:00:00Z",
    "source_data": "sample_jira_data.json",
    "test_types_generated": ["functional"],
    "total_test_cases": 34,
    "story_coverage": "100%",
    "acceptance_criteria_coverage": "81%"
  },
  "test_cases": [
    {
      "test_id": "TC-001-1.1",
      "story_id": "STORY-001", 
      "acceptance_criteria_id": "AC-001-1",
      "name": "Valid User Registration",
      "description": "Test successful user registration with valid data",
      "test_type": "functional",
      "priority": "high",
      "preconditions": "Registration system available",
      "test_steps": [
        "Navigate to registration page",
        "Fill valid user data",
        "Submit registration form"
      ],
      "expected_results": [
        "User account created successfully",
        "Confirmation message displayed",
        "User redirected to login page"
      ],
      "test_data": {
        "email": "test.user@example.com",
        "password": "SecurePass123!",
        "first_name": "Test",
        "last_name": "User"
      },
      "tags": ["registration", "authentication", "positive"],
      "estimated_execution_time": "2 minutes",
      "automation_status": "automated"
    }
  ]
}
```

## 🧪 Test Types Explained

### Functional Tests (`run_functional_tests.py`)
- **Purpose**: Validate core business logic and user workflows
- **Coverage**: 34 test cases across all 8 stories
- **Focus**: User registration, product search, cart management, checkout
- **Execution**: API-based testing with realistic data
- **Example**: User registration validation, product search functionality

### Integration Tests (`run_integration_tests.py`)
- **Purpose**: Test system integration points and data flow
- **Coverage**: 14 test cases focusing on cross-system interactions
- **Focus**: Email workflows, payment gateway, inventory sync, database transactions
- **Execution**: End-to-end workflow testing with external dependencies
- **Example**: Email verification workflow, payment processing integration

### Security Tests (`run_security_tests.py`)
- **Purpose**: Identify security vulnerabilities and compliance issues
- **Coverage**: 12 test cases covering security aspects
- **Focus**: Authentication security, input validation, XSS/SQL injection prevention
- **Execution**: Security testing with malicious payloads and edge cases
- **Example**: SQL injection prevention, password strength validation

### Performance Tests (`run_performance_tests.py`)
- **Purpose**: Validate system performance and scalability
- **Coverage**: 11 test cases measuring performance metrics
- **Focus**: API response times, concurrent user load, database performance
- **Execution**: Load testing with metrics collection and analysis
- **Example**: Concurrent user simulation, API response time validation

### UI Tests (`run_ui_tests.py`)
- **Purpose**: Test user interface and browser compatibility
- **Coverage**: 14 test cases for UI validation
- **Focus**: Form validation, responsive design, accessibility, cross-browser compatibility
- **Execution**: Selenium WebDriver automation with Chrome/Firefox support
- **Example**: Cross-browser compatibility testing, mobile responsiveness validation

### Exploratory Tests (`run_exploratory_tests.py`)
- **Purpose**: Discover edge cases and usability issues
- **Coverage**: 14 test cases for manual exploration and edge case discovery
- **Focus**: Edge case discovery, error handling, boundary testing, injection attempts
- **Execution**: Manual testing scenarios with automated edge case validation
- **Example**: Boundary value testing, special character handling, timing attack detection

### BDD Tests (`run_bdd_tests.py`)
- **Purpose**: Behavior-driven development scenarios for stakeholders
- **Coverage**: 14 test cases in Given-When-Then format
- **Focus**: Business-readable test scenarios, user journey validation, stakeholder communication
- **Execution**: Gherkin-style test execution with business-focused reporting
- **Example**: Complete user journey scenarios from registration to purchase completion

## 📊 Test Execution Reports

### Console Output
Tests provide comprehensive console output including:
- Real-time execution progress
- Detailed failure analysis
- Performance metrics
- Security vulnerability reports
- Comprehensive summary statistics

### Generated Reports
- **JUnit XML**: `*_test_results_*.xml` files for CI/CD integration
- **Execution Logs**: `test_execution_*.log` files with detailed debugging
- **HTML Reports**: Generated when using `--html` pytest option
- **Coverage Reports**: Test coverage analysis

### Sample Report Output
```
🚀 Starting Comprehensive E-commerce Platform Test Execution
================================================================================
⏰ Start Time: 2025-09-04 10:30:00
🏗️  Test Environment: http://localhost:8000/api
📊 Test Data Directory: ./test_data
📋 Total Test Cases Available: 113

🧪 EXECUTING FUNCTIONAL TESTS
================================================================================
📋 Script: run_functional_tests.py
⏰ Start time: 2025-09-04 10:30:05
✅ FUNCTIONAL TESTS - PASSED

📊 COMPREHENSIVE TEST EXECUTION SUMMARY
================================================================================
⏰ Total Execution Time: 45.2 seconds (0.8 minutes)
📈 Overall Success Rate: 85.7%
```

## 🛠️ Development and Maintenance

### Adding New Tests

1. **Generate Test Cases**: Use MCP tools to generate test case JSON
2. **Create Test Scripts**: Implement test execution scripts following existing patterns
3. **Update Configuration**: Add new test types to `run_all_tests.py`
4. **Update Documentation**: Update this README with new test information

### Test Script Structure

Each test script follows this pattern:

```python
#!/usr/bin/env python3
"""Test Suite Description"""

# Standard imports
import os, sys, json, time, subprocess, logging, traceback
from datetime import datetime
from typing import Dict, List, Any, Optional

# Testing imports  
import requests, pytest
from faker import Faker

# Configuration import
from test_config import config, test_data_generator, enhanced_assert_with_logging

# Test classes with VerboseTestBase inheritance
class TestStoryXXX(VerboseTestBase):
    """Test class documentation"""
    
    def test_tc_xxx_specific_test(self):
        """Individual test method"""
        # Test implementation
        pass

# Test runner for script execution
class TestRunner:
    @staticmethod
    def run_all_xxx_tests():
        """Run all test classes in this script"""
        # Execution logic
        pass

if __name__ == "__main__":
    # Command line execution
    TestRunner.run_all_xxx_tests()
```

### Best Practices

1. **Verbose Logging**: All tests include comprehensive logging
2. **Error Handling**: Graceful handling of connection errors and timeouts
3. **Test Data**: Use generated realistic test data
4. **Assertions**: Enhanced assertions with context for debugging
5. **Documentation**: Clear docstrings and inline comments
6. **Modularity**: Separate test types into focused scripts

## 🔧 Troubleshooting

### Common Issues

#### API Server Not Available
```
ConnectionError: API server not available
```
**Solution**: 
- Start the API server on configured endpoint
- Check `API_BASE_URL` configuration
- Verify network connectivity

#### Timeout Errors
```
TimeoutError: Request timed out after 30s
```
**Solution**:
- Increase `TEST_TIMEOUT` environment variable
- Check API server performance
- Review test complexity

#### Permission Errors
```
PermissionError: Access denied
```
**Solution**:
- Check file permissions in test directory
- Verify write access for log files
- Run with appropriate user permissions

#### Import Errors
```
ImportError: No module named 'requests'
```
**Solution**:
- Install dependencies: `pip install -r requirements.txt`
- Check Python environment and virtual environment activation
- Verify Python version compatibility

### Debug Mode

Enable debug logging by setting log level:

```python
# In test_config.py
setup_test_logging("DEBUG")
```

Or use pytest verbose options:
```bash
pytest run_functional_tests.py -v -s --tb=long
```

### Performance Optimization

For faster test execution:

1. **Parallel Execution**: Use `pytest-xdist`
   ```bash
   pytest -n auto run_functional_tests.py
   ```

2. **Skip Slow Tests**: Use pytest markers
   ```bash
   pytest -m "not slow" run_all_tests.py
   ```

3. **Test Selection**: Run specific test patterns
   ```bash
   pytest -k "test_registration" run_functional_tests.py
   ```

## 📈 CI/CD Integration

### GitHub Actions Example

```yaml
name: E-commerce Test Suite

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        cd jira_test_suite
        pip install -r requirements.txt
    
    - name: Run test suite
      run: |
        cd jira_test_suite
        python run_all_tests.py functional integration security
    
    - name: Upload test results
      uses: actions/upload-artifact@v2
      with:
        name: test-results
        path: jira_test_suite/*_test_results_*.xml
```

### Jenkins Pipeline Example

```groovy
pipeline {
    agent any
    
    stages {
        stage('Setup') {
            steps {
                sh 'cd jira_test_suite && pip install -r requirements.txt'
            }
        }
        
        stage('Functional Tests') {
            steps {
                sh 'cd jira_test_suite && python run_functional_tests.py'
            }
        }
        
        stage('Security Tests') {
            steps {
                sh 'cd jira_test_suite && python run_security_tests.py'
            }
        }
        
        stage('Performance Tests') {
            steps {
                sh 'cd jira_test_suite && python run_performance_tests.py'
            }
        }
    }
    
    post {
        always {
            publishTestResults testResultsPattern: 'jira_test_suite/*_test_results_*.xml'
        }
    }
}
```

## 📚 References

- **Original JIRA Data**: `sample_jira_data.json` - Source user stories and acceptance criteria
- **MCP Integration**: Test cases generated using Model Context Protocol database tools
- **Test Framework**: Built on pytest with custom extensions for e-commerce testing
- **Configuration Management**: Environment-based configuration with sensible defaults

## 📝 License

This test suite is generated automatically from JIRA user stories and is intended for development and testing purposes.

## 🤝 Contributing

When adding new test cases or modifying existing ones:

1. Follow the established test case JSON structure
2. Maintain comprehensive logging and error handling
3. Update documentation and coverage metrics
4. Test changes across different environments
5. Ensure backward compatibility with existing test data

---

**Generated by**: MCP LLM Agent  
**Last Updated**: September 4, 2025  
**Version**: 1.0.0
