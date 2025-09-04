#!/usr/bin/env python3
"""
Test script to validate JIRA API integration functionality.
This script tests both file-based and API-based JIRA data retrieval.
"""

import asyncio
import os
import json
from typing import Dict, Any
from tools import retrieve_jira_stories_by_sprint, test_jira_connection

async def test_environment_setup():
    """Test JIRA environment configuration."""
    print("🔧 Testing JIRA Environment Configuration...")
    print("-" * 50)
    
    # Check environment variables
    env_vars = {
        "JIRA_URL": os.getenv("JIRA_URL"),
        "JIRA_EMAIL": os.getenv("JIRA_EMAIL"), 
        "JIRA_API_TOKEN": os.getenv("JIRA_API_TOKEN"),
        "JIRA_PROJECT_KEY": os.getenv("JIRA_PROJECT_KEY"),
        "JIRA_BOARD_ID": os.getenv("JIRA_BOARD_ID")
    }
    
    for var, value in env_vars.items():
        status = "✅ Set" if value else "❌ Missing"
        print(f"{var}: {status}")
    
    return any(env_vars[key] for key in ["JIRA_URL", "JIRA_EMAIL", "JIRA_API_TOKEN"])

async def test_jira_connection_tool():
    """Test JIRA connection using the MCP tool."""
    print("\n🌐 Testing JIRA Connection...")
    print("-" * 50)
    
    try:
        result = await test_jira_connection()
        print(f"Status: {result['status']}")
        print(f"Message: {result['message']}")
        
        if result['status'] == 'success':
            print(f"✅ Connected to: {result.get('jira_url', 'Unknown')}")
            print(f"✅ Authenticated as: {result.get('authenticated_user', 'Unknown')}")
            return True
        else:
            print("❌ Connection failed")
            if 'setup_instructions' in result:
                print("\nSetup Instructions:")
                for step, instruction in result['setup_instructions'].items():
                    print(f"  {step}. {instruction}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing connection: {e}")
        return False

async def test_file_based_retrieval():
    """Test file-based JIRA data retrieval."""
    print("\n📄 Testing File-Based JIRA Retrieval...")
    print("-" * 50)
    
    file_path = "sample_jira_data.json"
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return False
    
    try:
        result = await retrieve_jira_stories_by_sprint(
            board_id="BOARD123",  # Dummy values for file mode
            sprint_id="SPRINT123",
            file_path=file_path  # This triggers file mode
        )
        
        print(f"✅ Successfully retrieved {len(result['stories'])} stories from file")
        print(f"✅ Successfully retrieved {len(result['epics'])} epics from file")
        return True
        
    except Exception as e:
        print(f"❌ Error retrieving from file: {e}")
        return False

async def test_api_based_retrieval():
    """Test API-based JIRA data retrieval."""
    print("\n🔌 Testing API-Based JIRA Retrieval...")
    print("-" * 50)
    
    # Check if we have required environment variables
    board_id = os.getenv("JIRA_BOARD_ID")
    project_key = os.getenv("JIRA_PROJECT_KEY")
    
    if not board_id:
        print("❌ JIRA_BOARD_ID not set - cannot test API retrieval")
        print("   Set JIRA_BOARD_ID environment variable to test API mode")
        return False
    
    try:
        # Test with board_id (should trigger API mode)
        result = await retrieve_jira_stories_by_sprint(
            board_id=board_id,
            sprint_id="1",  # You might need to adjust this
            # No file_path provided - this triggers API mode
        )
        
        print(f"✅ Successfully retrieved {len(result['stories'])} stories from API")
        print(f"✅ Successfully retrieved {len(result['epics'])} epics from API")
        
        # Show sample data
        if result['stories']:
            sample_story = result['stories'][0]
            print(f"✅ Sample story: {sample_story.get('summary', 'No summary')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error retrieving from API: {e}")
        return False

async def main():
    """Main test runner."""
    print("🧪 JIRA Integration Test Suite")
    print("=" * 50)
    
    # Test 1: Environment setup
    env_ok = await test_environment_setup()
    
    # Test 2: JIRA connection (if environment configured)
    connection_ok = False
    if env_ok:
        connection_ok = await test_jira_connection_tool()
    else:
        print("\n⚠️  Skipping connection test - environment not configured")
    
    # Test 3: File-based retrieval
    file_ok = await test_file_based_retrieval()
    
    # Test 4: API-based retrieval (if connection works)
    api_ok = False
    if connection_ok:
        api_ok = await test_api_based_retrieval()
    else:
        print("\n⚠️  Skipping API test - connection not available")
    
    # Summary
    print("\n" + "=" * 50)
    print("🎯 Test Results Summary")
    print("=" * 50)
    print(f"Environment Setup: {'✅ Pass' if env_ok else '❌ Fail'}")
    print(f"JIRA Connection: {'✅ Pass' if connection_ok else '❌ Fail/Skipped'}")
    print(f"File-based Retrieval: {'✅ Pass' if file_ok else '❌ Fail'}")
    print(f"API-based Retrieval: {'✅ Pass' if api_ok else '❌ Fail/Skipped'}")
    
    overall_status = "✅ READY FOR PRODUCTION" if (file_ok and (connection_ok or not env_ok)) else "⚠️  NEEDS CONFIGURATION"
    print(f"\nOverall Status: {overall_status}")
    
    if not env_ok:
        print("\n💡 To enable JIRA API features:")
        print("   1. Set JIRA_URL (e.g., https://company.atlassian.net)")
        print("   2. Set JIRA_EMAIL (your JIRA login email)")
        print("   3. Set JIRA_API_TOKEN (generate from JIRA settings)")
        print("   4. Optionally set JIRA_PROJECT_KEY and JIRA_BOARD_ID")

if __name__ == "__main__":
    asyncio.run(main())
