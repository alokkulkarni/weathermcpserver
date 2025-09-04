# JIRA API Integration Guide

## Overview

The MCP Weather Server now includes comprehensive JIRA integration that supports both file-based and live JIRA API data retrieval. This dual-mode functionality allows seamless switching between development (file-based) and production (API-based) environments.

## Features

### 🔄 Dual-Mode Operation
- **File Mode**: Read JIRA data from JSON files (development/testing)
- **API Mode**: Connect directly to JIRA REST API (production)
- **Automatic Detection**: Tool intelligently switches modes based on parameters

### 🔐 Secure Authentication
- Environment variable-based credential management
- Base64 encoded API token authentication
- No hardcoded credentials in source code

### 🛠️ MCP Tools Available

#### 1. `test_jira_connection`
Tests JIRA API connectivity and validates environment configuration.

**Returns:**
- Connection status and user information
- Environment variable validation
- Setup instructions if configuration incomplete

#### 2. `retrieve_jira_stories_by_sprint` (Enhanced)
Retrieves JIRA stories and epics with dual-mode support.

**Parameters:**
- `board_id`: JIRA board ID (required for API mode)
- `sprint_id`: Sprint ID to fetch stories from
- `file_path`: Path to JSON file (triggers file mode)
- `project_key`: JIRA project key (optional, for filtering)

**Mode Detection:**
- If `file_path` provided → File Mode
- If `board_id` provided without `file_path` → API Mode

## Environment Setup

### Required Environment Variables (for API mode)

```bash
# JIRA Instance URL
export JIRA_URL="https://your-company.atlassian.net"

# JIRA User Email
export JIRA_EMAIL="your-email@company.com"

# JIRA API Token (generate from JIRA settings)
export JIRA_API_TOKEN="your-api-token-here"
```

### Optional Environment Variables

```bash
# Default project key
export JIRA_PROJECT_KEY="PROJ"

# Default board ID
export JIRA_BOARD_ID="123"
```

### Generating JIRA API Token

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Give it a label (e.g., "MCP Server")
4. Copy the generated token
5. Set it as `JIRA_API_TOKEN` environment variable

## Usage Examples

### 1. Test Connection
```python
# Test JIRA connectivity and environment setup
result = await test_jira_connection()
print(f"Status: {result['status']}")
print(f"User: {result.get('authenticated_user', 'Unknown')}")
```

### 2. File-Based Retrieval
```python
# Read from local JSON file
result = await retrieve_jira_stories_by_sprint(
    board_id="dummy",  # Can be any value in file mode
    sprint_id="dummy",
    file_path="sample_jira_data.json"  # This triggers file mode
)
```

### 3. API-Based Retrieval
```python
# Connect to live JIRA API
result = await retrieve_jira_stories_by_sprint(
    board_id="123",
    sprint_id="456"
    # No file_path - this triggers API mode
)
```

### 4. API with Project Filtering
```python
# Retrieve with project key filtering
result = await retrieve_jira_stories_by_sprint(
    board_id="123",
    sprint_id="456",
    project_key="ECOM"
)
```

## Testing Your Setup

Run the included test script to validate your configuration:

```bash
python test_jira_integration.py
```

This will test:
- ✅ Environment variable setup
- ✅ JIRA API connectivity
- ✅ File-based data retrieval
- ✅ API-based data retrieval

## Data Format

Both modes return standardized data format:

```python
{
    "stories": [
        {
            "id": "PROJ-123",
            "key": "PROJ-123", 
            "summary": "Story title",
            "description": "Story description",
            "story_points": 5,
            "priority": "Medium",
            "status": "In Progress",
            "assignee": "john.doe",
            "epic_id": "PROJ-100",
            "acceptance_criteria": ["AC1", "AC2"],
            "labels": ["backend", "api"],
            "components": ["User Management"],
            "fix_versions": ["v2.1.0"],
            "dependencies": [],
            "sprint_id": "456"
        }
    ],
    "epics": [
        {
            "id": "PROJ-100",
            "key": "PROJ-100",
            "summary": "Epic title", 
            "description": "Epic description",
            "status": "In Progress",
            "assignee": "jane.smith",
            "priority": "High",
            "labels": ["epic"],
            "components": ["Platform"],
            "fix_versions": ["v2.0.0"],
            "stories": ["PROJ-123", "PROJ-124"],
            "target_start": "2024-01-15",
            "target_end": "2024-03-15"
        }
    ]
}
```

## Error Handling

The integration includes comprehensive error handling:

- **Authentication Errors**: Clear messages about credential issues
- **Network Errors**: Helpful suggestions for connectivity problems
- **Configuration Errors**: Step-by-step setup instructions
- **API Errors**: Detailed JIRA API error responses

## Security Best Practices

- ✅ Environment variable-based credential storage
- ✅ No credentials in source code or version control
- ✅ Secure API token authentication
- ✅ Connection validation before operations
- ✅ Proper session management and cleanup

## Development vs Production

### Development Setup
- Use file mode with sample data
- No JIRA credentials required
- Fast iteration and testing

### Production Setup
- Configure JIRA environment variables
- Use API mode for live data
- Test connection before deployment

## Troubleshooting

### Common Issues

1. **"Environment configuration incomplete"**
   - Solution: Set all required environment variables

2. **"Authentication failed"**
   - Solution: Verify JIRA_EMAIL and JIRA_API_TOKEN are correct

3. **"Connection failed"**
   - Solution: Check JIRA_URL format and network connectivity

4. **"Board not found"**
   - Solution: Verify board ID exists and you have access

### Debug Steps

1. Run `test_jira_integration.py` for full diagnostic
2. Test connection with `test_jira_connection` tool
3. Verify environment variables are properly set
4. Check JIRA permissions for your user account

## Migration Guide

### From File-Only to Dual-Mode

1. Keep existing file-based workflows unchanged
2. Set environment variables for API access
3. Test with `test_jira_connection` tool
4. Gradually migrate to API mode for production

No breaking changes - all existing functionality preserved!
