#!/usr/bin/env python3
"""
Test Configuration and Utilities
Shared configuration and helper functions for all test types
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from faker import Faker

@dataclass
class TestConfig:
    """Centralized test configuration"""
    
    def __init__(self):
        # API Configuration
        self.api_url = os.getenv("API_BASE_URL", "http://localhost:8000/api")
        self.web_url = os.getenv("WEB_BASE_URL", "http://localhost:3000")
        
        # Timeouts
        self.test_timeout = int(os.getenv("TEST_TIMEOUT", "30"))
        self.selenium_timeout = int(os.getenv("SELENIUM_TIMEOUT", "10"))
        
        # Browser Configuration
        self.headless_browser = os.getenv("HEADLESS", "true").lower() == "true"
        self.browser_type = os.getenv("BROWSER", "chrome")
        
        # Test Data Configuration
        self.test_data_dir = os.path.join(os.path.dirname(__file__), "test_data")
        
        # Email Configuration (for testing)
        self.smtp_server = os.getenv("SMTP_SERVER", "localhost")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.test_email_domain = os.getenv("TEST_EMAIL_DOMAIN", "test.example.com")
        
        # Database Configuration (for integration tests)
        self.db_host = os.getenv("DB_HOST", "localhost")
        self.db_port = int(os.getenv("DB_PORT", "5432"))
        self.db_name = os.getenv("DB_NAME", "ecommerce_test")
        self.db_user = os.getenv("DB_USER", "postgres")
        self.db_password = os.getenv("DB_PASSWORD", "password")
        
        # Performance Test Configuration
        self.load_test_users = int(os.getenv("LOAD_TEST_USERS", "10"))
        self.performance_threshold_ms = int(os.getenv("PERFORMANCE_THRESHOLD_MS", "2000"))
        
        # JIRA API Configuration (for live JIRA integration)
        self.jira_url = os.getenv("JIRA_URL")  # e.g., https://company.atlassian.net
        self.jira_email = os.getenv("JIRA_EMAIL")  # Jira user email
        self.jira_api_token = os.getenv("JIRA_API_TOKEN")  # Jira API token
        self.jira_project_key = os.getenv("JIRA_PROJECT_KEY")  # Default project key
        self.jira_board_id = os.getenv("JIRA_BOARD_ID")  # Default board ID

class TestDataGenerator:
    """Generate realistic test data using Faker"""
    
    def __init__(self):
        self.faker = Faker()
        
    def generate_user_data(self) -> Dict[str, Any]:
        """Generate realistic user registration data"""
        return {
            "email": self.faker.email(),
            "password": "SecurePass123!",
            "first_name": self.faker.first_name(),
            "last_name": self.faker.last_name(),
            "phone": self.faker.phone_number(),
            "date_of_birth": self.faker.date_of_birth(minimum_age=18, maximum_age=80).isoformat(),
            "address": {
                "street": self.faker.street_address(),
                "city": self.faker.city(),
                "state": self.faker.state(),
                "zip_code": self.faker.zipcode(),
                "country": "US"
            }
        }
    
    def generate_product_data(self) -> Dict[str, Any]:
        """Generate realistic product data"""
        categories = ["Electronics", "Clothing", "Books", "Home & Garden", "Sports"]
        return {
            "name": f"{self.faker.catch_phrase()} {self.faker.word().title()}",
            "description": self.faker.text(max_nb_chars=200),
            "price": round(self.faker.random.uniform(10.00, 999.99), 2),
            "category": self.faker.random.choice(categories),
            "sku": self.faker.bothify(text="SKU-####-???"),
            "stock_quantity": self.faker.random.randint(0, 1000),
            "weight": round(self.faker.random.uniform(0.1, 50.0), 2),
            "dimensions": {
                "length": round(self.faker.random.uniform(1, 100), 1),
                "width": round(self.faker.random.uniform(1, 100), 1),
                "height": round(self.faker.random.uniform(1, 100), 1)
            }
        }
    
    def generate_order_data(self) -> Dict[str, Any]:
        """Generate realistic order data"""
        return {
            "order_id": self.faker.uuid4(),
            "total_amount": round(self.faker.random.uniform(20.00, 500.00), 2),
            "shipping_address": {
                "street": self.faker.street_address(),
                "city": self.faker.city(),
                "state": self.faker.state(),
                "zip_code": self.faker.zipcode(),
                "country": "US"
            },
            "payment_method": self.faker.random.choice(["credit_card", "debit_card", "paypal"]),
            "shipping_method": self.faker.random.choice(["standard", "express", "overnight"])
        }
    
    def generate_credit_card_data(self) -> Dict[str, Any]:
        """Generate test credit card data (for testing purposes only)"""
        return {
            "card_number": "4111111111111111",  # Test Visa card
            "expiry_month": self.faker.random.randint(1, 12),
            "expiry_year": self.faker.random.randint(2025, 2030),
            "cvv": "123",
            "cardholder_name": f"{self.faker.first_name()} {self.faker.last_name()}"
        }

class TestDataLoader:
    """Load test case data from JSON files"""
    
    def __init__(self, test_data_dir: str):
        self.test_data_dir = test_data_dir
    
    def load_test_cases(self, test_type: str) -> List[Dict[str, Any]]:
        """Load test cases for a specific test type"""
        file_path = os.path.join(self.test_data_dir, f"{test_type}_test_cases.json")
        
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                return data.get('test_cases', [])
        except FileNotFoundError:
            logging.warning(f"Test data file not found: {file_path}")
            return []
        except json.JSONDecodeError as e:
            logging.error(f"Error parsing test data file {file_path}: {e}")
            return []
    
    def load_all_test_cases(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load all test cases organized by test type"""
        test_types = [
            'functional', 'integration', 'security', 
            'performance', 'ui', 'exploratory', 'bdd'
        ]
        
        all_test_cases = {}
        for test_type in test_types:
            all_test_cases[test_type] = self.load_test_cases(test_type)
        
        return all_test_cases

def setup_test_logging(log_level: str = "INFO") -> logging.Logger:
    """Setup comprehensive logging for test execution"""
    
    # Create formatters for different log levels
    detailed_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s'
    )
    
    simple_formatter = logging.Formatter(
        '%(levelname)s: %(message)s'
    )
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Console handler for INFO and above
    console_handler = logging.StreamHandler()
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

# Global configuration instance
config = TestConfig()
test_data_generator = TestDataGenerator()
test_data_loader = TestDataLoader(config.test_data_dir)

# Setup module-level logging
setup_test_logging()
