# from fastmcp import FastMCP
# import your preferred database library (e.g., sqlalchemy, asyncpg, etc.)

from typing import Any, Dict, List, Optional
from urllib.parse import urlparse
from main import mcp_instance as mcp
import databases
import motor.motor_asyncio
import redis.asyncio as aioredis
import json
import sqlite3
import csv
from datetime import datetime, timedelta, timezone

# Async helper for SQL databases
def _normalize_sql_url(db_url: str) -> str:
	# Ensure async drivers are used
	if db_url.startswith("postgresql://") and "+asyncpg" not in db_url:
		return db_url.replace("postgresql://", "postgresql+asyncpg://", 1)
	if db_url.startswith("mysql://") and "+aiomysql" not in db_url:
		return db_url.replace("mysql://", "mysql+aiomysql://", 1)
	if db_url.startswith("sqlite") and "+aiosqlite" not in db_url:
		return db_url.replace("sqlite", "sqlite+aiosqlite", 1)
	return db_url


class AsyncSQLHelper:
	def __init__(self, db_url: str):
		self.url = _normalize_sql_url(db_url)
		self.database = databases.Database(self.url)
		self._is_postgres = self.url.startswith("postgresql+")

	async def connect(self):
		if not self.database.is_connected:
			await self.database.connect()

	async def get_table_names(self) -> List[str]:
		await self.connect()
		if self._is_postgres:
			query = (
				"SELECT table_schema, table_name "
				"FROM information_schema.tables "
				"WHERE table_type='BASE TABLE' AND table_schema NOT IN ('pg_catalog','information_schema')"
			)
			rows = await self.database.fetch_all(query=query)
			return [f"{r[0]}.{r[1]}" for r in rows]
		# Fallback generic (may need schema-specific tuning per RDBMS)
		query = "SELECT table_name FROM information_schema.tables"
		return [row[0] for row in await self.database.fetch_all(query=query)]

	async def get_table_metadata(self, table_name: str) -> Dict[str, Any]:
		await self.connect()
		if self._is_postgres:
			if "." in table_name:
				schema, table = table_name.split(".", 1)
			else:
				schema, table = "public", table_name
			cols_q = (
				"SELECT column_name, data_type, is_nullable "
				"FROM information_schema.columns "
				"WHERE table_schema=:schema AND table_name=:table "
				"ORDER BY ordinal_position"
			)
			cols = await self.database.fetch_all(query=cols_q, values={"schema": schema, "table": table})

			pk_q = (
				"SELECT kcu.column_name "
				"FROM information_schema.table_constraints tc "
				"JOIN information_schema.key_column_usage kcu "
				"  ON tc.constraint_name = kcu.constraint_name AND tc.table_schema = kcu.table_schema "
				"WHERE tc.constraint_type = 'PRIMARY KEY' AND tc.table_schema=:schema AND tc.table_name=:table "
				"ORDER BY kcu.ordinal_position"
			)
			pk_rows = await self.database.fetch_all(query=pk_q, values={"schema": schema, "table": table})

			fk_q = (
				"SELECT kcu.column_name, ccu.table_schema AS foreign_table_schema, "
				"       ccu.table_name AS foreign_table_name, ccu.column_name AS foreign_column_name "
				"FROM information_schema.table_constraints tc "
				"JOIN information_schema.key_column_usage kcu "
				"  ON tc.constraint_name = kcu.constraint_name AND tc.table_schema = kcu.table_schema "
				"JOIN information_schema.constraint_column_usage ccu "
				"  ON ccu.constraint_name = tc.constraint_name AND ccu.table_schema = tc.table_schema "
				"WHERE tc.constraint_type = 'FOREIGN KEY' AND tc.table_schema=:schema AND tc.table_name=:table"
			)
			fk_rows = await self.database.fetch_all(query=fk_q, values={"schema": schema, "table": table})

			columns = [{"name": c[0], "type": c[1], "nullable": c[2]} for c in cols]
			primary_keys = [r[0] for r in pk_rows]
			foreign_keys = [
				{
					"column": r[0],
					"ref_table": f"{r[1]}.{r[2]}",
					"ref_column": r[3],
				}
				for r in fk_rows
			]
			return {"columns": columns, "primary_keys": primary_keys, "foreign_keys": foreign_keys}

		# Fallback generic
		query = f"SELECT column_name, data_type, is_nullable FROM information_schema.columns WHERE table_name=:table"
		columns = await self.database.fetch_all(query=query, values={"table": table_name})
		return {"columns": [{"name": col[0], "type": col[1], "nullable": col[2]} for col in columns]}

	async def get_table_data(self, table_name: str, limit: int = 50) -> List[Dict[str, Any]]:
		await self.connect()
		query = f"SELECT * FROM {table_name} LIMIT {limit}"
		rows = await self.database.fetch_all(query=query)
		return [dict(row) for row in rows]

	async def insert_data(self, table_name: str, data: Dict[str, Any]) -> str:
		await self.connect()
		query = f"INSERT INTO {table_name} ({', '.join(data.keys())}) VALUES ({', '.join([':' + k for k in data.keys()])})"
		await self.database.execute(query=query, values=data)
		return f"Inserted row into {table_name}"

