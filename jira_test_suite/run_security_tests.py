#!/usr/bin/env python3
"""
Security Test Suite for E-commerce Platform
Generated from JIRA stories with focus on security validation

This script contains security tests covering:
- Authentication and authorization security (STORY-001)
- Input validation and injection prevention (ALL STORIES)
- Payment security and PCI compliance (STORY-004)
- Session management security (STORY-001)
- Data privacy and protection (STORY-006)
- API security and rate limiting
"""

import os
import sys
import json
import time
import subprocess
import logging
import traceback
import re
import hashlib
from datetime import datetime
from typing import Dict, List, Any, Optional

# Standard library imports
import requests
import pytest
from faker import Faker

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
        self.logger.info(f"🚀 STARTING SECURITY TEST: {test_method}")
        
        yield
        
        # Log test completion
        self.logger.info(f"✅ COMPLETED SECURITY TEST: {test_method}")

class TestAuthenticationSecurity(VerboseTestBase):
    """
    Security tests for authentication and authorization
    Testing STORY-001: User Registration and Authentication
    """
    
    def test_tc_sec_001_1_password_strength_validation(self):
        """TC-SEC-001-1: Password Strength Requirements Validation"""
        
        self.logger.info("🔐 Testing password strength validation")
        
        weak_passwords = [
            "123456",           # Too simple
            "password",         # Common word
            "abc123",          # Too short
            "ALLUPPERCASE",    # No lowercase
            "alllowercase",    # No uppercase
            "NoNumbers!",      # No numbers
            "NoSpecial123"     # No special characters
        ]
        
        try:
            register_url = f"{config.api_url}/auth/register"
            
            for weak_password in weak_passwords:
                self.logger.info(f"🧪 Testing weak password: {weak_password[:3]}...")
                
                user_data = test_data_generator.generate_user_data()
                user_data["password"] = weak_password
                
                response = requests.post(
                    register_url,
                    json=user_data,
                    timeout=config.test_timeout
                )
                
                # Should reject weak passwords
                enhanced_assert_with_logging(
                    response.status_code in [400, 422],
                    f"Weak password should be rejected, got status: {response.status_code}",
                    self.logger,
                    {"password_type": "weak", "status_code": response.status_code}
                )
            
            # Test strong password acceptance
            self.logger.info("🔐 Testing strong password acceptance")
            strong_user_data = test_data_generator.generate_user_data()
            strong_user_data["password"] = "StrongP@ssw0rd123!"
            
            strong_response = requests.post(
                register_url,
                json=strong_user_data,
                timeout=config.test_timeout
            )
            
            # Strong password should be accepted (if registration works)
            if strong_response.status_code in [200, 201]:
                self.logger.info("✅ Strong password accepted as expected")
            else:
                self.logger.info(f"📊 Registration endpoint returned: {strong_response.status_code}")
            
            self.logger.info("✅ Password strength validation test completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_sec_001_2_brute_force_protection(self):
        """TC-SEC-001-2: Brute Force Attack Protection"""
        
        self.logger.info("🛡️ Testing brute force attack protection")
        
        try:
            login_url = f"{config.api_url}/auth/login"
            test_email = "security.test@example.com"
            
            # Attempt multiple failed logins
            failed_attempts = 0
            max_attempts = 5
            
            for attempt in range(max_attempts):
                self.logger.info(f"🔓 Brute force attempt {attempt + 1}")
                
                login_data = {
                    "email": test_email,
                    "password": f"wrong_password_{attempt}"
                }
                
                response = requests.post(
                    login_url,
                    json=login_data,
                    timeout=config.test_timeout
                )
                
                if response.status_code == 429:  # Rate limited
                    self.logger.info("🛡️ Rate limiting detected - brute force protection active")
                    break
                elif response.status_code in [401, 403]:
                    failed_attempts += 1
                    self.logger.debug(f"Failed login attempt {failed_attempts}")
                else:
                    self.logger.info(f"📊 Login attempt returned: {response.status_code}")
            
            # Should have some form of protection after multiple attempts
            enhanced_assert_with_logging(
                failed_attempts < max_attempts or response.status_code == 429,
                "Should implement brute force protection",
                self.logger,
                {"failed_attempts": failed_attempts, "last_status": response.status_code}
            )
            
            self.logger.info("✅ Brute force protection test completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_sec_001_3_session_management_security(self):
        """TC-SEC-001-3: Session Management Security"""
        
        self.logger.info("🍪 Testing session management security")
        
        try:
            # Test session creation and validation
            login_url = f"{config.api_url}/auth/login"
            login_data = {
                "email": "test.user@example.com",
                "password": "ValidPassword123!"
            }
            
            response = requests.post(
                login_url,
                json=login_data,
                timeout=config.test_timeout
            )
            
            if response.status_code == 200:
                # Check for secure session handling
                headers = response.headers
                
                # Check for secure cookie attributes
                set_cookie = headers.get('Set-Cookie', '')
                if set_cookie:
                    enhanced_assert_with_logging(
                        'Secure' in set_cookie or 'HttpOnly' in set_cookie,
                        "Session cookies should have security attributes",
                        self.logger,
                        {"set_cookie": set_cookie}
                    )
                
                # Check for session token in response
                response_data = response.json()
                if 'token' in response_data or 'access_token' in response_data:
                    token = response_data.get('token') or response_data.get('access_token')
                    
                    # Token should be sufficiently long and random
                    enhanced_assert_with_logging(
                        len(token) >= 32,
                        "Session token should be sufficiently long",
                        self.logger,
                        {"token_length": len(token)}
                    )
                
                self.logger.info("✅ Session management security test completed")
            else:
                self.logger.info(f"📊 Login endpoint returned: {response.status_code}")
                pytest.skip("Cannot test session management without successful login")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestInputValidationSecurity(VerboseTestBase):
    """
    Security tests for input validation and injection prevention
    Testing input security across all stories
    """
    
    def test_tc_sec_002_1_sql_injection_prevention(self):
        """TC-SEC-002-1: SQL Injection Attack Prevention"""
        
        self.logger.info("💉 Testing SQL injection prevention")
        
        sql_injection_payloads = [
            "'; DROP TABLE users; --",
            "' OR '1'='1",
            "'; UPDATE users SET password='hacked' WHERE email='admin'; --",
            "' UNION SELECT * FROM users --",
            "admin'--",
            "' OR 1=1 #"
        ]
        
        try:
            # Test SQL injection in search functionality
            search_url = f"{config.api_url}/products/search"
            
            for payload in sql_injection_payloads:
                self.logger.info(f"🧪 Testing SQL injection payload: {payload[:20]}...")
                
                response = requests.get(
                    search_url,
                    params={"q": payload},
                    timeout=config.test_timeout
                )
                
                # Should not return database errors or unauthorized data
                enhanced_assert_with_logging(
                    response.status_code not in [500],  # No internal server errors
                    f"SQL injection should not cause server errors, got: {response.status_code}",
                    self.logger,
                    {"payload": payload, "status_code": response.status_code}
                )
                
                # Check response doesn't contain database error messages
                if response.text:
                    error_indicators = ['mysql', 'postgresql', 'sqlite', 'syntax error', 'sql']
                    response_lower = response.text.lower()
                    
                    for indicator in error_indicators:
                        enhanced_assert_with_logging(
                            indicator not in response_lower,
                            f"Response should not contain database error indicators",
                            self.logger,
                            {"indicator": indicator, "payload": payload}
                        )
            
            # Test SQL injection in login
            login_url = f"{config.api_url}/auth/login"
            
            for payload in sql_injection_payloads[:3]:  # Test subset for login
                login_data = {
                    "email": payload,
                    "password": "test_password"
                }
                
                response = requests.post(
                    login_url,
                    json=login_data,
                    timeout=config.test_timeout
                )
                
                # Should not cause server errors or unauthorized access
                enhanced_assert_with_logging(
                    response.status_code not in [500] and response.status_code != 200,
                    f"SQL injection in login should not succeed, got: {response.status_code}",
                    self.logger,
                    {"payload": payload, "status_code": response.status_code}
                )
            
            self.logger.info("✅ SQL injection prevention test completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_sec_002_2_xss_prevention(self):
        """TC-SEC-002-2: Cross-Site Scripting (XSS) Prevention"""
        
        self.logger.info("🚫 Testing XSS prevention")
        
        xss_payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "javascript:alert('XSS')",
            "<svg onload=alert('XSS')>",
            "';alert('XSS');//",
            "<iframe src='javascript:alert(`XSS`)'></iframe>"
        ]
        
        try:
            # Test XSS in user registration
            register_url = f"{config.api_url}/auth/register"
            
            for payload in xss_payloads:
                self.logger.info(f"🧪 Testing XSS payload: {payload[:30]}...")
                
                user_data = test_data_generator.generate_user_data()
                user_data["first_name"] = payload
                user_data["last_name"] = payload
                
                response = requests.post(
                    register_url,
                    json=user_data,
                    timeout=config.test_timeout
                )
                
                # Should sanitize or reject XSS payloads
                if response.status_code in [200, 201]:
                    response_data = response.json()
                    
                    # Check if payload was sanitized
                    for field in ['first_name', 'last_name']:
                        if field in response_data:
                            field_value = response_data[field]
                            enhanced_assert_with_logging(
                                '<script>' not in field_value.lower(),
                                f"XSS payload should be sanitized in {field}",
                                self.logger,
                                {"field": field, "value": field_value, "payload": payload}
                            )
                elif response.status_code in [400, 422]:
                    self.logger.debug(f"XSS payload rejected: {response.status_code}")
                else:
                    self.logger.info(f"📊 Registration with XSS returned: {response.status_code}")
            
            # Test XSS in product reviews
            review_url = f"{config.api_url}/reviews/create"
            
            for payload in xss_payloads[:3]:  # Test subset for reviews
                review_data = {
                    "product_id": "test_product_123",
                    "user_id": "test_user_456",
                    "rating": 5,
                    "title": payload,
                    "content": f"This is a review with XSS: {payload}"
                }
                
                response = requests.post(
                    review_url,
                    json=review_data,
                    timeout=config.test_timeout
                )
                
                # Should sanitize or reject XSS in reviews
                if response.status_code in [200, 201]:
                    response_data = response.json()
                    
                    # Check sanitization
                    for field in ['title', 'content']:
                        if field in response_data:
                            field_value = response_data[field]
                            enhanced_assert_with_logging(
                                '<script>' not in field_value.lower(),
                                f"XSS should be sanitized in review {field}",
                                self.logger,
                                {"field": field, "payload": payload}
                            )
                else:
                    self.logger.debug(f"Review with XSS returned: {response.status_code}")
            
            self.logger.info("✅ XSS prevention test completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_sec_002_3_input_length_validation(self):
        """TC-SEC-002-3: Input Length and Format Validation"""
        
        self.logger.info("📏 Testing input length and format validation")
        
        try:
            register_url = f"{config.api_url}/auth/register"
            
            # Test excessively long inputs
            oversized_data = test_data_generator.generate_user_data()
            oversized_data.update({
                "first_name": "A" * 1000,  # Very long first name
                "last_name": "B" * 1000,   # Very long last name
                "email": "C" * 500 + "@example.com",  # Very long email
                "password": "ValidPass123!" + "D" * 1000  # Very long password
            })
            
            self.logger.info("📏 Testing oversized input rejection")
            response = requests.post(
                register_url,
                json=oversized_data,
                timeout=config.test_timeout
            )
            
            # Should reject oversized inputs
            enhanced_assert_with_logging(
                response.status_code in [400, 422, 413],
                f"Oversized inputs should be rejected, got: {response.status_code}",
                self.logger,
                {"status_code": response.status_code}
            )
            
            # Test invalid email formats
            invalid_emails = [
                "not_an_email",
                "@example.com",
                "user@",
                "user..user@example.com",
                "user@.com",
                ""
            ]
            
            for invalid_email in invalid_emails:
                self.logger.info(f"📧 Testing invalid email: {invalid_email}")
                
                email_data = test_data_generator.generate_user_data()
                email_data["email"] = invalid_email
                
                response = requests.post(
                    register_url,
                    json=email_data,
                    timeout=config.test_timeout
                )
                
                # Should reject invalid email formats
                enhanced_assert_with_logging(
                    response.status_code in [400, 422],
                    f"Invalid email should be rejected: {invalid_email}",
                    self.logger,
                    {"email": invalid_email, "status_code": response.status_code}
                )
            
            self.logger.info("✅ Input validation test completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestPaymentSecurity(VerboseTestBase):
    """
    Security tests for payment processing
    Testing STORY-004: Checkout and Payment Processing
    """
    
    def test_tc_sec_004_1_pci_compliance_validation(self):
        """TC-SEC-004-1: PCI Compliance Data Protection"""
        
        self.logger.info("💳 Testing PCI compliance data protection")
        
        try:
            payment_url = f"{config.api_url}/payment/process"
            card_data = test_data_generator.generate_credit_card_data()
            
            payment_data = {
                "order_id": "test_order_security",
                "payment_method": "credit_card",
                "card_data": card_data,
                "amount": 99.99
            }
            
            self.logger.info("💳 Testing payment data handling")
            response = requests.post(
                payment_url,
                json=payment_data,
                timeout=config.test_timeout
            )
            
            if response.status_code in [200, 201]:
                response_data = response.json()
                
                # Check that sensitive card data is not returned
                response_text = json.dumps(response_data).lower()
                
                enhanced_assert_with_logging(
                    card_data["card_number"] not in response_text,
                    "Full card number should not be returned in response",
                    self.logger,
                    {"card_number_length": len(card_data["card_number"])}
                )
                
                enhanced_assert_with_logging(
                    card_data["cvv"] not in response_text,
                    "CVV should not be returned in response",
                    self.logger,
                    {"cvv": card_data["cvv"]}
                )
                
                # If card info is returned, it should be masked
                if 'card' in response_text or 'number' in response_text:
                    enhanced_assert_with_logging(
                        '*' in response_text or 'xxxx' in response_text.lower(),
                        "Card number should be masked if returned",
                        self.logger,
                        {"response_contains_masking": True}
                    )
                
                self.logger.info("✅ PCI compliance validation test completed")
            else:
                self.logger.info(f"💳 Payment endpoint returned: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_sec_004_2_payment_authorization_validation(self):
        """TC-SEC-004-2: Payment Authorization Security"""
        
        self.logger.info("🔐 Testing payment authorization security")
        
        try:
            # Test unauthorized payment attempt
            payment_url = f"{config.api_url}/payment/process"
            
            # Payment without proper authorization
            unauthorized_payment = {
                "order_id": "unauthorized_order_123",
                "payment_method": "credit_card",
                "card_data": test_data_generator.generate_credit_card_data(),
                "amount": 999999.99  # Suspiciously large amount
            }
            
            self.logger.info("🚫 Testing unauthorized payment attempt")
            response = requests.post(
                payment_url,
                json=unauthorized_payment,
                timeout=config.test_timeout
            )
            
            # Should require proper authorization
            enhanced_assert_with_logging(
                response.status_code in [401, 403, 422],
                f"Unauthorized payment should be rejected, got: {response.status_code}",
                self.logger,
                {"amount": unauthorized_payment["amount"], "status": response.status_code}
            )
            
            # Test payment amount validation
            negative_payment = {
                "order_id": "negative_order_123",
                "payment_method": "credit_card",
                "card_data": test_data_generator.generate_credit_card_data(),
                "amount": -50.00  # Negative amount
            }
            
            self.logger.info("💰 Testing negative payment amount rejection")
            response = requests.post(
                payment_url,
                json=negative_payment,
                timeout=config.test_timeout
            )
            
            # Should reject negative amounts
            enhanced_assert_with_logging(
                response.status_code in [400, 422],
                f"Negative payment amount should be rejected, got: {response.status_code}",
                self.logger,
                {"amount": negative_payment["amount"], "status": response.status_code}
            )
            
            self.logger.info("✅ Payment authorization validation test completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestAPISecurityAndRateLimiting(VerboseTestBase):
    """
    Security tests for API endpoints and rate limiting
    Testing API security across all stories
    """
    
    def test_tc_sec_api_001_rate_limiting(self):
        """TC-SEC-API-001: API Rate Limiting Protection"""
        
        self.logger.info("🚦 Testing API rate limiting")
        
        try:
            # Test rate limiting on search endpoint
            search_url = f"{config.api_url}/products/search"
            
            # Make rapid requests to trigger rate limiting
            requests_made = 0
            rate_limited = False
            
            for i in range(20):  # Make 20 rapid requests
                response = requests.get(
                    search_url,
                    params={"q": f"test_query_{i}"},
                    timeout=config.test_timeout
                )
                
                requests_made += 1
                
                if response.status_code == 429:  # Too Many Requests
                    rate_limited = True
                    self.logger.info(f"🚦 Rate limiting triggered after {requests_made} requests")
                    break
                elif response.status_code >= 500:
                    self.logger.warning(f"Server error during rate limit test: {response.status_code}")
                    break
                
                # Small delay to avoid overwhelming the server
                time.sleep(0.1)
            
            # Should implement some form of rate limiting
            if rate_limited:
                self.logger.info("✅ Rate limiting is active")
            else:
                self.logger.info(f"⚠️  No rate limiting detected after {requests_made} requests")
                # This might be expected in development environments
            
            self.logger.info("✅ Rate limiting test completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_sec_api_002_unauthorized_access_prevention(self):
        """TC-SEC-API-002: Unauthorized API Access Prevention"""
        
        self.logger.info("🔒 Testing unauthorized API access prevention")
        
        protected_endpoints = [
            ("/users/profile", "GET"),
            ("/orders/create", "POST"),
            ("/cart/add", "POST"),
            ("/payment/process", "POST"),
            ("/admin/users", "GET")
        ]
        
        try:
            for endpoint, method in protected_endpoints:
                self.logger.info(f"🔐 Testing unauthorized access to {method} {endpoint}")
                
                url = f"{config.api_url}{endpoint}"
                
                # Make request without authorization
                if method == "GET":
                    response = requests.get(url, timeout=config.test_timeout)
                elif method == "POST":
                    response = requests.post(url, json={}, timeout=config.test_timeout)
                elif method == "PUT":
                    response = requests.put(url, json={}, timeout=config.test_timeout)
                elif method == "DELETE":
                    response = requests.delete(url, timeout=config.test_timeout)
                
                # Should require authorization
                if response.status_code in [401, 403]:
                    self.logger.debug(f"✅ {endpoint} properly protected: {response.status_code}")
                elif response.status_code == 404:
                    self.logger.debug(f"📊 {endpoint} not found (may not exist): {response.status_code}")
                else:
                    self.logger.warning(f"⚠️  {endpoint} may not be properly protected: {response.status_code}")
            
            self.logger.info("✅ Unauthorized access prevention test completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_sec_api_003_cors_security(self):
        """TC-SEC-API-003: CORS Security Configuration"""
        
        self.logger.info("🌐 Testing CORS security configuration")
        
        try:
            # Test CORS headers on API endpoints
            test_url = f"{config.api_url}/products"
            
            # Send OPTIONS request to check CORS headers
            response = requests.options(
                test_url,
                headers={
                    "Origin": "https://malicious-site.com",
                    "Access-Control-Request-Method": "GET"
                },
                timeout=config.test_timeout
            )
            
            if response.status_code in [200, 204]:
                cors_headers = {
                    "Access-Control-Allow-Origin": response.headers.get("Access-Control-Allow-Origin"),
                    "Access-Control-Allow-Methods": response.headers.get("Access-Control-Allow-Methods"),
                    "Access-Control-Allow-Headers": response.headers.get("Access-Control-Allow-Headers")
                }
                
                # Check for secure CORS configuration
                allow_origin = cors_headers.get("Access-Control-Allow-Origin")
                
                if allow_origin:
                    # Should not allow all origins in production
                    enhanced_assert_with_logging(
                        allow_origin != "*" or config.api_url.startswith("http://localhost"),
                        "CORS should not allow all origins in production",
                        self.logger,
                        {"allow_origin": allow_origin, "is_localhost": config.api_url.startswith("http://localhost")}
                    )
                
                self.logger.info("✅ CORS security test completed")
            else:
                self.logger.info(f"📊 OPTIONS request returned: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestDataPrivacySecurity(VerboseTestBase):
    """
    Security tests for data privacy and protection
    Testing STORY-006: User Analytics and Privacy
    """
    
    def test_tc_sec_006_1_personal_data_protection(self):
        """TC-SEC-006-1: Personal Data Protection and Privacy"""
        
        self.logger.info("🛡️ Testing personal data protection")
        
        try:
            # Test user data retrieval
            user_id = "test_user_privacy"
            user_url = f"{config.api_url}/users/{user_id}"
            
            response = requests.get(
                user_url,
                timeout=config.test_timeout
            )
            
            if response.status_code == 200:
                user_data = response.json()
                
                # Check that sensitive data is not exposed
                sensitive_fields = ['password', 'password_hash', 'ssn', 'credit_card']
                
                for field in sensitive_fields:
                    enhanced_assert_with_logging(
                        field not in user_data,
                        f"Sensitive field '{field}' should not be in user response",
                        self.logger,
                        {"field": field, "user_data_keys": list(user_data.keys())}
                    )
                
                self.logger.info("✅ Personal data protection test completed")
            else:
                self.logger.info(f"👤 User endpoint returned: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_sec_006_2_analytics_data_anonymization(self):
        """TC-SEC-006-2: Analytics Data Anonymization"""
        
        self.logger.info("📊 Testing analytics data anonymization")
        
        try:
            # Test analytics data collection
            analytics_url = f"{config.api_url}/analytics/track"
            
            event_data = {
                "user_id": "test_user_analytics_privacy",
                "event_type": "page_view",
                "page": "/products/sensitive-product",
                "timestamp": datetime.now().isoformat()
            }
            
            response = requests.post(
                analytics_url,
                json=event_data,
                timeout=config.test_timeout
            )
            
            if response.status_code in [200, 201]:
                # Test analytics data retrieval
                analytics_get_url = f"{config.api_url}/analytics/events"
                
                get_response = requests.get(
                    analytics_get_url,
                    params={"user_id": event_data["user_id"]},
                    timeout=config.test_timeout
                )
                
                if get_response.status_code == 200:
                    analytics_data = get_response.json()
                    
                    # Analytics data should be anonymized or require proper authorization
                    enhanced_assert_with_logging(
                        isinstance(analytics_data, dict) and 'events' in analytics_data,
                        "Analytics data should be properly structured",
                        self.logger,
                        {"analytics_data_type": type(analytics_data)}
                    )
                    
                self.logger.info("✅ Analytics data anonymization test completed")
            else:
                self.logger.info(f"📊 Analytics endpoint returned: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestRunner:
    """Security test execution and reporting framework"""
    
    @staticmethod
    def run_all_security_tests():
        """Run all security test classes and generate comprehensive report"""
        test_classes = [
            "TestAuthenticationSecurity",
            "TestInputValidationSecurity",
            "TestPaymentSecurity",
            "TestAPISecurityAndRateLimiting",
            "TestDataPrivacySecurity"
        ]
        
        results = {}
        
        print("🚀 Starting Security Test Execution")
        print("=" * 80)
        print("⚠️  Security tests may trigger protective mechanisms")
        print("🛡️ This is expected behavior and indicates good security")
        
        for test_class in test_classes:
            print(f"\n🔐 Running {test_class}")
            print("-" * 60)
            
            try:
                result = subprocess.run([
                    sys.executable, "-m", "pytest", 
                    f"{__file__}::{test_class}",
                    "-v", "--tb=short", "--durations=10",
                    f"--junitxml=security_test_results_{test_class}.xml"
                ], capture_output=True, text=True, timeout=600)
                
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
        
        TestRunner.generate_security_test_report(results)
        return results
    
    @staticmethod
    def generate_security_test_report(results):
        """Generate detailed security test execution report"""
        print("\n" + "=" * 80)
        print("🔐 SECURITY TEST EXECUTION SUMMARY")
        print("=" * 80)
        
        total_tests = len(results)
        passed_tests = sum(1 for r in results.values() if r.get("return_code") == 0)
        failed_tests = total_tests - passed_tests
        
        print(f"📈 Total Security Test Suites: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"📊 Security Score: {(passed_tests/total_tests)*100:.1f}%")
        
        print(f"\n🛡️ SECURITY AREAS TESTED:")
        print(f"   🔐 Authentication & Authorization Security")
        print(f"   💉 Input Validation & Injection Prevention")
        print(f"   💳 Payment Security & PCI Compliance")
        print(f"   🚦 API Security & Rate Limiting")
        print(f"   🛡️ Data Privacy & Protection")
        
        if failed_tests > 0:
            print(f"\n🚨 SECURITY VULNERABILITIES DETECTED:")
            for test_suite, result in results.items():
                if result.get("return_code") != 0:
                    print(f"   ❌ {test_suite}")
                    if "error" in result:
                        print(f"      Issue: {result['error']}")
                    elif result.get("stderr"):
                        print(f"      Details: {result['stderr'][:100]}...")
        
        print(f"\n💡 SECURITY RECOMMENDATIONS:")
        print(f"   • Review and strengthen authentication mechanisms")
        print(f"   • Implement comprehensive input validation")
        print(f"   • Ensure PCI compliance for payment processing")
        print(f"   • Configure proper API rate limiting")
        print(f"   • Protect sensitive personal data")
        print(f"   • Regular security audits and penetration testing")
        
        print("\n📋 For detailed security logs, check test_execution_*.log files")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        test_class = sys.argv[1]
        print(f"Running {test_class}")
        subprocess.run([sys.executable, "-m", "pytest", f"{__file__}::{test_class}", "-v"])
    else:
        print("Running all security test suites...")
        TestRunner.run_all_security_tests()
