#!/usr/bin/env python3
"""
Setup and Test Script for Bonus Features
Helps initialize database, create test users, and verify setup
"""

import os
import sys
import time
from datetime import datetime

def print_section(title):
    """Print formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")

def test_redis_connection():
    """Test Redis connection"""
    print_section("Testing Redis Connection")
    try:
        import redis
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
        r = redis.from_url(redis_url)
        r.ping()
        print("✓ Redis connection successful")
        print(f"  URL: {redis_url}")
        return True
    except Exception as e:
        print(f"✗ Redis connection failed: {e}")
        print("  Make sure Redis is running:")
        print("    - Docker: docker-compose up -d redis")
        print("    - Local: redis-server")
        return False

def test_database_connection():
    """Test PostgreSQL connection"""
    print_section("Testing PostgreSQL Connection")
    try:
        from sqlalchemy import create_engine
        from sqlalchemy.exc import OperationalError
        
        db_url = os.getenv(
            'DATABASE_URL',
            'postgresql://postgres:postgres@localhost:5432/financial_analyzer'
        )
        engine = create_engine(db_url)
        connection = engine.connect()
        connection.close()
        print("✓ PostgreSQL connection successful")
        print(f"  URL: {db_url.split('@')[1] if '@' in db_url else db_url}")
        return True
    except OperationalError as e:
        print(f"✗ PostgreSQL connection failed: {e}")
        print("  Make sure PostgreSQL is running:")
        print("    - Docker: docker-compose up -d postgres")
        print("    - Local: pg_ctl -D /usr/local/var/postgres start")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def initialize_database():
    """Initialize database tables"""
    print_section("Initializing Database")
    try:
        from database import init_db
        init_db()
        print("✓ Database tables created successfully")
        return True
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        return False

def create_test_user():
    """Create a test user"""
    print_section("Creating Test User")
    try:
        from database import SessionLocal, create_user, get_user_by_email
        
        db = SessionLocal()
        
        # Check if test user exists
        existing_user = get_user_by_email(db, "test@example.com")
        if existing_user:
            print("ℹ Test user already exists")
            print(f"  Email: {existing_user.email}")
            print(f"  Username: {existing_user.username}")
            print(f"  API Key: {existing_user.api_key}")
            db.close()
            return existing_user.api_key
        
        # Create new test user
        user = create_user(
            db,
            email="test@example.com",
            username="testuser",
            full_name="Test User"
        )
        
        print("✓ Test user created successfully")
        print(f"  Email: {user.email}")
        print(f"  Username: {user.username}")
        print(f"  API Key: {user.api_key}")
        print("\n  ⚠️  Save this API key - you'll need it to test the API!")
        
        db.close()
        return user.api_key
        
    except Exception as e:
        print(f"✗ User creation failed: {e}")
        return None

def test_celery_worker():
    """Test Celery worker connection"""
    print_section("Testing Celery Worker")
    try:
        from celery_config import celery_app
        
        # Test basic task
        result = celery_app.send_task('celery_tasks.health_check')
        print(f"✓ Task submitted: {result.id}")
        
        # Wait for result (with timeout)
        try:
            response = result.get(timeout=5)
            print(f"✓ Worker is active and processing tasks")
            print(f"  Response: {response}")
            return True
        except Exception as e:
            print(f"⚠ Task submitted but worker may not be running")
            print(f"  Start worker with: celery -A celery_config worker --loglevel=info")
            return False
            
    except Exception as e:
        print(f"✗ Celery test failed: {e}")
        return False

def test_api_endpoint():
    """Test API endpoint with test user"""
    print_section("Testing API Endpoint")
    
    api_key = os.getenv('TEST_API_KEY')
    if not api_key:
        print("⚠ No TEST_API_KEY found in environment")
        print("  Run this script again after setting TEST_API_KEY")
        return False
    
    try:
        import requests
        
        # Test health endpoint
        response = requests.get('http://localhost:8000/health', timeout=5)
        if response.status_code == 200:
            print("✓ API health check passed")
        else:
            print(f"⚠ API health check returned {response.status_code}")
            
        # Test authenticated endpoint
        response = requests.get(
            'http://localhost:8000/history',
            headers={'X-API-Key': api_key},
            timeout=5
        )
        
        if response.status_code == 200:
            print("✓ Authenticated endpoint test passed")
            data = response.json()
            print(f"  Analyses in history: {data.get('total_returned', 0)}")
            return True
        else:
            print(f"⚠ Authenticated endpoint test failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to API")
        print("  Start API with: python main_with_bonus.py")
        print("  Or with Docker: docker-compose up -d api")
        return False
    except Exception as e:
        print(f"✗ API test failed: {e}")
        return False

def print_usage_instructions(api_key):
    """Print instructions for using the system"""
    print_section("Setup Complete! 🎉")
    
    print("Your Financial Document Analyzer is ready with bonus features:")
    print("\n📊 Services:")
    print("  • API:     http://localhost:8000")
    print("  • Docs:    http://localhost:8000/docs")
    print("  • Flower:  http://localhost:5555 (Celery monitoring)")
    
    print("\n🔑 Authentication:")
    print(f"  API Key: {api_key}")
    print("  Use this in X-API-Key header for all requests")
    
    print("\n📝 Quick Test:")
    print("""
  # Test with curl
  curl -X POST "http://localhost:8000/analyze" \\
    -H "X-API-Key: {api_key}" \\
    -F "file=@your_document.pdf" \\
    -F "query=Analyze this document" \\
    -F "async_processing=true"
    """.format(api_key=api_key))
    
    print("\n🐳 Docker Commands:")
    print("  Start:   docker-compose up -d")
    print("  Stop:    docker-compose down")
    print("  Logs:    docker-compose logs -f")
    print("  Scale:   docker-compose up -d --scale celery_worker=3")
    
    print("\n🔧 Celery Commands:")
    print("  Worker:  celery -A celery_config worker --loglevel=info")
    print("  Beat:    celery -A celery_config beat --loglevel=info")
    print("  Flower:  celery -A celery_config flower --port=5555")
    
    print("\n📚 Documentation:")
    print("  • BONUS_FEATURES.md - Complete bonus features guide")
    print("  • README_FIXED.md   - Main documentation")
    print("  • SETUP_GUIDE.md    - Setup instructions")

def main():
    """Main setup and test flow"""
    print("\n" + "=" * 70)
    print("  Financial Document Analyzer - Bonus Features Setup")
    print("=" * 70)
    
    print("\nThis script will:")
    print("  1. Test Redis connection")
    print("  2. Test PostgreSQL connection")
    print("  3. Initialize database tables")
    print("  4. Create test user")
    print("  5. Test Celery worker")
    print("  6. Test API endpoint")
    
    input("\nPress Enter to continue...")
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Run tests
    results = {
        'redis': test_redis_connection(),
        'database': test_database_connection(),
    }
    
    if not all([results['redis'], results['database']]):
        print("\n❌ Prerequisites not met. Please fix the issues above and try again.")
        sys.exit(1)
    
    # Initialize database
    results['init_db'] = initialize_database()
    if not results['init_db']:
        print("\n❌ Database initialization failed.")
        sys.exit(1)
    
    # Create test user
    api_key = create_test_user()
    if not api_key:
        print("\n❌ Test user creation failed.")
        sys.exit(1)
    
    # Set API key for subsequent tests
    os.environ['TEST_API_KEY'] = api_key
    
    # Test Celery (optional)
    test_celery_worker()
    
    # Test API (optional)
    test_api_endpoint()
    
    # Print usage instructions
    print_usage_instructions(api_key)
    
    print("\n✅ Setup completed successfully!\n")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