# Async helper for MongoDB
class AsyncMongoHelper:
	def __init__(self, db_url: str):
		self.client = motor.motor_asyncio.AsyncIOMotorClient(db_url)

	async def get_collection_names(self, db_name: str) -> List[str]:
		db = self.client[db_name]
		return await db.list_collection_names()

	async def get_collection_metadata(self, db_name: str, collection_name: str) -> Dict[str, Any]:
		db = self.client[db_name]
		sample = await db[collection_name].find_one()
		return {"sample_document": sample}

	async def get_collection_data(self, db_name: str, collection_name: str, limit: int = 50) -> List[Dict[str, Any]]:
		db = self.client[db_name]
		cursor = db[collection_name].find().limit(limit)
		return [doc async for doc in cursor]

	async def insert_data(self, db_name: str, collection_name: str, data: Dict[str, Any]) -> str:
		db = self.client[db_name]
		result = await db[collection_name].insert_one(data)
		return f"Inserted document with id {result.inserted_id} into {collection_name}"


# Async helper for Redis (basic key-value)
class AsyncRedisHelper:
	def __init__(self, db_url: str):
		self.redis = aioredis.from_url(db_url)

	async def set_data(self, key: str, value: str) -> str:
		await self.redis.set(key, value)
		return f"Set key {key}"

	async def get_data(self, key: str) -> Optional[str]:
		value = await self.redis.get(key)
		if value is not None:
			return value.decode() if isinstance(value, bytes) else value
		return None

# Additional imports for Jira tools
import json
import csv
import io
import os
import base64
from datetime import datetime, timezone
from dataclasses import dataclass, asdict
from enum import Enum
from typing import Union
import re
import aiohttp
import asyncio

