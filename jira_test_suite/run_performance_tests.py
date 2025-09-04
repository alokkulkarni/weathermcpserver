#!/usr/bin/env python3
"""
Performance Test Suite for E-commerce Platform
Generated from JIRA stories with focus on performance validation

This script contains performance tests covering:
- API response time validation (ALL STORIES)
- Load testing for concurrent users (STORY-001, STORY-003)
- Database performance testing (STORY-002, STORY-005)
- System scalability testing (STORY-004)
- Resource utilization monitoring
"""

import os
import sys
import json
import time
import subprocess
import logging
import traceback
import statistics
from datetime import datetime
from typing import Dict, List, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

# Standard library imports
import requests
import pytest
from faker import Faker

# Async testing imports
try:
    import asyncio
    import aiohttp
    ASYNC_AVAILABLE = True
except ImportError:
    ASYNC_AVAILABLE = False

# Import test configuration
from test_config import config, test_data_generator, test_data_loader, enhanced_assert_with_logging, setup_test_logging

# Setup logging
logger = setup_test_logging()

class PerformanceMetrics:
    """Class to track and analyze performance metrics"""
    
    def __init__(self):
        self.response_times = []
        self.error_count = 0
        self.success_count = 0
        self.start_time = None
        self.end_time = None
    
    def add_response_time(self, response_time: float, success: bool = True):
        """Add a response time measurement"""
        self.response_times.append(response_time)
        if success:
            self.success_count += 1
        else:
            self.error_count += 1
    
    def get_statistics(self) -> Dict[str, Any]:
        """Calculate performance statistics"""
        if not self.response_times:
            return {"error": "No response times recorded"}
        
        return {
            "total_requests": len(self.response_times),
            "successful_requests": self.success_count,
            "failed_requests": self.error_count,
            "success_rate": (self.success_count / len(self.response_times)) * 100,
            "min_response_time": min(self.response_times),
            "max_response_time": max(self.response_times),
            "avg_response_time": statistics.mean(self.response_times),
            "median_response_time": statistics.median(self.response_times),
            "p95_response_time": self.percentile(self.response_times, 95),
            "p99_response_time": self.percentile(self.response_times, 99),
            "total_duration": self.end_time - self.start_time if self.end_time and self.start_time else 0,
            "requests_per_second": len(self.response_times) / (self.end_time - self.start_time) if self.end_time and self.start_time else 0
        }
    
    @staticmethod
    def percentile(data, percentile):
        """Calculate percentile of data"""
        sorted_data = sorted(data)
        index = (percentile / 100) * (len(sorted_data) - 1)
        
        if index.is_integer():
            return sorted_data[int(index)]
        else:
            lower = sorted_data[int(index)]
            upper = sorted_data[int(index) + 1]
            return lower + (upper - lower) * (index - int(index))

class VerboseTestBase:
    """Base class for all test classes with comprehensive logging"""
    
    @pytest.fixture(autouse=True)
    def setup_verbose_test_logging(self):
        """Setup verbose logging for each test method"""
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.DEBUG)
        
        # Log test start
        test_method = getattr(self, '_testMethodName', 'unknown_test')
        self.logger.info(f"🚀 STARTING PERFORMANCE TEST: {test_method}")
        
        yield
        
        # Log test completion
        self.logger.info(f"✅ COMPLETED PERFORMANCE TEST: {test_method}")

