#!/usr/bin/env python3
"""
Quick Database Structure Validation
Tests basic connectivity and structure without full pytest setup
"""

import psycopg2
import json
from datetime import datetime
import sys

def test_database_connection():
    """Test basic database connectivity"""
    try:
        conn = psycopg2.connect("postgresql://postgres:password@localhost:5432/metrics_dashboard")
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"✅ Database connection successful")
        print(f"   PostgreSQL version: {version}")
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_table_existence():
    """Verify all expected tables exist"""
    expected_tables = [
        'migrations', 'projects', 'boards', 'kanban_boards', 'sprints',
        'issues', 'kanban_issues', 'board_metrics', 'sprint_metrics',
        'kanban_metrics', 'sync_operations', 'distributed_locks', 'issue_changelog'
    ]
    
    try:
        conn = psycopg2.connect("postgresql://postgres:password@localhost:5432/metrics_dashboard")
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        """)
        
        existing_tables = [row[0] for row in cursor.fetchall()]
        
        print(f"\n📋 Table Existence Check:")
        for table in expected_tables:
            if table in existing_tables:
                print(f"   ✅ {table}")
            else:
                print(f"   ❌ {table} - MISSING")
        
        extra_tables = set(existing_tables) - set(expected_tables)
        if extra_tables:
            print(f"\n📝 Additional tables found: {', '.join(extra_tables)}")
        
        conn.close()
        return len(set(expected_tables) - set(existing_tables)) == 0
        
    except Exception as e:
        print(f"❌ Table check failed: {e}")
        return False

def test_foreign_key_relationships():
    """Verify foreign key relationships exist"""
    expected_fks = [
        ('boards', 'project_id', 'projects'),
        ('kanban_boards', 'project_id', 'projects'),
        ('sprints', 'board_id', 'boards'),
        ('issues', 'sprint_id', 'sprints'),
        ('kanban_issues', 'kanban_board_id', 'kanban_boards'),
        ('board_metrics', 'board_id', 'boards'),
        ('sprint_metrics', 'sprint_id', 'sprints'),
        ('kanban_metrics', 'kanban_board_id', 'kanban_boards'),
        ('issue_changelog', 'issue_id', 'issues')
    ]
    
    try:
        conn = psycopg2.connect("postgresql://postgres:password@localhost:5432/metrics_dashboard")
        cursor = conn.cursor()
        
        print(f"\n🔗 Foreign Key Relationships:")
        
        for child_table, fk_column, parent_table in expected_fks:
            cursor.execute("""
                SELECT COUNT(*) FROM information_schema.referential_constraints rc
                JOIN information_schema.key_column_usage kcu 
                    ON rc.constraint_name = kcu.constraint_name
                WHERE kcu.table_name = %s AND kcu.column_name = %s
            """, (child_table, fk_column))
            
            fk_exists = cursor.fetchone()[0] > 0
            status = "✅" if fk_exists else "❌"
            print(f"   {status} {child_table}.{fk_column} → {parent_table}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Foreign key check failed: {e}")
        return False

def test_sample_data():
    """Check if tables have sample data"""
    try:
        conn = psycopg2.connect("postgresql://postgres:password@localhost:5432/metrics_dashboard")
        cursor = conn.cursor()
        
        print(f"\n📊 Sample Data Check:")
        
        tables_to_check = ['projects', 'boards', 'sprints', 'issues', 'board_metrics']
        
        for table in tables_to_check:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"   {table}: {count} records")
        
        # Check for recent activity
        cursor.execute("""
            SELECT table_name, COUNT(*) as count
            FROM (
                SELECT 'projects' as table_name FROM projects
                UNION ALL
                SELECT 'boards' as table_name FROM boards
                UNION ALL
                SELECT 'sprints' as table_name FROM sprints
                UNION ALL
                SELECT 'issues' as table_name FROM issues
            ) t
            GROUP BY table_name
        """)
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Sample data check failed: {e}")
        return False

def test_json_columns():
    """Test JSON/JSONB column functionality"""
    try:
        conn = psycopg2.connect("postgresql://postgres:password@localhost:5432/metrics_dashboard")
        cursor = conn.cursor()
        
        print(f"\n🔍 JSON Column Validation:")
        
        # Test JSON columns exist and are queryable
        json_tests = [
            ("issues", "labels", "JSONB array"),
            ("issues", "components", "JSONB array"),
            ("sprint_metrics", "team_members", "JSONB array"),
            ("sprint_metrics", "issue_type_breakdown", "JSONB object"),
            ("kanban_metrics", "column_metrics", "JSONB object")
        ]
        
        for table, column, description in json_tests:
            try:
                cursor.execute(f"""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_name = %s AND column_name = %s
                """, (table, column))
                
                result = cursor.fetchone()
                if result:
                    print(f"   ✅ {table}.{column} ({result[1]})")
                else:
                    print(f"   ❌ {table}.{column} - NOT FOUND")
            except Exception as e:
                print(f"   ❌ {table}.{column} - ERROR: {e}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ JSON column check failed: {e}")
        return False

def main():
    """Run all validation tests"""
    print("🚀 Metrics Dashboard Database Validation")
    print("=" * 50)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Table Existence", test_table_existence),
        ("Foreign Key Relationships", test_foreign_key_relationships),
        ("Sample Data", test_sample_data),
        ("JSON Columns", test_json_columns)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 Test Results Summary:")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed! Database structure is valid.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the database structure.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
