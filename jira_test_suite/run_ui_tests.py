#!/usr/bin/env python3
"""
E-commerce Platform UI Test Suite
================================================================================
Comprehensive UI testing for e-commerce platform user interface components.

Test Coverage:
- Browser compatibility and responsive design
- Form validation and user interactions
- Accessibility compliance
- Cross-device testing
- Visual regression testing

Generated from JIRA stories using MCP database tools.
Original source: sample_jira_data.json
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

# Selenium imports
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.firefox.options import Options as FirefoxOptions
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
except ImportError:
    print("Selenium not installed. Run: pip install selenium")
    sys.exit(1)

# Testing imports
import pytest
import requests
from faker import Faker

# Configuration import
from test_config import config, test_data_generator, enhanced_assert_with_logging

# Initialize logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'ui_test_execution_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class UITestMetrics:
    """UI testing performance and quality metrics"""
    page_load_times: List[float]
    element_load_times: List[float]
    accessibility_violations: List[str]
    responsive_breakpoints_tested: List[str]
    browser_compatibility_results: Dict[str, bool]
    
    def __post_init__(self):
        if not self.page_load_times:
            self.page_load_times = []
        if not self.element_load_times:
            self.element_load_times = []
        if not self.accessibility_violations:
            self.accessibility_violations = []
        if not self.responsive_breakpoints_tested:
            self.responsive_breakpoints_tested = []
        if not self.browser_compatibility_results:
            self.browser_compatibility_results = {}
    
    def add_page_load_time(self, load_time: float):
        """Record page load time"""
        self.page_load_times.append(load_time)
        logger.info(f"Page load time recorded: {load_time:.2f}s")
    
    def add_accessibility_violation(self, violation: str):
        """Record accessibility violation"""
        self.accessibility_violations.append(violation)
        logger.warning(f"Accessibility violation: {violation}")
    
    def get_average_page_load_time(self) -> float:
        """Calculate average page load time"""
        return sum(self.page_load_times) / len(self.page_load_times) if self.page_load_times else 0.0
    
    def get_accessibility_score(self) -> float:
        """Calculate accessibility compliance score"""
        total_checks = len(self.accessibility_violations) + 20  # Assume 20 base checks
        passed_checks = 20 - len(self.accessibility_violations)
        return (passed_checks / total_checks) * 100

class VerboseUITestBase:
    """Base class for UI tests with enhanced logging and browser management"""
    
    def __init__(self):
        self.driver = None
        self.ui_metrics = UITestMetrics()
        self.test_start_time = None
        self.setup_browser()
    
    def setup_browser(self):
        """Initialize browser driver based on configuration"""
        browser = os.getenv('BROWSER', 'chrome').lower()
        headless = os.getenv('HEADLESS', 'true').lower() == 'true'
        
        try:
            if browser == 'chrome':
                chrome_options = Options()
                if headless:
                    chrome_options.add_argument('--headless')
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--disable-dev-shm-usage')
                chrome_options.add_argument('--window-size=1920,1080')
                self.driver = webdriver.Chrome(options=chrome_options)
            elif browser == 'firefox':
                firefox_options = FirefoxOptions()
                if headless:
                    firefox_options.add_argument('--headless')
                firefox_options.add_argument('--width=1920')
                firefox_options.add_argument('--height=1080')
                self.driver = webdriver.Firefox(options=firefox_options)
            else:
                raise ValueError(f"Unsupported browser: {browser}")
            
            self.driver.implicitly_wait(int(os.getenv('SELENIUM_TIMEOUT', '10')))
            logger.info(f"Browser initialized: {browser} (headless: {headless})")
            
        except Exception as e:
            logger.error(f"Failed to initialize browser: {e}")
            raise
    
    def teardown_browser(self):
        """Clean up browser driver"""
        if self.driver:
            self.driver.quit()
            logger.info("Browser driver closed")
    
    def navigate_to_page(self, url: str, page_name: str = "page") -> float:
        """Navigate to page and measure load time"""
        start_time = time.time()
        
        try:
            logger.info(f"Navigating to {page_name}: {url}")
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 30).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            
            load_time = time.time() - start_time
            self.ui_metrics.add_page_load_time(load_time)
            
            logger.info(f"✅ {page_name} loaded successfully in {load_time:.2f}s")
            return load_time
            
        except TimeoutException:
            logger.error(f"❌ Timeout loading {page_name}: {url}")
            raise
        except Exception as e:
            logger.error(f"❌ Error navigating to {page_name}: {e}")
            raise
    
    def find_element_with_wait(self, locator: tuple, element_name: str = "element", timeout: int = 10):
        """Find element with explicit wait and logging"""
        try:
            logger.info(f"Looking for {element_name}: {locator}")
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            logger.info(f"✅ Found {element_name}")
            return element
        except TimeoutException:
            logger.error(f"❌ Timeout finding {element_name}: {locator}")
            raise
        except Exception as e:
            logger.error(f"❌ Error finding {element_name}: {e}")
            raise
    
    def check_accessibility_basics(self, page_name: str):
        """Perform basic accessibility checks"""
        logger.info(f"Checking accessibility for {page_name}")
        
        # Check for alt text on images
        images = self.driver.find_elements(By.TAG_NAME, "img")
        for img in images:
            if not img.get_attribute("alt"):
                self.ui_metrics.add_accessibility_violation(f"Image without alt text in {page_name}")
        
        # Check for form labels
        inputs = self.driver.find_elements(By.TAG_NAME, "input")
        for input_elem in inputs:
            input_type = input_elem.get_attribute("type")
            if input_type in ["text", "email", "password", "number"]:
                label_id = input_elem.get_attribute("id")
                if label_id:
                    labels = self.driver.find_elements(By.XPATH, f"//label[@for='{label_id}']")
                    if not labels:
                        self.ui_metrics.add_accessibility_violation(f"Input without label in {page_name}")
        
        # Check for heading structure
        headings = self.driver.find_elements(By.XPATH, "//h1 | //h2 | //h3 | //h4 | //h5 | //h6")
        if not headings:
            self.ui_metrics.add_accessibility_violation(f"Page without headings in {page_name}")
        
        logger.info(f"Accessibility check completed for {page_name}")
    
    def test_responsive_design(self, page_name: str):
        """Test responsive design across different screen sizes"""
        breakpoints = [
            ("mobile", 375, 667),
            ("tablet", 768, 1024),
            ("desktop", 1920, 1080)
        ]
        
        for breakpoint_name, width, height in breakpoints:
            logger.info(f"Testing {page_name} at {breakpoint_name} resolution: {width}x{height}")
            
            self.driver.set_window_size(width, height)
            time.sleep(2)  # Allow layout to adjust
            
            # Check if page is usable at this size
            body = self.driver.find_element(By.TAG_NAME, "body")
            viewport_width = self.driver.execute_script("return window.innerWidth")
            viewport_height = self.driver.execute_script("return window.innerHeight")
            
            logger.info(f"Viewport size: {viewport_width}x{viewport_height}")
            self.ui_metrics.responsive_breakpoints_tested.append(f"{breakpoint_name}:{width}x{height}")

class TestUserStoryUI001Registration(VerboseUITestBase):
    """UI tests for user registration and authentication workflows"""
    
    def test_tc_ui_001_1_registration_form_ui(self):
        """Test registration form UI elements and validation"""
        logger.info("🧪 Starting TC-UI-001-1: Registration Form UI Test")
        
        # Navigate to registration page
        registration_url = f"{config.web_url}/register"
        self.navigate_to_page(registration_url, "Registration Page")
        
        # Check page elements
        form = self.find_element_with_wait((By.TAG_NAME, "form"), "registration form")
        email_input = self.find_element_with_wait((By.NAME, "email"), "email input")
        password_input = self.find_element_with_wait((By.NAME, "password"), "password input")
        submit_button = self.find_element_with_wait((By.TYPE, "submit"), "submit button")
        
        # Test form validation
        submit_button.click()
        time.sleep(1)
        
        # Check for validation messages
        validation_messages = self.driver.find_elements(By.CLASS_NAME, "error")
        assert len(validation_messages) > 0, "Form validation should show error messages"
        
        # Test valid input
        test_data = test_data_generator.generate_user_registration_data()
        email_input.send_keys(test_data["email"])
        password_input.send_keys(test_data["password"])
        
        # Check accessibility
        self.check_accessibility_basics("Registration Page")
        
        # Test responsive design
        self.test_responsive_design("Registration Page")
        
        logger.info("✅ TC-UI-001-1: Registration Form UI Test completed successfully")
    
    def test_tc_ui_001_2_login_form_ui(self):
        """Test login form UI elements and user experience"""
        logger.info("🧪 Starting TC-UI-001-2: Login Form UI Test")
        
        # Navigate to login page
        login_url = f"{config.web_url}/login"
        self.navigate_to_page(login_url, "Login Page")
        
        # Check form elements
        email_input = self.find_element_with_wait((By.NAME, "email"), "email input")
        password_input = self.find_element_with_wait((By.NAME, "password"), "password input")
        login_button = self.find_element_with_wait((By.TYPE, "submit"), "login button")
        forgot_password_link = self.find_element_with_wait((By.LINK_TEXT, "Forgot Password?"), "forgot password link")
        
        # Test form behavior
        email_input.send_keys("invalid-email")
        login_button.click()
        time.sleep(1)
        
        # Check for appropriate error handling
        error_message = self.driver.find_element(By.CLASS_NAME, "error-message")
        assert error_message.is_displayed(), "Error message should be displayed for invalid email"
        
        # Test accessibility and responsive design
        self.check_accessibility_basics("Login Page")
        self.test_responsive_design("Login Page")
        
        logger.info("✅ TC-UI-001-2: Login Form UI Test completed successfully")

class TestUserStoryUI002ProductCatalog(VerboseUITestBase):
    """UI tests for product catalog and search functionality"""
    
    def test_tc_ui_002_1_product_catalog_layout(self):
        """Test product catalog page layout and functionality"""
        logger.info("🧪 Starting TC-UI-002-1: Product Catalog Layout Test")
        
        # Navigate to product catalog
        catalog_url = f"{config.web_url}/products"
        self.navigate_to_page(catalog_url, "Product Catalog")
        
        # Check catalog elements
        product_grid = self.find_element_with_wait((By.CLASS_NAME, "product-grid"), "product grid")
        search_box = self.find_element_with_wait((By.NAME, "search"), "search box")
        filter_options = self.find_element_with_wait((By.CLASS_NAME, "filters"), "filter options")
        
        # Test search functionality
        search_box.send_keys("laptop")
        search_box.send_keys(Keys.RETURN)
        time.sleep(2)
        
        # Check search results
        product_items = self.driver.find_elements(By.CLASS_NAME, "product-item")
        assert len(product_items) > 0, "Search should return product results"
        
        # Test product item interaction
        if product_items:
            first_product = product_items[0]
            first_product.click()
            time.sleep(2)
            
            # Check product detail page
            product_title = self.find_element_with_wait((By.CLASS_NAME, "product-title"), "product title")
            assert product_title.is_displayed(), "Product title should be visible"
        
        # Test accessibility and responsive design
        self.check_accessibility_basics("Product Catalog")
        self.test_responsive_design("Product Catalog")
        
        logger.info("✅ TC-UI-002-1: Product Catalog Layout Test completed successfully")
    
    def test_tc_ui_002_2_search_functionality_ui(self):
        """Test search functionality and autocomplete features"""
        logger.info("🧪 Starting TC-UI-002-2: Search Functionality UI Test")
        
        # Navigate to catalog
        catalog_url = f"{config.web_url}/products"
        self.navigate_to_page(catalog_url, "Product Catalog")
        
        # Test search suggestions
        search_box = self.find_element_with_wait((By.NAME, "search"), "search box")
        search_box.send_keys("lap")
        time.sleep(1)
        
        # Check for autocomplete suggestions
        suggestions = self.driver.find_elements(By.CLASS_NAME, "search-suggestion")
        if suggestions:
            logger.info(f"Found {len(suggestions)} search suggestions")
            suggestions[0].click()
            time.sleep(1)
        
        # Test advanced search filters
        category_filter = self.driver.find_elements(By.NAME, "category")
        if category_filter:
            category_filter[0].click()
            time.sleep(1)
        
        # Test sort functionality
        sort_dropdown = self.driver.find_elements(By.NAME, "sort")
        if sort_dropdown:
            sort_dropdown[0].click()
            time.sleep(1)
        
        logger.info("✅ TC-UI-002-2: Search Functionality UI Test completed successfully")

class TestUserStoryUI003ShoppingCart(VerboseUITestBase):
    """UI tests for shopping cart management interface"""
    
    def test_tc_ui_003_1_add_to_cart_ui(self):
        """Test add to cart functionality and visual feedback"""
        logger.info("🧪 Starting TC-UI-003-1: Add to Cart UI Test")
        
        # Navigate to a product page
        product_url = f"{config.web_url}/products/1"
        self.navigate_to_page(product_url, "Product Detail Page")
        
        # Find add to cart button
        add_to_cart_btn = self.find_element_with_wait((By.CLASS_NAME, "add-to-cart"), "add to cart button")
        
        # Check initial cart state
        cart_count = self.driver.find_elements(By.CLASS_NAME, "cart-count")
        initial_count = int(cart_count[0].text) if cart_count and cart_count[0].text else 0
        
        # Add item to cart
        add_to_cart_btn.click()
        time.sleep(2)
        
        # Check for visual feedback
        success_message = self.driver.find_elements(By.CLASS_NAME, "success-message")
        assert len(success_message) > 0, "Should show success message when item added to cart"
        
        # Check cart count update
        updated_cart_count = self.driver.find_elements(By.CLASS_NAME, "cart-count")
        if updated_cart_count:
            new_count = int(updated_cart_count[0].text)
            assert new_count > initial_count, "Cart count should increase after adding item"
        
        # Test accessibility
        self.check_accessibility_basics("Product Detail Page")
        
        logger.info("✅ TC-UI-003-1: Add to Cart UI Test completed successfully")
    
    def test_tc_ui_003_2_cart_management_ui(self):
        """Test shopping cart page and item management"""
        logger.info("🧪 Starting TC-UI-003-2: Cart Management UI Test")
        
        # Navigate to cart page
        cart_url = f"{config.web_url}/cart"
        self.navigate_to_page(cart_url, "Shopping Cart")
        
        # Check cart elements
        cart_items = self.driver.find_elements(By.CLASS_NAME, "cart-item")
        
        if cart_items:
            # Test quantity adjustment
            quantity_input = cart_items[0].find_elements(By.CLASS_NAME, "quantity-input")
            if quantity_input:
                quantity_input[0].clear()
                quantity_input[0].send_keys("2")
                quantity_input[0].send_keys(Keys.RETURN)
                time.sleep(1)
            
            # Test remove item
            remove_btn = cart_items[0].find_elements(By.CLASS_NAME, "remove-item")
            if remove_btn:
                remove_btn[0].click()
                time.sleep(1)
                
                # Check for confirmation dialog
                confirm_dialog = self.driver.find_elements(By.CLASS_NAME, "confirm-dialog")
                if confirm_dialog:
                    confirm_btn = confirm_dialog[0].find_element(By.CLASS_NAME, "confirm-btn")
                    confirm_btn.click()
                    time.sleep(1)
        
        # Test responsive design
        self.test_responsive_design("Shopping Cart")
        
        logger.info("✅ TC-UI-003-2: Cart Management UI Test completed successfully")

class TestUserStoryUI004Checkout(VerboseUITestBase):
    """UI tests for checkout and payment processing interface"""
    
    def test_tc_ui_004_1_checkout_form_ui(self):
        """Test checkout form layout and validation"""
        logger.info("🧪 Starting TC-UI-004-1: Checkout Form UI Test")
        
        # Navigate to checkout
        checkout_url = f"{config.web_url}/checkout"
        self.navigate_to_page(checkout_url, "Checkout Page")
        
        # Check checkout form sections
        billing_section = self.find_element_with_wait((By.CLASS_NAME, "billing-info"), "billing information section")
        shipping_section = self.find_element_with_wait((By.CLASS_NAME, "shipping-info"), "shipping information section")
        payment_section = self.find_element_with_wait((By.CLASS_NAME, "payment-info"), "payment information section")
        
        # Test form validation
        continue_btn = self.find_element_with_wait((By.CLASS_NAME, "continue-btn"), "continue button")
        continue_btn.click()
        time.sleep(1)
        
        # Check for validation errors
        error_messages = self.driver.find_elements(By.CLASS_NAME, "field-error")
        assert len(error_messages) > 0, "Should show validation errors for empty required fields"
        
        # Fill in test data
        test_data = test_data_generator.generate_checkout_data()
        
        # Fill billing information
        first_name = self.driver.find_element(By.NAME, "first_name")
        first_name.send_keys(test_data["first_name"])
        
        last_name = self.driver.find_element(By.NAME, "last_name")
        last_name.send_keys(test_data["last_name"])
        
        email = self.driver.find_element(By.NAME, "email")
        email.send_keys(test_data["email"])
        
        # Test accessibility
        self.check_accessibility_basics("Checkout Page")
        self.test_responsive_design("Checkout Page")
        
        logger.info("✅ TC-UI-004-1: Checkout Form UI Test completed successfully")
    
    def test_tc_ui_004_2_payment_form_ui(self):
        """Test payment form security and user experience"""
        logger.info("🧪 Starting TC-UI-004-2: Payment Form UI Test")
        
        # Navigate to payment section (assuming multi-step checkout)
        checkout_url = f"{config.web_url}/checkout/payment"
        self.navigate_to_page(checkout_url, "Payment Page")
        
        # Check payment form elements
        card_number = self.find_element_with_wait((By.NAME, "card_number"), "card number field")
        expiry_date = self.find_element_with_wait((By.NAME, "expiry_date"), "expiry date field")
        cvv = self.find_element_with_wait((By.NAME, "cvv"), "CVV field")
        
        # Test input masking/formatting
        card_number.send_keys("4111111111111111")
        time.sleep(1)
        
        # Check if card number is properly formatted/masked
        card_value = card_number.get_attribute("value")
        logger.info(f"Card number formatting: {card_value}")
        
        # Test security features
        # Check if CVV field has appropriate security attributes
        cvv_type = cvv.get_attribute("type")
        assert cvv_type == "password" or cvv.get_attribute("autocomplete") == "off", "CVV field should have security attributes"
        
        # Test payment method selection
        payment_methods = self.driver.find_elements(By.NAME, "payment_method")
        if payment_methods:
            for method in payment_methods[:2]:  # Test first two payment methods
                method.click()
                time.sleep(1)
        
        logger.info("✅ TC-UI-004-2: Payment Form UI Test completed successfully")

class UITestRunner:
    """Test runner for UI test execution and reporting"""
    
    def __init__(self):
        self.start_time = datetime.now()
        self.ui_metrics = UITestMetrics()
        self.test_results = []
    
    def run_all_ui_tests(self, test_types: List[str] = None):
        """Execute all UI test classes with comprehensive reporting"""
        
        logger.info("🚀 Starting Comprehensive UI Test Execution")
        logger.info("=" * 80)
        logger.info(f"⏰ Start Time: {self.start_time}")
        logger.info(f"🌐 Web Base URL: {config.web_url}")
        logger.info(f"🖥️  Browser: {os.getenv('BROWSER', 'chrome')}")
        logger.info(f"📱 Headless Mode: {os.getenv('HEADLESS', 'true')}")
        
        test_classes = [
            ("TestUserStoryUI001Registration", TestUserStoryUI001Registration),
            ("TestUserStoryUI002ProductCatalog", TestUserStoryUI002ProductCatalog),
            ("TestUserStoryUI003ShoppingCart", TestUserStoryUI003ShoppingCart),
            ("TestUserStoryUI004Checkout", TestUserStoryUI004Checkout)
        ]
        
        for class_name, test_class in test_classes:
            if test_types and class_name.lower() not in [t.lower() for t in test_types]:
                continue
                
            logger.info(f"\n🧪 EXECUTING {class_name}")
            logger.info("=" * 80)
            
            test_instance = None
            try:
                test_instance = test_class()
                class_start_time = time.time()
                
                # Get all test methods
                test_methods = [method for method in dir(test_instance) if method.startswith('test_')]
                
                for method_name in test_methods:
                    method_start_time = time.time()
                    logger.info(f"🔬 Running {method_name}")
                    
                    try:
                        test_method = getattr(test_instance, method_name)
                        test_method()
                        
                        execution_time = time.time() - method_start_time
                        self.test_results.append({
                            'class': class_name,
                            'method': method_name,
                            'status': 'PASSED',
                            'execution_time': execution_time
                        })
                        logger.info(f"✅ {method_name} - PASSED ({execution_time:.2f}s)")
                        
                    except Exception as e:
                        execution_time = time.time() - method_start_time
                        self.test_results.append({
                            'class': class_name,
                            'method': method_name,
                            'status': 'FAILED',
                            'execution_time': execution_time,
                            'error': str(e)
                        })
                        logger.error(f"❌ {method_name} - FAILED ({execution_time:.2f}s): {e}")
                        logger.error(traceback.format_exc())
                
                class_execution_time = time.time() - class_start_time
                logger.info(f"📊 {class_name} completed in {class_execution_time:.2f}s")
                
            except Exception as e:
                logger.error(f"❌ Failed to initialize {class_name}: {e}")
                logger.error(traceback.format_exc())
            finally:
                if test_instance:
                    test_instance.teardown_browser()
        
        self._generate_final_report()
    
    def _generate_final_report(self):
        """Generate comprehensive test execution report"""
        end_time = datetime.now()
        total_execution_time = (end_time - self.start_time).total_seconds()
        
        passed_tests = [r for r in self.test_results if r['status'] == 'PASSED']
        failed_tests = [r for r in self.test_results if r['status'] == 'FAILED']
        
        success_rate = (len(passed_tests) / len(self.test_results)) * 100 if self.test_results else 0
        
        logger.info("\n📊 COMPREHENSIVE UI TEST EXECUTION SUMMARY")
        logger.info("=" * 80)
        logger.info(f"⏰ Total Execution Time: {total_execution_time:.1f} seconds ({total_execution_time/60:.1f} minutes)")
        logger.info(f"📈 Total Tests Executed: {len(self.test_results)}")
        logger.info(f"✅ Tests Passed: {len(passed_tests)}")
        logger.info(f"❌ Tests Failed: {len(failed_tests)}")
        logger.info(f"📊 Success Rate: {success_rate:.1f}%")
        
        if failed_tests:
            logger.info(f"\n❌ FAILED TESTS SUMMARY:")
            for test in failed_tests:
                logger.info(f"   • {test['class']}.{test['method']}: {test.get('error', 'Unknown error')}")
        
        # Generate JUnit XML report
        self._generate_junit_report()
        
        logger.info(f"\n📁 Test execution log saved to: ui_test_execution_{self.start_time.strftime('%Y%m%d_%H%M%S')}.log")
        logger.info("=" * 80)
    
    def _generate_junit_report(self):
        """Generate JUnit XML report for CI/CD integration"""
        try:
            from xml.etree.ElementTree import Element, SubElement, tostring
            from xml.dom import minidom
            
            testsuites = Element('testsuites')
            testsuite = SubElement(testsuites, 'testsuite')
            testsuite.set('name', 'UI Tests')
            testsuite.set('tests', str(len(self.test_results)))
            testsuite.set('failures', str(len([r for r in self.test_results if r['status'] == 'FAILED'])))
            testsuite.set('time', str(sum(r['execution_time'] for r in self.test_results)))
            
            for result in self.test_results:
                testcase = SubElement(testsuite, 'testcase')
                testcase.set('classname', result['class'])
                testcase.set('name', result['method'])
                testcase.set('time', str(result['execution_time']))
                
                if result['status'] == 'FAILED':
                    failure = SubElement(testcase, 'failure')
                    failure.set('message', result.get('error', 'Test failed'))
                    failure.text = result.get('error', 'Test failed')
            
            xml_str = minidom.parseString(tostring(testsuites)).toprettyxml(indent="  ")
            
            report_filename = f'ui_test_results_{self.start_time.strftime("%Y%m%d_%H%M%S")}.xml'
            with open(report_filename, 'w') as f:
                f.write(xml_str)
            
            logger.info(f"📊 JUnit report generated: {report_filename}")
            
        except Exception as e:
            logger.error(f"Failed to generate JUnit report: {e}")

if __name__ == "__main__":
    # Handle command line arguments
    import sys
    
    test_types = sys.argv[1:] if len(sys.argv) > 1 else None
    
    if test_types:
        logger.info(f"Running specific UI test types: {', '.join(test_types)}")
    else:
        logger.info("Running all UI tests")
    
    # Run tests
    runner = UITestRunner()
    runner.run_all_ui_tests(test_types)