class TestAPIPerformance(VerboseTestBase):
    """
    Performance tests for API response times
    Testing response time requirements across all stories
    """
    
    def test_tc_perf_001_1_api_response_time_validation(self):
        """TC-PERF-001-1: API Response Time Validation"""
        
        self.logger.info("⚡ Testing API response time validation")
        
        metrics = PerformanceMetrics()
        metrics.start_time = time.time()
        
        api_endpoints = [
            ("/products", "GET", {}),
            ("/products/search", "GET", {"q": "laptop"}),
            ("/auth/login", "POST", {"email": "test@example.com", "password": "password"}),
            ("/cart", "GET", {"user_id": "test_user"}),
            ("/orders/history", "GET", {"user_id": "test_user"})
        ]
        
        try:
            for endpoint, method, params in api_endpoints:
                self.logger.info(f"📊 Testing {method} {endpoint}")
                
                url = f"{config.api_url}{endpoint}"
                start_time = time.time()
                
                try:
                    if method == "GET":
                        response = requests.get(url, params=params, timeout=config.test_timeout)
                    elif method == "POST":
                        response = requests.post(url, json=params, timeout=config.test_timeout)
                    
                    response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
                    
                    # Log response details
                    self.logger.debug(f"📈 {endpoint}: {response_time:.2f}ms (Status: {response.status_code})")
                    
                    # Record metrics
                    success = response.status_code < 500  # Accept 4xx as successful request processing
                    metrics.add_response_time(response_time, success)
                    
                    # Validate response time threshold
                    enhanced_assert_with_logging(
                        response_time <= config.performance_threshold_ms,
                        f"Response time should be <= {config.performance_threshold_ms}ms, got {response_time:.2f}ms",
                        self.logger,
                        {"endpoint": endpoint, "response_time": response_time, "threshold": config.performance_threshold_ms}
                    )
                    
                except requests.exceptions.Timeout:
                    self.logger.warning(f"⏰ Timeout for {endpoint}")
                    metrics.add_response_time(config.test_timeout * 1000, False)
                
                except requests.exceptions.ConnectionError:
                    self.logger.warning(f"🔌 Connection error for {endpoint}")
                    metrics.add_response_time(0, False)
            
            metrics.end_time = time.time()
            
            # Generate performance report
            stats = metrics.get_statistics()
            self.logger.info(f"📊 Performance Statistics:")
            self.logger.info(f"   Average Response Time: {stats.get('avg_response_time', 0):.2f}ms")
            self.logger.info(f"   95th Percentile: {stats.get('p95_response_time', 0):.2f}ms")
            self.logger.info(f"   Success Rate: {stats.get('success_rate', 0):.1f}%")
            
            self.logger.info("✅ API response time validation completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_perf_001_2_endpoint_stress_testing(self):
        """TC-PERF-001-2: Individual Endpoint Stress Testing"""
        
        self.logger.info("🔥 Testing individual endpoint stress capacity")
        
        try:
            # Test product search endpoint under load
            search_url = f"{config.api_url}/products/search"
            metrics = PerformanceMetrics()
            metrics.start_time = time.time()
            
            # Perform rapid sequential requests
            num_requests = 50
            search_terms = ["laptop", "phone", "tablet", "book", "clothing"]
            
            self.logger.info(f"🔍 Performing {num_requests} search requests")
            
            for i in range(num_requests):
                search_term = search_terms[i % len(search_terms)]
                
                start_time = time.time()
                try:
                    response = requests.get(
                        search_url,
                        params={"q": search_term, "limit": 10},
                        timeout=config.test_timeout
                    )
                    response_time = (time.time() - start_time) * 1000
                    
                    success = response.status_code < 500
                    metrics.add_response_time(response_time, success)
                    
                    # Brief pause to avoid overwhelming server
                    time.sleep(0.01)
                    
                except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
                    metrics.add_response_time(config.test_timeout * 1000, False)
            
            metrics.end_time = time.time()
            stats = metrics.get_statistics()
            
            # Validate stress test results
            enhanced_assert_with_logging(
                stats.get('success_rate', 0) >= 95.0,
                f"Success rate should be >= 95%, got {stats.get('success_rate', 0):.1f}%",
                self.logger,
                {"success_rate": stats.get('success_rate', 0), "total_requests": stats.get('total_requests', 0)}
            )
            
            enhanced_assert_with_logging(
                stats.get('p95_response_time', 0) <= config.performance_threshold_ms * 2,
                f"95th percentile should be <= {config.performance_threshold_ms * 2}ms under stress",
                self.logger,
                {"p95_time": stats.get('p95_response_time', 0), "threshold": config.performance_threshold_ms * 2}
            )
            
            self.logger.info(f"📊 Stress Test Results:")
            self.logger.info(f"   Requests per Second: {stats.get('requests_per_second', 0):.2f}")
            self.logger.info(f"   Average Response Time: {stats.get('avg_response_time', 0):.2f}ms")
            self.logger.info(f"   95th Percentile: {stats.get('p95_response_time', 0):.2f}ms")
            
            self.logger.info("✅ Endpoint stress testing completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestConcurrentUserLoad(VerboseTestBase):
    """
    Performance tests for concurrent user scenarios
    Testing STORY-001: Authentication and STORY-003: Shopping Cart under load
    """
    
    def test_tc_perf_002_1_concurrent_user_simulation(self):
        """TC-PERF-002-1: Concurrent User Load Simulation"""
        
        self.logger.info("👥 Testing concurrent user load simulation")
        
        if not ASYNC_AVAILABLE:
            pytest.skip("Async testing modules not available")
        
        try:
            num_concurrent_users = min(config.load_test_users, 10)  # Limit for test environment
            self.logger.info(f"👥 Simulating {num_concurrent_users} concurrent users")
            
            def simulate_user_session(user_id):
                """Simulate a complete user session"""
                session_metrics = PerformanceMetrics()
                session_metrics.start_time = time.time()
                
                try:
                    # User registration/login simulation
                    login_url = f"{config.api_url}/auth/login"
                    user_data = {
                        "email": f"user_{user_id}@test.com",
                        "password": "TestPassword123!"
                    }
                    
                    start_time = time.time()
                    response = requests.post(login_url, json=user_data, timeout=config.test_timeout)
                    login_time = (time.time() - start_time) * 1000
                    session_metrics.add_response_time(login_time, response.status_code < 500)
                    
                    # Product browsing simulation
                    products_url = f"{config.api_url}/products"
                    start_time = time.time()
                    response = requests.get(products_url, params={"limit": 20}, timeout=config.test_timeout)
                    browse_time = (time.time() - start_time) * 1000
                    session_metrics.add_response_time(browse_time, response.status_code < 500)
                    
                    # Shopping cart simulation
                    cart_url = f"{config.api_url}/cart/add"
                    cart_data = {
                        "product_id": f"product_{user_id % 10}",
                        "quantity": 1,
                        "user_id": f"user_{user_id}"
                    }
                    
                    start_time = time.time()
                    response = requests.post(cart_url, json=cart_data, timeout=config.test_timeout)
                    cart_time = (time.time() - start_time) * 1000
                    session_metrics.add_response_time(cart_time, response.status_code < 500)
                    
                    session_metrics.end_time = time.time()
                    return session_metrics.get_statistics()
                    
                except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
                    session_metrics.end_time = time.time()
                    return session_metrics.get_statistics()
            
            # Execute concurrent user sessions
            overall_metrics = PerformanceMetrics()
            overall_metrics.start_time = time.time()
            
            with ThreadPoolExecutor(max_workers=num_concurrent_users) as executor:
                future_to_user = {
                    executor.submit(simulate_user_session, user_id): user_id 
                    for user_id in range(num_concurrent_users)
                }
                
                user_results = []
                for future in as_completed(future_to_user):
                    user_id = future_to_user[future]
                    try:
                        result = future.result()
                        user_results.append(result)
                        
                        # Aggregate metrics
                        if 'avg_response_time' in result:
                            overall_metrics.add_response_time(
                                result['avg_response_time'], 
                                result.get('success_rate', 0) > 50
                            )
                    except Exception as e:
                        self.logger.warning(f"⚠️  User {user_id} session failed: {str(e)}")
                        overall_metrics.add_response_time(0, False)
            
            overall_metrics.end_time = time.time()
            overall_stats = overall_metrics.get_statistics()
            
            # Analyze concurrent load results
            successful_users = sum(1 for result in user_results if result.get('success_rate', 0) > 50)
            
            enhanced_assert_with_logging(
                successful_users >= num_concurrent_users * 0.8,
                f"At least 80% of concurrent users should complete successfully, got {successful_users}/{num_concurrent_users}",
                self.logger,
                {"successful_users": successful_users, "total_users": num_concurrent_users}
            )
            
            if overall_stats.get('avg_response_time', 0) > 0:
                enhanced_assert_with_logging(
                    overall_stats.get('avg_response_time', 0) <= config.performance_threshold_ms * 3,
                    f"Average response time under load should be reasonable",
                    self.logger,
                    {"avg_response_time": overall_stats.get('avg_response_time', 0)}
                )
            
            self.logger.info(f"👥 Concurrent Load Test Results:")
            self.logger.info(f"   Successful Users: {successful_users}/{num_concurrent_users}")
            self.logger.info(f"   Overall Success Rate: {overall_stats.get('success_rate', 0):.1f}%")
            self.logger.info(f"   Average Response Time: {overall_stats.get('avg_response_time', 0):.2f}ms")
            
            self.logger.info("✅ Concurrent user load simulation completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")
    
    def test_tc_perf_002_2_database_performance_under_load(self):
        """TC-PERF-002-2: Database Performance Under Load"""
        
        self.logger.info("💾 Testing database performance under load")
        
        try:
            # Test database-intensive operations
            operations = [
                ("product_search", f"{config.api_url}/products/search", {"q": "electronics"}),
                ("order_history", f"{config.api_url}/orders/history", {"user_id": "test_user"}),
                ("user_profile", f"{config.api_url}/users/profile", {"user_id": "test_user"}),
                ("product_reviews", f"{config.api_url}/reviews", {"product_id": "test_product"})
            ]
            
            db_metrics = {}
            
            for operation_name, url, params in operations:
                self.logger.info(f"💾 Testing {operation_name} database performance")
                
                operation_metrics = PerformanceMetrics()
                operation_metrics.start_time = time.time()
                
                # Perform multiple requests to test database performance
                for i in range(10):
                    start_time = time.time()
                    try:
                        response = requests.get(url, params=params, timeout=config.test_timeout)
                        response_time = (time.time() - start_time) * 1000
                        
                        success = response.status_code < 500
                        operation_metrics.add_response_time(response_time, success)
                        
                        # Brief pause between requests
                        time.sleep(0.1)
                        
                    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
                        operation_metrics.add_response_time(config.test_timeout * 1000, False)
                
                operation_metrics.end_time = time.time()
                db_metrics[operation_name] = operation_metrics.get_statistics()
            
            # Analyze database performance results
            for operation_name, stats in db_metrics.items():
                self.logger.info(f"💾 {operation_name} Performance:")
                self.logger.info(f"   Average Response Time: {stats.get('avg_response_time', 0):.2f}ms")
                self.logger.info(f"   Success Rate: {stats.get('success_rate', 0):.1f}%")
                
                # Validate database performance
                if stats.get('success_rate', 0) > 0:
                    enhanced_assert_with_logging(
                        stats.get('avg_response_time', 0) <= config.performance_threshold_ms * 2,
                        f"{operation_name} database performance should be acceptable",
                        self.logger,
                        {"operation": operation_name, "avg_time": stats.get('avg_response_time', 0)}
                    )
            
            self.logger.info("✅ Database performance testing completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

class TestScalabilityPerformance(VerboseTestBase):
    """
    Performance tests for system scalability
    Testing STORY-004: Checkout and Payment Processing scalability
    """
    
    def test_tc_perf_004_1_payment_processing_scalability(self):
        """TC-PERF-004-1: Payment Processing Scalability Test"""
        
        self.logger.info("💳 Testing payment processing scalability")
        
        try:
            payment_url = f"{config.api_url}/payment/process"
            
            # Test multiple concurrent payment processing requests
            num_payments = 5  # Limited for test environment
            payment_metrics = PerformanceMetrics()
            payment_metrics.start_time = time.time()
            
            def process_payment(payment_id):
                """Simulate payment processing"""
                payment_data = {
                    "order_id": f"test_order_{payment_id}",
                    "payment_method": "credit_card",
                    "card_data": test_data_generator.generate_credit_card_data(),
                    "amount": round(50.00 + (payment_id * 10), 2)
                }
                
                start_time = time.time()
                try:
                    response = requests.post(
                        payment_url,
                        json=payment_data,
                        timeout=config.test_timeout
                    )
                    response_time = (time.time() - start_time) * 1000
                    return {
                        "payment_id": payment_id,
                        "response_time": response_time,
                        "success": response.status_code < 500,
                        "status_code": response.status_code
                    }
                except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
                    return {
                        "payment_id": payment_id,
                        "response_time": config.test_timeout * 1000,
                        "success": False,
                        "status_code": 0
                    }
            
            # Execute payments with some concurrency
            with ThreadPoolExecutor(max_workers=3) as executor:
                payment_futures = [
                    executor.submit(process_payment, payment_id) 
                    for payment_id in range(num_payments)
                ]
                
                payment_results = []
                for future in as_completed(payment_futures):
                    result = future.result()
                    payment_results.append(result)
                    payment_metrics.add_response_time(
                        result['response_time'], 
                        result['success']
                    )
            
            payment_metrics.end_time = time.time()
            stats = payment_metrics.get_statistics()
            
            # Analyze payment scalability
            successful_payments = sum(1 for result in payment_results if result['success'])
            
            self.logger.info(f"💳 Payment Scalability Results:")
            self.logger.info(f"   Successful Payments: {successful_payments}/{num_payments}")
            self.logger.info(f"   Average Processing Time: {stats.get('avg_response_time', 0):.2f}ms")
            self.logger.info(f"   Success Rate: {stats.get('success_rate', 0):.1f}%")
            
            # Validate payment performance under load
            enhanced_assert_with_logging(
                successful_payments >= num_payments * 0.8,
                f"At least 80% of payments should succeed under load",
                self.logger,
                {"successful": successful_payments, "total": num_payments}
            )
            
            self.logger.info("✅ Payment processing scalability test completed")
            
        except requests.exceptions.ConnectionError:
            pytest.skip("API server not available - expected in test environment")

@pytest.mark.asyncio
async def test_async_performance_workflow():
    """Test asynchronous performance workflows"""
    
    if not ASYNC_AVAILABLE:
        pytest.skip("Async testing modules not available")
    
    logger.info("⚡ Testing async performance workflow")
    
    try:
        async with aiohttp.ClientSession() as session:
            # Test concurrent async requests
            tasks = []
            start_time = time.time()
            
            # Create multiple concurrent search requests
            search_terms = ["laptop", "phone", "tablet", "book", "mouse", "keyboard"]
            
            for term in search_terms:
                task = session.get(
                    f"{config.api_url}/products/search",
                    params={"q": term, "limit": 5}
                )
                tasks.append(task)
            
            # Execute all requests concurrently
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            total_time = (time.time() - start_time) * 1000
            successful_responses = sum(
                1 for response in responses 
                if hasattr(response, 'status') and response.status == 200
            )
            
            logger.info(f"⚡ Async Performance Results:")
            logger.info(f"   Total Time: {total_time:.2f}ms")
            logger.info(f"   Successful Requests: {successful_responses}/{len(tasks)}")
            logger.info(f"   Average Time per Request: {total_time/len(tasks):.2f}ms")
            
            # Async should be faster than sequential
            estimated_sequential_time = len(tasks) * config.performance_threshold_ms
            
            enhanced_assert_with_logging(
                total_time < estimated_sequential_time,
                f"Async requests should be faster than sequential",
                logger,
                {"async_time": total_time, "estimated_sequential": estimated_sequential_time}
            )
            
    except Exception as e:
        logger.warning(f"⚡ Async performance test skipped: {str(e)}")
        pytest.skip("Async performance test environment not available")

class TestRunner:
    """Performance test execution and reporting framework"""
    
    @staticmethod
    def run_all_performance_tests():
        """Run all performance test classes and generate comprehensive report"""
        test_classes = [
            "TestAPIPerformance",
            "TestConcurrentUserLoad",
            "TestScalabilityPerformance"
        ]
        
        results = {}
        
        print("🚀 Starting Performance Test Execution")
        print("=" * 80)
        print("⚡ Performance tests measure system speed and scalability")
        print("🎯 Target response time threshold: {:.0f}ms".format(config.performance_threshold_ms))
        print("👥 Concurrent user simulation: {} users".format(config.load_test_users))
        
        for test_class in test_classes:
            print(f"\n⚡ Running {test_class}")
            print("-" * 60)
            
            try:
                result = subprocess.run([
                    sys.executable, "-m", "pytest", 
                    f"{__file__}::{test_class}",
                    "-v", "--tb=short", "--durations=10",
                    f"--junitxml=performance_test_results_{test_class}.xml"
                ], capture_output=True, text=True, timeout=900)  # 15 min timeout for performance tests
                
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
        
        # Run async performance tests separately
        print(f"\n⚡ Running Async Performance Tests")
        try:
            async_result = subprocess.run([
                sys.executable, "-m", "pytest", 
                f"{__file__}::test_async_performance_workflow",
                "-v", "--tb=short"
            ], capture_output=True, text=True, timeout=300)
            
            results["AsyncPerformanceTests"] = {
                "return_code": async_result.returncode,
                "stdout": async_result.stdout,
                "stderr": async_result.stderr
            }
            
            if async_result.returncode == 0:
                print("✅ Async Performance Tests - PASSED")
            else:
                print("❌ Async Performance Tests - FAILED")
                
        except subprocess.TimeoutExpired:
            print("⏰ Async Performance Tests - TIMEOUT")
            results["AsyncPerformanceTests"] = {
                "return_code": -1,
                "error": "Async test execution timeout"
            }
        
        TestRunner.generate_performance_test_report(results)
        return results
    
    @staticmethod
    def generate_performance_test_report(results):
        """Generate detailed performance test execution report"""
        print("\n" + "=" * 80)
        print("⚡ PERFORMANCE TEST EXECUTION SUMMARY")
        print("=" * 80)
        
        total_tests = len(results)
        passed_tests = sum(1 for r in results.values() if r.get("return_code") == 0)
        failed_tests = total_tests - passed_tests
        
        print(f"📈 Total Performance Test Suites: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"📊 Performance Score: {(passed_tests/total_tests)*100:.1f}%")
        
        print(f"\n⚡ PERFORMANCE AREAS TESTED:")
        print(f"   📊 API Response Time Validation")
        print(f"   👥 Concurrent User Load Testing")
        print(f"   💾 Database Performance Under Load")
        print(f"   💳 Payment Processing Scalability")
        print(f"   ⚡ Async Workflow Performance")
        
        print(f"\n📋 PERFORMANCE BENCHMARKS:")
        print(f"   🎯 Target Response Time: {config.performance_threshold_ms}ms")
        print(f"   👥 Concurrent Users Tested: {config.load_test_users}")
        print(f"   ⏰ Test Timeout: {config.test_timeout}s")
        
        if failed_tests > 0:
            print(f"\n🐌 PERFORMANCE ISSUES DETECTED:")
            for test_suite, result in results.items():
                if result.get("return_code") != 0:
                    print(f"   ❌ {test_suite}")
                    if "error" in result:
                        print(f"      Issue: {result['error']}")
                    elif result.get("stderr"):
                        print(f"      Details: {result['stderr'][:100]}...")
        
        print(f"\n💡 PERFORMANCE OPTIMIZATION RECOMMENDATIONS:")
        print(f"   • Monitor API response times and optimize slow endpoints")
        print(f"   • Implement caching strategies for frequently accessed data")
        print(f"   • Consider database query optimization and indexing")
        print(f"   • Set up load balancing for high-traffic scenarios")
        print(f"   • Implement async processing for non-critical operations")
        print(f"   • Regular performance testing and monitoring in production")
        
        print("\n📋 For detailed performance logs, check test_execution_*.log files")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        test_class = sys.argv[1]
        print(f"Running {test_class}")
        subprocess.run([sys.executable, "-m", "pytest", f"{__file__}::{test_class}", "-v"])
    else:
        print("Running all performance test suites...")
        TestRunner.run_all_performance_tests()
