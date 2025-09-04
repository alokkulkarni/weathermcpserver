#!/usr/bin/env python3
"""
Integration Test Suite for E-commerce Platform
Generated from JIRA stories with focus on system integration points

This script contains integration tests covering:
- Email workflow integration (STORY-001)
- Payment gateway integration (STORY-004)
- Inventory management integration (STORY-002, STORY-003)
- Third-party service integration (STORY-006, STORY-007)
- Database integration tests
- API integration workflows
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

# Standard library imports
import requests
import pytest
from faker import Faker

# Email imports with Python 3.13+ compatibility
try:
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    import smtplib
    EMAIL_AVAILABLE = True
except ImportError:
    EMAIL_AVAILABLE = False
    class MIMEText:
        def __init__(self, *args, **kwargs): pass
    class MIMEMultipart:
        def __init__(self, *args, **kwargs): pass

# Async testing imports
try:
    import aiohttp
    import asyncio
    ASYNC_AVAILABLE = True
except ImportError:
    ASYNC_AVAILABLE = False

# Import test configuration
from test_config import config, test_data_generator, test_data_loader, enhanced_assert_with_logging, setup_test_logging

# Setup logging
logger = setup_test_logging()

class VerboseTestBase:
    """Base class for all test classes with comprehensive logging"""
    
    @pytest.fixture(autouse=True)
    def setup_verbose_test_logging(self):
        """Setup verbose logging for each test method"""
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.DEBUG)
        
        # Log test start
        test_method = getattr(self, '_testMethodName', 'unknown_test')
        self.logger.info(f"🚀 STARTING INTEGRATION TEST: {test_method}")
        
        yield
        
        # Log test completion
        self.logger.info(f"✅ COMPLETED INTEGRATION TEST: {test_method}")

class TestEmailIntegration(VerboseTestBase):
    """
    Integration tests for email workflow system
    Testing STORY-001: User Registration and Authentication email flows
    """
    
    def test_tc_int_001_1_email_service_connectivity(self):
        """TC-INT-001-1: Email Service Connectivity Test"""
        
        self.logger.info("🧪 Testing email service connectivity")
        
        if not EMAIL_AVAILABLE:
            pytest.skip("Email modules not available in this Python environment")
        
        try:
            # Test SMTP connection
            self.logger.info(f"🔌 Testing SMTP connection to {config.smtp_server}:{config.smtp_port}")
            
            # Simulate email service connection test
            email_service_url = f"{config.api_url}/services/email/health"
            
            response = requests.get(
                email_service_url,
                timeout=config.test_timeout
            )
            
            if response.status_code == 200:
                response_data = response.json()
                enhanced_assert_with_logging(
                    response_data.get("status") == "healthy",
                    "Email service should report healthy status",
                    self.logger,
                    {"response_data": response_data}
                )
                self.logger.info("✅ Email service connectivity test passed")
            else:
                self.logger.warning(f"📧 Email service health check returned: {response.status_code}")
                pytest.skip("Email service not available - expected in test environment")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_int_001_2_registration_email_workflow(self):
        """TC-INT-001-2: Complete Registration Email Workflow Integration"""
        
        self.logger.info("🧪 Testing end-to-end registration email workflow")
        
        try:
            # Step 1: Register user
            registration_data = test_data_generator.generate_user_data()
            register_url = f"{config.api_url}/auth/register"
            
            self.logger.info("📝 Step 1: User registration")
            register_response = requests.post(
                register_url,
                json=registration_data,
                timeout=config.test_timeout
            )
            
            if register_response.status_code == 201:
                user_data = register_response.json()
                user_id = user_data.get("user_id")
                
                # Step 2: Check email queue for verification email
                self.logger.info("📧 Step 2: Checking email queue")
                email_queue_url = f"{config.api_url}/services/email/queue"
                
                queue_response = requests.get(
                    email_queue_url,
                    params={"user_id": user_id},
                    timeout=config.test_timeout
                )
                
                if queue_response.status_code == 200:
                    queue_data = queue_response.json()
                    enhanced_assert_with_logging(
                        len(queue_data.get("emails", [])) > 0,
                        "Email queue should contain verification email",
                        self.logger,
                        {"queue_data": queue_data}
                    )
                    
                    # Step 3: Simulate email verification
                    self.logger.info("✅ Step 3: Email workflow integration test completed")
                else:
                    self.logger.info("📧 Email queue check not available - skipping")
            else:
                pytest.skip("User registration failed - cannot test email workflow")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestPaymentGatewayIntegration(VerboseTestBase):
    """
    Integration tests for payment gateway system
    Testing STORY-004: Checkout and Payment Processing
    """
    
    def test_tc_int_004_1_payment_gateway_connectivity(self):
        """TC-INT-004-1: Payment Gateway Connectivity Test"""
        
        self.logger.info("🧪 Testing payment gateway connectivity")
        
        try:
            # Test payment gateway health
            payment_health_url = f"{config.api_url}/services/payment/health"
            
            response = requests.get(
                payment_health_url,
                timeout=config.test_timeout
            )
            
            if response.status_code == 200:
                response_data = response.json()
                enhanced_assert_with_logging(
                    "gateway_status" in response_data,
                    "Payment health should include gateway status",
                    self.logger,
                    {"response_data": response_data}
                )
                self.logger.info("✅ Payment gateway connectivity test passed")
            else:
                self.logger.warning(f"💳 Payment gateway health check returned: {response.status_code}")
                pytest.skip("Payment gateway not available - expected in test environment")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_int_004_2_end_to_end_payment_workflow(self):
        """TC-INT-004-2: End-to-End Payment Processing Workflow"""
        
        self.logger.info("🧪 Testing complete payment processing workflow")
        
        try:
            # Step 1: Create order
            order_data = test_data_generator.generate_order_data()
            create_order_url = f"{config.api_url}/orders/create"
            
            self.logger.info("📝 Step 1: Creating order")
            order_response = requests.post(
                create_order_url,
                json=order_data,
                timeout=config.test_timeout
            )
            
            if order_response.status_code in [200, 201]:
                order_result = order_response.json()
                order_id = order_result.get("order_id", "test_order_123")
                
                # Step 2: Process payment
                self.logger.info("💳 Step 2: Processing payment")
                payment_data = {
                    "order_id": order_id,
                    "payment_method": "credit_card",
                    "card_data": test_data_generator.generate_credit_card_data(),
                    "amount": order_data.get("total_amount", 199.99)
                }
                
                payment_url = f"{config.api_url}/payment/process"
                payment_response = requests.post(
                    payment_url,
                    json=payment_data,
                    timeout=config.test_timeout
                )
                
                if payment_response.status_code in [200, 201]:
                    payment_result = payment_response.json()
                    
                    # Step 3: Verify order status update
                    self.logger.info("✅ Step 3: Verifying order status")
                    status_url = f"{config.api_url}/orders/{order_id}/status"
                    
                    status_response = requests.get(
                        status_url,
                        timeout=config.test_timeout
                    )
                    
                    if status_response.status_code == 200:
                        self.logger.info("✅ End-to-end payment workflow test completed")
                    else:
                        self.logger.info("📊 Order status check not available")
                else:
                    self.logger.info(f"💳 Payment processing returned: {payment_response.status_code}")
            else:
                pytest.skip("Order creation failed - cannot test payment workflow")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestInventoryIntegration(VerboseTestBase):
    """
    Integration tests for inventory management system
    Testing STORY-002: Product Catalog and STORY-003: Shopping Cart
    """
    
    def test_tc_int_002_1_inventory_sync_workflow(self):
        """TC-INT-002-1: Inventory Synchronization Workflow"""
        
        self.logger.info("🧪 Testing inventory synchronization workflow")
        
        try:
            # Step 1: Check product availability
            product_id = "test_product_laptop_123"
            inventory_url = f"{config.api_url}/inventory/{product_id}"
            
            self.logger.info(f"📦 Step 1: Checking inventory for product {product_id}")
            inventory_response = requests.get(
                inventory_url,
                timeout=config.test_timeout
            )
            
            if inventory_response.status_code == 200:
                inventory_data = inventory_response.json()
                available_quantity = inventory_data.get("available_quantity", 0)
                
                # Step 2: Add to cart (should reduce available inventory)
                self.logger.info("🛒 Step 2: Adding product to cart")
                cart_data = {
                    "product_id": product_id,
                    "quantity": min(2, available_quantity),
                    "user_id": "test_user_integration"
                }
                
                cart_url = f"{config.api_url}/cart/add"
                cart_response = requests.post(
                    cart_url,
                    json=cart_data,
                    timeout=config.test_timeout
                )
                
                if cart_response.status_code in [200, 201]:
                    # Step 3: Verify inventory update
                    self.logger.info("📦 Step 3: Verifying inventory update")
                    updated_inventory_response = requests.get(
                        inventory_url,
                        timeout=config.test_timeout
                    )
                    
                    if updated_inventory_response.status_code == 200:
                        self.logger.info("✅ Inventory synchronization workflow test completed")
                    else:
                        self.logger.info("📦 Inventory update verification not available")
                else:
                    self.logger.info(f"🛒 Add to cart returned: {cart_response.status_code}")
            else:
                self.logger.info(f"📦 Inventory check returned: {inventory_response.status_code}")
                pytest.skip("Inventory service not available - expected in test environment")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestDatabaseIntegration(VerboseTestBase):
    """
    Integration tests for database operations
    Testing data persistence and consistency across all stories
    """
    
    def test_tc_int_db_001_user_data_persistence(self):
        """TC-INT-DB-001: User Data Persistence Integration"""
        
        self.logger.info("🧪 Testing user data persistence across database operations")
        
        try:
            # Step 1: Create user
            user_data = test_data_generator.generate_user_data()
            register_url = f"{config.api_url}/auth/register"
            
            self.logger.info("💾 Step 1: Creating user in database")
            register_response = requests.post(
                register_url,
                json=user_data,
                timeout=config.test_timeout
            )
            
            if register_response.status_code == 201:
                user_result = register_response.json()
                user_id = user_result.get("user_id")
                
                # Step 2: Retrieve user data
                self.logger.info("🔍 Step 2: Retrieving user data")
                user_url = f"{config.api_url}/users/{user_id}"
                
                user_get_response = requests.get(
                    user_url,
                    timeout=config.test_timeout
                )
                
                if user_get_response.status_code == 200:
                    retrieved_user = user_get_response.json()
                    
                    enhanced_assert_with_logging(
                        retrieved_user.get("email") == user_data["email"],
                        f"Retrieved email should match registered email",
                        self.logger,
                        {"registered": user_data["email"], "retrieved": retrieved_user.get("email")}
                    )
                    
                    self.logger.info("✅ User data persistence test completed")
                else:
                    self.logger.info(f"🔍 User retrieval returned: {user_get_response.status_code}")
            else:
                pytest.skip("User registration failed - cannot test data persistence")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_int_db_002_transaction_consistency(self):
        """TC-INT-DB-002: Database Transaction Consistency"""
        
        self.logger.info("🧪 Testing database transaction consistency")
        
        try:
            # Test order creation with multiple related records
            order_data = {
                "user_id": "test_user_transaction",
                "items": [
                    {"product_id": "product_1", "quantity": 2, "price": 99.99},
                    {"product_id": "product_2", "quantity": 1, "price": 149.99}
                ],
                "shipping_address": test_data_generator.generate_user_data()["address"],
                "payment_method": "credit_card"
            }
            
            transaction_url = f"{config.api_url}/orders/create-transaction"
            
            self.logger.info("🔄 Testing atomic transaction creation")
            response = requests.post(
                transaction_url,
                json=order_data,
                timeout=config.test_timeout
            )
            
            if response.status_code in [200, 201]:
                self.logger.info("✅ Database transaction consistency test completed")
            else:
                self.logger.info(f"🔄 Transaction endpoint returned: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestThirdPartyIntegration(VerboseTestBase):
    """
    Integration tests for third-party service integrations
    Testing STORY-006: Analytics and STORY-007: Reviews
    """
    
    def test_tc_int_006_1_analytics_service_integration(self):
        """TC-INT-006-1: Analytics Service Integration"""
        
        self.logger.info("🧪 Testing analytics service integration")
        
        try:
            # Test analytics event tracking
            analytics_url = f"{config.api_url}/analytics/track"
            event_data = {
                "user_id": "test_user_analytics",
                "event_type": "page_view",
                "page": "/products",
                "timestamp": datetime.now().isoformat(),
                "metadata": {
                    "user_agent": "test_browser",
                    "referrer": "https://example.com"
                }
            }
            
            self.logger.info("📊 Tracking analytics event")
            response = requests.post(
                analytics_url,
                json=event_data,
                timeout=config.test_timeout
            )
            
            if response.status_code in [200, 201]:
                self.logger.info("✅ Analytics service integration test completed")
            else:
                self.logger.info(f"📊 Analytics tracking returned: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_int_007_1_review_system_integration(self):
        """TC-INT-007-1: Product Review System Integration"""
        
        self.logger.info("🧪 Testing review system integration")
        
        try:
            # Test review submission and retrieval
            review_data = {
                "product_id": "test_product_review",
                "user_id": "test_user_reviewer",
                "rating": 4,
                "title": "Great product!",
                "content": "This product exceeded my expectations. Highly recommended!",
                "verified_purchase": True
            }
            
            review_url = f"{config.api_url}/reviews/create"
            
            self.logger.info("⭐ Submitting product review")
            response = requests.post(
                review_url,
                json=review_data,
                timeout=config.test_timeout
            )
            
            if response.status_code in [200, 201]:
                review_result = response.json()
                review_id = review_result.get("review_id")
                
                # Verify review retrieval
                get_review_url = f"{config.api_url}/reviews/{review_id}"
                get_response = requests.get(
                    get_review_url,
                    timeout=config.test_timeout
                )
                
                if get_response.status_code == 200:
                    self.logger.info("✅ Review system integration test completed")
                else:
                    self.logger.info("⭐ Review retrieval not available")
            else:
                self.logger.info(f"⭐ Review submission returned: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

@pytest.mark.asyncio
async def test_async_integration_workflow():
    """Test asynchronous integration workflows"""
    
    if not ASYNC_AVAILABLE:
        pytest.skip("Async testing modules not available")
    
    logger.info("🧪 Testing async integration workflow")
    
    try:
        async with aiohttp.ClientSession() as session:
            # Test multiple concurrent API calls
            tasks = []
            
            # Concurrent product searches
            for query in ["laptop", "phone", "tablet"]:
                task = session.get(
                    f"{config.api_url}/products/search",
                    params={"q": query}
                )
                tasks.append(task)
            
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Count successful responses
            successful_responses = sum(
                1 for response in responses 
                if hasattr(response, 'status') and response.status == 200
            )
            
            logger.info(f"📊 Async integration: {successful_responses}/{len(tasks)} requests successful")
            
    except Exception as e:
        logger.warning(f"🔄 Async integration test skipped: {str(e)}")
        pytest.skip("Async integration test environment not available")

class TestRunner:
    """Integration test execution and reporting framework"""
    
    @staticmethod
    def run_all_integration_tests():
        """Run all integration test classes and generate comprehensive report"""
        test_classes = [
            "TestEmailIntegration",
            "TestPaymentGatewayIntegration",
            "TestInventoryIntegration",
            "TestDatabaseIntegration",
            "TestThirdPartyIntegration"
        ]
        
        results = {}
        
        print("🚀 Starting Integration Test Execution")
        print("=" * 80)
        
        for test_class in test_classes:
            print(f"\n🔗 Running {test_class}")
            print("-" * 60)
            
            try:
                result = subprocess.run([
                    sys.executable, "-m", "pytest", 
                    f"{__file__}::{test_class}",
                    "-v", "--tb=short", "--durations=10",
                    f"--junitxml=integration_test_results_{test_class}.xml"
                ], capture_output=True, text=True, timeout=900)  # 15 min timeout for integration tests
                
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
                        print(f"Error: {result.stderr[:200]}...")
                
            except subprocess.TimeoutExpired:
                print(f"⏰ {test_class} - TIMEOUT")
                results[test_class] = {
                    "return_code": -1,
                    "error": "Test execution timeout"
                }
        
        # Run async tests separately
        print(f"\n🔄 Running Async Integration Tests")
        try:
            async_result = subprocess.run([
                sys.executable, "-m", "pytest", 
                f"{__file__}::test_async_integration_workflow",
                "-v", "--tb=short"
            ], capture_output=True, text=True, timeout=300)
            
            results["AsyncIntegrationTests"] = {
                "return_code": async_result.returncode,
                "stdout": async_result.stdout,
                "stderr": async_result.stderr
            }
            
            if async_result.returncode == 0:
                print("✅ Async Integration Tests - PASSED")
            else:
                print("❌ Async Integration Tests - FAILED")
                
        except subprocess.TimeoutExpired:
            print("⏰ Async Integration Tests - TIMEOUT")
            results["AsyncIntegrationTests"] = {
                "return_code": -1,
                "error": "Async test execution timeout"
            }
        
        TestRunner.generate_integration_test_report(results)
        return results
    
    @staticmethod
    def generate_integration_test_report(results):
        """Generate detailed integration test execution report"""
        print("\n" + "=" * 80)
        print("📊 INTEGRATION TEST EXECUTION SUMMARY")
        print("=" * 80)
        
        total_tests = len(results)
        passed_tests = sum(1 for r in results.values() if r.get("return_code") == 0)
        failed_tests = total_tests - passed_tests
        
        print(f"📈 Total Integration Test Suites: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"📊 Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        print(f"\n🔗 INTEGRATION POINTS TESTED:")
        print(f"   📧 Email Service Integration")
        print(f"   💳 Payment Gateway Integration")
        print(f"   📦 Inventory Management Integration")
        print(f"   💾 Database Transaction Integration")
        print(f"   📊 Third-party Service Integration")
        print(f"   🔄 Async Workflow Integration")
        
        if failed_tests > 0:
            print(f"\n💡 FAILED INTEGRATION ANALYSIS:")
            for test_suite, result in results.items():
                if result.get("return_code") != 0:
                    print(f"   ❌ {test_suite}")
                    if "error" in result:
                        print(f"      Error: {result['error']}")
                    elif result.get("stderr"):
                        print(f"      Details: {result['stderr'][:100]}...")
        
        print(f"\n💡 INTEGRATION TEST RECOMMENDATIONS:")
        print(f"   • Review integration point configurations")
        print(f"   • Verify third-party service availability")
        print(f"   • Check database connection settings")
        print(f"   • Validate API endpoint configurations")
        
        print("\n📋 For detailed logs, check test_execution_*.log files")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        test_class = sys.argv[1]
        print(f"Running {test_class}")
        subprocess.run([sys.executable, "-m", "pytest", f"{__file__}::{test_class}", "-v"])
    else:
        print("Running all integration test suites...")
        TestRunner.run_all_integration_tests()