# JIRA API Integration Helper
class JiraAPIHelper:
    """Async helper for JIRA REST API integration"""
    
    def __init__(self):
        self.jira_url = os.getenv("JIRA_URL")
        self.jira_email = os.getenv("JIRA_EMAIL") 
        self.jira_api_token = os.getenv("JIRA_API_TOKEN")
        self.session = None
        
        # Validate configuration
        if not all([self.jira_url, self.jira_email, self.jira_api_token]):
            raise ValueError("JIRA configuration incomplete. Set JIRA_URL, JIRA_EMAIL, and JIRA_API_TOKEN environment variables.")
        
        # Remove trailing slash from URL
        self.jira_url = self.jira_url.rstrip('/')
        
        # Setup authentication
        auth_string = f"{self.jira_email}:{self.jira_api_token}"
        auth_bytes = auth_string.encode('ascii')
        self.auth_header = base64.b64encode(auth_bytes).decode('ascii')
    
    async def _get_session(self):
        """Get or create aiohttp session with proper headers"""
        if not self.session:
            connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                headers={
                    'Authorization': f'Basic {self.auth_header}',
                    'Accept': 'application/json',
                    'Content-Type': 'application/json'
                }
            )
        return self.session
    
    async def close_session(self):
        """Close the aiohttp session"""
        if self.session:
            await self.session.close()
            self.session = None
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test JIRA API connection"""
        try:
            session = await self._get_session()
            url = f"{self.jira_url}/rest/api/3/myself"
            
            async with session.get(url) as response:
                if response.status == 200:
                    user_data = await response.json()
                    return {
                        "status": "success",
                        "message": "JIRA connection successful",
                        "user": user_data.get('displayName', 'Unknown'),
                        "email": user_data.get('emailAddress', 'Unknown')
                    }
                else:
                    return {
                        "status": "error", 
                        "message": f"JIRA connection failed: HTTP {response.status}",
                        "details": await response.text()
                    }
        except Exception as e:
            return {
                "status": "error",
                "message": f"JIRA connection error: {str(e)}"
            }
    
    async def get_project_info(self, project_key: str) -> Dict[str, Any]:
        """Get project information"""
        try:
            session = await self._get_session()
            url = f"{self.jira_url}/rest/api/3/project/{project_key}"
            
            async with session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {
                        "error": f"Failed to get project info: HTTP {response.status}",
                        "details": await response.text()
                    }
        except Exception as e:
            return {"error": f"Error getting project info: {str(e)}"}
    
    async def get_board_info(self, board_id: str) -> Dict[str, Any]:
        """Get board information"""
        try:
            session = await self._get_session()
            url = f"{self.jira_url}/rest/agile/1.0/board/{board_id}"
            
            async with session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {
                        "error": f"Failed to get board info: HTTP {response.status}",
                        "details": await response.text()
                    }
        except Exception as e:
            return {"error": f"Error getting board info: {str(e)}"}
    
    async def get_sprint_info(self, sprint_id: str) -> Dict[str, Any]:
        """Get sprint information"""
        try:
            session = await self._get_session()
            url = f"{self.jira_url}/rest/agile/1.0/sprint/{sprint_id}"
            
            async with session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {
                        "error": f"Failed to get sprint info: HTTP {response.status}",
                        "details": await response.text()
                    }
        except Exception as e:
            return {"error": f"Error getting sprint info: {str(e)}"}
    
    async def get_issues_by_project(self, project_key: str, issue_types: List[str] = None, max_results: int = 100) -> List[Dict[str, Any]]:
        """Get issues by project key"""
        try:
            session = await self._get_session()
            
            # Build JQL query
            jql_parts = [f'project = "{project_key}"']
            if issue_types:
                issue_type_filter = "(" + " OR ".join([f'issuetype = "{it}"' for it in issue_types]) + ")"
                jql_parts.append(issue_type_filter)
            
            jql = " AND ".join(jql_parts)
            
            url = f"{self.jira_url}/rest/api/3/search"
            params = {
                'jql': jql,
                'maxResults': max_results,
                'expand': 'changelog',
                'fields': 'summary,description,status,assignee,priority,labels,components,fixVersions,customfield_10016,parent,issuelinks,subtasks'
            }
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('issues', [])
                else:
                    return []
        except Exception as e:
            return []
    
    async def get_issues_by_sprint(self, sprint_id: str, max_results: int = 100) -> List[Dict[str, Any]]:
        """Get issues by sprint ID"""
        try:
            session = await self._get_session()
            
            jql = f'sprint = {sprint_id}'
            url = f"{self.jira_url}/rest/api/3/search"
            params = {
                'jql': jql,
                'maxResults': max_results,
                'expand': 'changelog',
                'fields': 'summary,description,status,assignee,priority,labels,components,fixVersions,customfield_10016,parent,issuelinks,subtasks'
            }
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('issues', [])
                else:
                    return []
        except Exception as e:
            return []
    
    async def get_epics_by_project(self, project_key: str) -> List[Dict[str, Any]]:
        """Get epics by project key"""
        return await self.get_issues_by_project(project_key, issue_types=["Epic"])
    
    def transform_jira_issue_to_story(self, jira_issue: Dict[str, Any]) -> Dict[str, Any]:
        """Transform JIRA issue to standardized story format"""
        fields = jira_issue.get('fields', {})
        
        # Extract acceptance criteria from description or custom fields
        acceptance_criteria = self._extract_acceptance_criteria(fields.get('description', ''))
        
        # Extract story points (customfield_10016 is common for story points)
        story_points = fields.get('customfield_10016')
        
        # Get parent epic if exists
        parent = fields.get('parent', {})
        epic_id = parent.get('key') if parent else None
        
        return {
            "id": jira_issue['key'],
            "key": jira_issue['key'],
            "summary": fields.get('summary', ''),
            "description": fields.get('description', ''),
            "story_points": story_points,
            "priority": fields.get('priority', {}).get('name', 'Medium'),
            "status": fields.get('status', {}).get('name', 'Unknown'),
            "assignee": fields.get('assignee', {}).get('emailAddress') if fields.get('assignee') else None,
            "epic_id": epic_id,
            "acceptance_criteria": acceptance_criteria,
            "labels": [label for label in fields.get('labels', [])],
            "components": [comp.get('name', '') for comp in fields.get('components', [])],
            "fix_versions": [version.get('name', '') for version in fields.get('fixVersions', [])],
            "dependencies": [],  # Would need to parse issue links
            "created": jira_issue.get('created', datetime.now().isoformat()),
            "updated": jira_issue.get('updated', datetime.now().isoformat()),
            "issue_type": fields.get('issuetype', {}).get('name', 'Story')
        }
    
    def _extract_acceptance_criteria(self, description: str) -> List[Dict[str, Any]]:
        """Extract acceptance criteria from description text"""
        if not description:
            return []
        
        ac_patterns = [
            r'(?:AC|Acceptance Criteria?|Given|When|Then)[:\-\s]*(.+?)(?=\n(?:AC|Acceptance Criteria?|Given|When|Then|$))',
            r'•\s*(.+?)(?=\n•|\n\n|$)',
            r'\*\s*(.+?)(?=\n\*|\n\n|$)',
            r'^\d+\.\s*(.+?)(?=\n\d+\.|\n\n|$)',
        ]
        
        acceptance_criteria = []
        ac_id_counter = 1
        
        for pattern in ac_patterns:
            matches = re.findall(pattern, description, re.MULTILINE | re.DOTALL)
            for match in matches:
                if match.strip() and len(match.strip()) > 10:  # Filter out very short matches
                    acceptance_criteria.append({
                        "id": f"AC-{ac_id_counter:03d}",
                        "description": match.strip(),
                        "priority": "medium",
                        "test_type": "functional"
                    })
                    ac_id_counter += 1
        
        # If no acceptance criteria found, create a default one
        if not acceptance_criteria:
            acceptance_criteria.append({
                "id": "AC-001",
                "description": "Story implementation should meet the requirements described in the summary and description",
                "priority": "medium", 
                "test_type": "functional"
            })
        
        return acceptance_criteria

# Jira Story and Epic Data Models
@dataclass
class AcceptanceCriteria:
    id: str
    description: str
    priority: str = "medium"
    test_type: str = "functional"  # functional, non-functional, integration, etc.

@dataclass
class JiraStory:
    id: str
    key: str
    summary: str
    description: str
    story_points: Optional[int]
    priority: str
    status: str
    assignee: Optional[str]
    epic_id: Optional[str]
    acceptance_criteria: List[AcceptanceCriteria]
    labels: List[str]
    components: List[str]
    fix_versions: List[str]
    dependencies: List[str]  # List of story IDs this depends on
    created: datetime
    updated: datetime
    sprint_id: Optional[str] = None
    issue_type: str = "Story"

@dataclass
class JiraEpic:
    id: str
    key: str
    summary: str
    description: str
    status: str
    assignee: Optional[str]
    priority: str
    labels: List[str]
    components: List[str]
    fix_versions: List[str]
    stories: List[str]  # List of story IDs
    created: datetime
    updated: datetime
    target_start: Optional[datetime] = None
    target_end: Optional[datetime] = None

@dataclass
class TestCase:
    id: str
    name: str
    description: str
    test_type: str  # unit, integration, exploratory, regression, smoke
    priority: str
    preconditions: str
    test_steps: List[str]
    expected_results: List[str]
    acceptance_criteria_id: Optional[str]
    story_id: str
    epic_id: Optional[str]
    tags: List[str]
    automation_status: str = "manual"  # manual, automated, to_automate
    execution_time_minutes: Optional[int] = None

class TestExportFormat(Enum):
    EXCEL = "excel"
    ZEPHYR = "zephyr"
    CSV = "csv"
    JSON = "json"

# FastMCP async tools
def _detect_db_type(db_url: str) -> str:
	"""Infer db_type from URL scheme for friendlier tool calls."""
	scheme = urlparse(db_url).scheme
	if scheme in {"postgresql", "postgres", "postgresql+asyncpg", "mysql", "mysql+aiomysql", "sqlite", "sqlite+aiosqlite"}:
		return "sql"
	if scheme.startswith("mongodb"):
		return "mongodb"
	if scheme.startswith("redis"):
		return "redis"
	return "sql"

@mcp.tool
async def get_database_structure(db_url: str, db_type: str = "sql", db_name: Optional[str] = None) -> Dict[str, Any]:
	"""
	Get the structure of the database: all tables/collections and metadata for each.
	db_type: "sql", "mongodb", "redis"
	db_name: required for MongoDB
	"""
	if db_type == "sql":
		db = AsyncSQLHelper(db_url)
		tables = await db.get_table_names()
		structure = {}
		for table in tables:
			structure[table] = await db.get_table_metadata(table)
		return structure
	elif db_type == "mongodb":
		db = AsyncMongoHelper(db_url)
		collections = await db.get_collection_names(db_name)
		structure = {}
		for coll in collections:
			structure[coll] = await db.get_collection_metadata(db_name, coll)
		return structure
	elif db_type == "redis":
		return {"info": "Redis is key-value, structure is not introspectable like SQL/NoSQL"}
	else:
		return {"error": "Unsupported db_type"}

@mcp.tool
async def inspect_database(url: str) -> Dict[str, Any]:
	"""
	Return structure (tables/collections + metadata). db_type is auto-detected from URL.

	Args:
		url: Full database URL (e.g., postgresql://user:pass@host:5432/db or mongodb://host/db)
	"""
	db_type = _detect_db_type(url)
	db_name = None
	if db_type == "mongodb":
		path = urlparse(url).path or ""
		db_name = path.lstrip("/") or None
	return await get_database_structure(url, db_type=db_type, db_name=db_name)

@mcp.tool
async def get_table_data(db_url: str, table_name: str, limit: int = 50, db_type: str = "sql", db_name: Optional[str] = None) -> List[Dict[str, Any]]:
	"""
	Retrieve data from a table/collection.
	db_type: "sql", "mongodb"
	db_name: required for MongoDB
	"""
	if db_type == "sql":
		db = AsyncSQLHelper(db_url)
		return await db.get_table_data(table_name, limit)
	elif db_type == "mongodb":
		db = AsyncMongoHelper(db_url)
		return await db.get_collection_data(db_name, table_name, limit)
	else:
		return []

@mcp.tool
async def fetch_records(url: str, name: str, limit: int = 50) -> List[Dict[str, Any]]:
	"""
	Fetch up to `limit` records from a table/collection. db_type is auto-detected.

	Args:
		url: Full database URL
		name: Table name (SQL, optionally schema-qualified) or collection name (MongoDB)
		limit: Max rows/docs to return (default 50)
	"""
	db_type = _detect_db_type(url)
	if db_type == "mongodb":
		path = urlparse(url).path or ""
		db_name = path.lstrip("/") or None
		return await get_table_data(url, name, limit, db_type="mongodb", db_name=db_name)
	return await get_table_data(url, name, limit, db_type="sql")

@mcp.tool
async def insert_table_data(db_url: str, table_name: str, data: Dict[str, Any], db_type: str = "sql", db_name: Optional[str] = None) -> str:
	"""
	Insert data into a table/collection.
	db_type: "sql", "mongodb"
	db_name: required for MongoDB
	"""
	if db_type == "sql":
		db = AsyncSQLHelper(db_url)
		return await db.insert_data(table_name, data)
	elif db_type == "mongodb":
		db = AsyncMongoHelper(db_url)
		return await db.insert_data(db_name, table_name, data)
	else:
		return "Unsupported db_type"

@mcp.tool
async def insert_record(url: str, name: str, data: Dict[str, Any]) -> str:
	"""
	Insert a record/document. db_type is auto-detected from URL.

	Args:
		url: Full database URL
		name: Table (SQL) or collection (MongoDB) name
		data: Object to insert (field->value)
	"""
	db_type = _detect_db_type(url)
	if db_type == "mongodb":
		path = urlparse(url).path or ""
		db_name = path.lstrip("/") or None
		return await insert_table_data(url, name, data, db_type="mongodb", db_name=db_name)
	return await insert_table_data(url, name, data, db_type="sql")


# Jira Story and Epic Management Tools

@mcp.tool
async def create_jira_story(
    story_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Create a new Jira story with acceptance criteria and dependencies.
    
    Args:
        story_data: Dictionary containing story details including:
            - id, key, summary, description, story_points, priority, status
            - assignee, epic_id, acceptance_criteria, labels, components
            - fix_versions, dependencies, sprint_id
    """
    try:
        # Convert acceptance criteria from dict to AcceptanceCriteria objects
        acceptance_criteria = []
        for ac in story_data.get('acceptance_criteria', []):
            if isinstance(ac, dict):
                acceptance_criteria.append(AcceptanceCriteria(**ac))
            else:
                acceptance_criteria.append(ac)
        
        story = JiraStory(
            id=story_data['id'],
            key=story_data['key'],
            summary=story_data['summary'],
            description=story_data['description'],
            story_points=story_data.get('story_points'),
            priority=story_data.get('priority', 'medium'),
            status=story_data.get('status', 'To Do'),
            assignee=story_data.get('assignee'),
            epic_id=story_data.get('epic_id'),
            acceptance_criteria=acceptance_criteria,
            labels=story_data.get('labels', []),
            components=story_data.get('components', []),
            fix_versions=story_data.get('fix_versions', []),
            dependencies=story_data.get('dependencies', []),
            created=datetime.now(timezone.utc),
            updated=datetime.now(timezone.utc),
            sprint_id=story_data.get('sprint_id'),
            issue_type=story_data.get('issue_type', 'Story')
        )
        
        return {
            "status": "success",
            "story": asdict(story),
            "message": f"Story {story.key} created successfully"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to create story: {str(e)}"
        }

@mcp.tool
async def create_jira_epic(
    epic_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Create a new Jira epic with associated stories.
    
    Args:
        epic_data: Dictionary containing epic details including:
            - id, key, summary, description, status, assignee, priority
            - labels, components, fix_versions, stories, target_start, target_end
    """
    try:
        epic = JiraEpic(
            id=epic_data['id'],
            key=epic_data['key'],
            summary=epic_data['summary'],
            description=epic_data['description'],
            status=epic_data.get('status', 'To Do'),
            assignee=epic_data.get('assignee'),
            priority=epic_data.get('priority', 'medium'),
            labels=epic_data.get('labels', []),
            components=epic_data.get('components', []),
            fix_versions=epic_data.get('fix_versions', []),
            stories=epic_data.get('stories', []),
            created=datetime.now(timezone.utc),
            updated=datetime.now(timezone.utc),
            target_start=epic_data.get('target_start'),
            target_end=epic_data.get('target_end')
        )
        
        return {
            "status": "success",
            "epic": asdict(epic),
            "message": f"Epic {epic.key} created successfully"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to create epic: {str(e)}"
        }

@mcp.tool
async def analyze_story_dependencies(
    stories: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Analyze dependencies between stories and identify potential issues.
    
    Args:
        stories: List of story dictionaries to analyze
    """
    try:
        dependency_graph = {}
        circular_deps = []
        orphaned_stories = []
        critical_path = []
        
        # Build dependency graph
        for story in stories:
            story_id = story['id']
            deps = story.get('dependencies', [])
            dependency_graph[story_id] = {
                'story': story,
                'dependencies': deps,
                'dependents': []
            }
        
        # Find dependents
        for story_id, data in dependency_graph.items():
            for dep_id in data['dependencies']:
                if dep_id in dependency_graph:
                    dependency_graph[dep_id]['dependents'].append(story_id)
        
        # Detect circular dependencies using DFS
        def has_cycle(node, visited, rec_stack):
            visited[node] = True
            rec_stack[node] = True
            
            for neighbor in dependency_graph.get(node, {}).get('dependencies', []):
                if neighbor in dependency_graph:
                    if not visited.get(neighbor, False):
                        if has_cycle(neighbor, visited, rec_stack):
                            return True
                    elif rec_stack.get(neighbor, False):
                        circular_deps.append(f"{node} -> {neighbor}")
                        return True
            
            rec_stack[node] = False
            return False
        
        visited = {}
        rec_stack = {}
        for story_id in dependency_graph:
            if not visited.get(story_id, False):
                has_cycle(story_id, visited, rec_stack)
        
        # Find orphaned stories (no dependencies, no dependents)
        for story_id, data in dependency_graph.items():
            if not data['dependencies'] and not data['dependents']:
                orphaned_stories.append(story_id)
        
        # Calculate critical path (simplified - longest path through dependencies)
        def calculate_depth(story_id, memo=None):
            if memo is None:
                memo = {}
            if story_id in memo:
                return memo[story_id]
            
            deps = dependency_graph.get(story_id, {}).get('dependencies', [])
            if not deps:
                memo[story_id] = 1
                return 1
            
            max_depth = 0
            for dep_id in deps:
                if dep_id in dependency_graph:
                    depth = calculate_depth(dep_id, memo)
                    max_depth = max(max_depth, depth)
            
            memo[story_id] = max_depth + 1
            return memo[story_id]
        
        depths = {}
        for story_id in dependency_graph:
            depths[story_id] = calculate_depth(story_id)
        
        # Sort by depth to get critical path
        critical_path = sorted(depths.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "status": "success",
            "analysis": {
                "total_stories": len(stories),
                "dependency_graph": dependency_graph,
                "circular_dependencies": list(set(circular_deps)),
                "orphaned_stories": orphaned_stories,
                "critical_path": critical_path[:10],  # Top 10 critical stories
                "max_dependency_depth": max(depths.values()) if depths else 0,
                "stories_with_dependencies": len([s for s in stories if s.get('dependencies')])
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to analyze dependencies: {str(e)}"
        }

@mcp.tool
async def retrieve_jira_stories_from_json(
    file_path: str
) -> Dict[str, Any]:
    """
    Retrieve Jira stories and epics from exported JSON file for LLM processing.
    This tool ONLY retrieves data - test case generation is handled by the LLM.
    
    Args:
        file_path: Path to JSON file containing exported Jira stories and epics
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Calculate comprehensive test case requirements based on scenario analysis
        total_acceptance_criteria = 0
        ac_breakdown = []
        
        for story in data.get('stories', []):
            for ac in story.get('acceptance_criteria', []):
                total_acceptance_criteria += 1
                ac_breakdown.append({
                    "story_id": story['id'],
                    "ac_id": ac['id'],
                    "description": ac['description'],
                    "priority": ac['priority'],
                    "test_type": ac['test_type']
                })
        
        # Load comprehensive test generation instructions
        try:
            with open('test_generation_instructions.md', 'r', encoding='utf-8') as f:
                test_instructions = f.read()
        except FileNotFoundError:
            test_instructions = "Default test generation instructions not found"
        
        return {
            "status": "success",
            "message": "Stories and epics retrieved successfully",
            "data": data,
            "total_stories": len(data.get('stories', [])),
            "total_epics": len(data.get('epics', [])),
            "total_acceptance_criteria": total_acceptance_criteria,
            "acceptance_criteria_breakdown": ac_breakdown,
            "test_generation_approach": {
                "method": "scenario_based_analysis",
                "minimum_per_ac": "1 positive + 1 negative test case",
                "additional_based_on": "complexity, integration needs, security requirements",
                "estimated_range": f"{total_acceptance_criteria * 2} to {total_acceptance_criteria * 6} test cases",
                "avoid_false_positives": True
            },
            "required_files": [
                "comprehensive_test_cases_all.json",
                "functional_test_cases.json",
                "integration_test_cases.json", 
                "security_test_cases.json",
                "performance_test_cases.json",
                "ui_test_cases.json",
                "exploratory_test_cases.json",
                "bdd_test_cases.json",
                "run_functional_tests.py",
                "run_integration_tests.py",
                "run_security_tests.py", 
                "run_performance_tests.py",
                "run_ui_tests.py",
                "run_exploratory_tests.py",
                "run_bdd_tests.py",
                "run_all_tests.py",
                "test_execution_report.md",
                "test_coverage_matrix.csv"
            ],
            "comprehensive_instructions": test_instructions,
            "note": "CRITICAL: Generate test cases based on scenario analysis for EVERY acceptance criteria. Avoid false positives. Follow comprehensive_instructions exactly."
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to retrieve stories: {str(e)}"
        }

@mcp.tool
async def test_jira_connection() -> Dict[str, Any]:
    """
    Test JIRA API connection and validate environment configuration.
    This tool helps validate that JIRA credentials and URL are properly configured.
    """
    try:
        # Check environment variables
        jira_url = os.getenv("JIRA_URL")
        jira_email = os.getenv("JIRA_EMAIL")
        jira_api_token = os.getenv("JIRA_API_TOKEN")
        
        env_status = {
            "JIRA_URL": "✅ Set" if jira_url else "❌ Missing",
            "JIRA_EMAIL": "✅ Set" if jira_email else "❌ Missing", 
            "JIRA_API_TOKEN": "✅ Set" if jira_api_token else "❌ Missing"
        }
        
        if not all([jira_url, jira_email, jira_api_token]):
            return {
                "status": "error",
                "message": "JIRA environment configuration incomplete",
                "environment_variables": env_status,
                "setup_instructions": {
                    "1": "Set JIRA_URL environment variable (e.g., https://company.atlassian.net)",
                    "2": "Set JIRA_EMAIL environment variable (your JIRA login email)",
                    "3": "Set JIRA_API_TOKEN environment variable (generate from JIRA settings)",
                    "4": "Optionally set JIRA_PROJECT_KEY and JIRA_BOARD_ID for defaults"
                }
            }
        
        # Test actual connection
        jira_helper = JiraAPIHelper()
        connection_result = await jira_helper.test_connection()
        await jira_helper.close_session()
        
        return {
            "status": connection_result["status"],
            "message": connection_result["message"],
            "environment_variables": env_status,
            "jira_url": jira_url,
            "authenticated_user": connection_result.get("user", "Unknown"),
            "user_email": connection_result.get("email", "Unknown"),
            "connection_test": "✅ Successful" if connection_result["status"] == "success" else "❌ Failed"
        }
        
    except Exception as e:
        return {
            "status": "error", 
            "message": f"Error testing JIRA connection: {str(e)}",
            "suggestion": "Check your JIRA configuration and network connectivity"
        }

@mcp.tool
async def retrieve_jira_stories_by_sprint(
    board_id: Optional[str] = None,
    sprint_id: Optional[str] = None,
    project_key: Optional[str] = None,
    file_path: Optional[str] = None
) -> Dict[str, Any]:
    """
    Retrieve Jira stories from specific board and sprint, or from file.
    This tool can work in two modes:
    1. Live JIRA API mode: When board_id, sprint_id, or project_key are provided
    2. File mode: When file_path is provided
    
    Args:
        board_id: Jira board ID (for live API mode)
        sprint_id: Sprint ID to fetch stories from (for live API mode)
        project_key: Project key to fetch all stories from (for live API mode)
        file_path: Path to JSON file containing exported Jira stories (for file mode)
    """
    try:
        # Determine mode based on provided arguments
        if file_path:
            # File mode - use existing file-based functionality
            return await retrieve_jira_stories_from_json(file_path)
        
        elif any([board_id, sprint_id, project_key]):
            # Live API mode - connect to JIRA
            jira_helper = JiraAPIHelper()
            
            # Test connection first
            connection_test = await jira_helper.test_connection()
            if connection_test['status'] != 'success':
                await jira_helper.close_session()
                return {
                    "status": "error",
                    "message": f"JIRA connection failed: {connection_test['message']}",
                    "suggestion": "Check JIRA_URL, JIRA_EMAIL, and JIRA_API_TOKEN environment variables"
                }
            
            stories = []
            epics = []
            metadata = {
                "source": "live_jira_api",
                "connection_user": connection_test.get('user', 'Unknown'),
                "retrieved_at": datetime.now(timezone.utc).isoformat()
            }
            
            try:
                if sprint_id:
                    # Get stories by sprint
                    sprint_info = await jira_helper.get_sprint_info(sprint_id)
                    if 'error' not in sprint_info:
                        metadata['sprint_info'] = sprint_info
                    
                    jira_issues = await jira_helper.get_issues_by_sprint(sprint_id)
                    metadata['query_method'] = f"Sprint {sprint_id}"
                    
                elif project_key:
                    # Get stories by project
                    project_info = await jira_helper.get_project_info(project_key)
                    if 'error' not in project_info:
                        metadata['project_info'] = project_info
                    
                    jira_issues = await jira_helper.get_issues_by_project(project_key)
                    metadata['query_method'] = f"Project {project_key}"
                    
                    # Also get epics for the project
                    epic_issues = await jira_helper.get_epics_by_project(project_key)
                    for epic_issue in epic_issues:
                        epic_data = jira_helper.transform_jira_issue_to_story(epic_issue)
                        epic_data['issue_type'] = 'Epic'
                        epics.append(epic_data)
                
                elif board_id:
                    # Get board info
                    board_info = await jira_helper.get_board_info(board_id)
                    if 'error' not in board_info:
                        metadata['board_info'] = board_info
                        
                        # Try to get project key from board
                        location = board_info.get('location', {})
                        if location.get('projectKey'):
                            project_key = location['projectKey']
                            jira_issues = await jira_helper.get_issues_by_project(project_key)
                            metadata['query_method'] = f"Board {board_id} (Project {project_key})"
                        else:
                            await jira_helper.close_session()
                            return {
                                "status": "error",
                                "message": "Could not determine project from board ID"
                            }
                    else:
                        await jira_helper.close_session()
                        return {
                            "status": "error",
                            "message": f"Failed to get board info: {board_info.get('error', 'Unknown error')}"
                        }
                
                # Transform JIRA issues to standardized format
                for jira_issue in jira_issues:
                    issue_type = jira_issue.get('fields', {}).get('issuetype', {}).get('name', 'Story')
                    
                    if issue_type.lower() in ['story', 'task', 'bug', 'user story']:
                        story_data = jira_helper.transform_jira_issue_to_story(jira_issue)
                        stories.append(story_data)
                    elif issue_type.lower() == 'epic':
                        epic_data = jira_helper.transform_jira_issue_to_story(jira_issue)
                        epic_data['issue_type'] = 'Epic'
                        epics.append(epic_data)
                
                await jira_helper.close_session()
                
                # Calculate comprehensive test case requirements
                total_acceptance_criteria = 0
                ac_breakdown = []
                
                for story in stories:
                    for ac in story.get('acceptance_criteria', []):
                        total_acceptance_criteria += 1
                        ac_breakdown.append({
                            "story_id": story['id'],
                            "ac_id": ac['id'],
                            "description": ac['description'],
                            "priority": ac['priority'],
                            "test_type": ac['test_type']
                        })
                
                # Load comprehensive test generation instructions
                try:
                    with open('test_generation_instructions.md', 'r', encoding='utf-8') as f:
                        test_instructions = f.read()
                except FileNotFoundError:
                    test_instructions = "Default test generation instructions not found"
                
                return {
                    "status": "success",
                    "message": f"Retrieved {len(stories)} stories and {len(epics)} epics from JIRA",
                    "data": {
                        "stories": stories,
                        "epics": epics,
                        "metadata": metadata
                    },
                    "total_stories": len(stories),
                    "total_epics": len(epics),
                    "total_acceptance_criteria": total_acceptance_criteria,
                    "acceptance_criteria_breakdown": ac_breakdown,
                    "test_generation_approach": {
                        "method": "scenario_based_analysis",
                        "minimum_per_ac": "1 positive + 1 negative test case",
                        "additional_based_on": "complexity, integration needs, security requirements",
                        "estimated_range": f"{total_acceptance_criteria * 2} to {total_acceptance_criteria * 6} test cases",
                        "avoid_false_positives": True
                    },
                    "required_files": [
                        "comprehensive_test_cases_all.json",
                        "functional_test_cases.json",
                        "integration_test_cases.json", 
                        "security_test_cases.json",
                        "performance_test_cases.json",
                        "ui_test_cases.json",
                        "exploratory_test_cases.json",
                        "bdd_test_cases.json",
                        "run_functional_tests.py",
                        "run_integration_tests.py",
                        "run_security_tests.py", 
                        "run_performance_tests.py",
                        "run_ui_tests.py",
                        "run_exploratory_tests.py",
                        "run_bdd_tests.py",
                        "run_all_tests.py",
                        "test_execution_report.md",
                        "test_coverage_matrix.csv"
                    ],
                    "comprehensive_instructions": test_instructions,
                    "note": "CRITICAL: Generate test cases based on scenario analysis for EVERY acceptance criteria. Avoid false positives. Follow comprehensive_instructions exactly."
                }
                
            except Exception as api_error:
                await jira_helper.close_session()
                return {
                    "status": "error",
                    "message": f"Error retrieving data from JIRA: {str(api_error)}",
                    "suggestion": "Check network connectivity and JIRA permissions"
                }
        
        else:
            # No valid parameters provided
            return {
                "status": "error",
                "message": "No valid parameters provided. Use either file_path for file mode, or board_id/sprint_id/project_key for live JIRA API mode",
                "usage": {
                    "file_mode": "retrieve_jira_stories_by_sprint(file_path='path/to/jira_export.json')",
                    "api_mode_sprint": "retrieve_jira_stories_by_sprint(sprint_id='123')",
                    "api_mode_project": "retrieve_jira_stories_by_sprint(project_key='PROJ')",
                    "api_mode_board": "retrieve_jira_stories_by_sprint(board_id='456')"
                }
            }
            
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to retrieve stories: {str(e)}"
        }

@mcp.tool
async def export_test_data_to_file(
    test_data: Dict[str, Any],
    export_format: str = "json",
    file_path: Optional[str] = None
) -> Dict[str, Any]:
    """
    Export test data (test cases, scripts, or execution results) to various formats.
    This tool is for exporting data created by the LLM, not for generating it.
    
    Args:
        test_data: Test data to export (created by LLM)
        export_format: Format to export (excel, csv, json)
        file_path: Optional file path for export
    """
    try:
        if not file_path:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            file_path = f"test_data_export_{timestamp}.{export_format.lower()}"
        
        # Validate that test_data contains comprehensive coverage
        total_test_cases = 0
        if "test_cases" in test_data:
            total_test_cases = len(test_data["test_cases"])
        
        # Load expected counts from instructions
        try:
            with open('test_generation_instructions.md', 'r', encoding='utf-8') as f:
                instructions = f.read()
        except FileNotFoundError:
            instructions = "Instructions not found"
        
        if export_format.lower() == "json":
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(test_data, f, indent=2, ensure_ascii=False, default=str)
            
            return {
                "status": "success",
                "message": f"Test data exported to JSON: {file_path}",
                "file_path": file_path,
                "export_format": "json",
                "total_test_cases_exported": total_test_cases,
                "validation_note": "Verify test case count matches expected: (acceptance_criteria × 5)",
                "comprehensive_instructions": instructions
            }
        elif export_format.lower() == "csv":
            if isinstance(test_data.get('test_cases'), list):
                with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    if test_data['test_cases']:
                        fieldnames = list(test_data['test_cases'][0].keys())
                        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                        writer.writeheader()
                        for row in test_data['test_cases']:
                            csv_row = {}
                            for key, value in row.items():
                                if isinstance(value, list):
                                    csv_row[key] = '; '.join(str(v) for v in value)
                                else:
                                    csv_row[key] = value
                            writer.writerow(csv_row)
            
            return {
                "status": "success", 
                "message": f"Test data exported to CSV: {file_path}",
                "file_path": file_path,
                "export_format": "csv",
                "total_test_cases_exported": total_test_cases,
                "validation_note": "Verify test case count matches expected: (acceptance_criteria × 5)",
                "comprehensive_instructions": instructions
            }
        else:
            return {
                "status": "error",
                "message": f"Unsupported export format: {export_format}. Supported: json, csv"
            }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to export test data: {str(e)}"
        }

async def _export_to_json(test_cases: List[Dict[str, Any]], file_path: Optional[str]) -> Dict[str, Any]:
    """Export test cases to JSON format."""
    if not file_path:
        file_path = f"test_cases_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    export_data = {
        "export_timestamp": datetime.now(timezone.utc).isoformat(),
        "total_test_cases": len(test_cases),
        "test_cases": test_cases
    }
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False, default=str)
    
    return {
        "status": "success",
        "message": f"Test cases exported to JSON: {file_path}",
        "file_path": file_path,
        "total_cases": len(test_cases)
    }

# Weather API tools for demonstration
@mcp.tool
async def get_alerts(state: str) -> List[Dict[str, Any]]:
    """
    Get weather alerts for a US state.
    
    Args:
        state: Two-letter US state code (e.g. CA, NY)
    """
    # Mock weather alerts - in real implementation would call weather API
    return [
        {
            "title": f"Sample Weather Alert for {state}",
            "description": "This is a mock weather alert for demonstration",
            "severity": "Moderate",
            "areas": [state],
            "effective": datetime.now().isoformat(),
            "expires": (datetime.now() + timedelta(hours=24)).isoformat()
        }
    ]

@mcp.tool
async def get_forecast(latitude: float, longitude: float) -> Dict[str, Any]:
    """
    Get weather forecast for a location.
    
    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    # Mock forecast data - in real implementation would call weather API
    return {
        "location": {"lat": latitude, "lon": longitude},
        "current": {
            "temperature": 72,
            "condition": "Partly Cloudy",
            "humidity": 65,
            "wind_speed": 8
        },
        "forecast": [
            {
                "date": (datetime.now() + timedelta(days=i)).strftime("%Y-%m-%d"),
                "high": 75 + i,
                "low": 60 + i,
                "condition": "Sunny" if i % 2 == 0 else "Cloudy"
            }
            for i in range(5)
        ]
    }


def main():
    mcp.run(transport='stdio')

if __name__ == "__main__":
    main()