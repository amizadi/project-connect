"""
Database connection and models for PostgreSQL integration.

This module handles SQLAlchemy configuration, database models,
and session management using modern SQLAlchemy 2.0 patterns.
"""

from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship, Session
from config.settings import settings
from typing import Generator, Optional

# SQLAlchemy 2.0 Base class
Base = declarative_base()

# Global variables for engine and session
engine: Optional[object] = None
SessionLocal: Optional[sessionmaker] = None


def init_db():
    """
    Initialize database connection and create all tables.
    
    This function should be called during application startup.
    """
    global engine, SessionLocal
    
    # Check if database configuration is available
    if not settings.database_url:
        print("⚠️ Database URL not configured. Skipping database initialization.")
        print("💡 Set DB_HOST, DB_USER, DB_PASSWORD, DB_NAME environment variables to enable database.")
        return
    
    try:
        # Create SQLAlchemy engine with 2.0 style
        engine = create_engine(
            settings.database_url,
            echo=settings.debug,  # Show SQL queries in debug mode
            future=True,  # Enable SQLAlchemy 2.0 features
            pool_pre_ping=True  # Verify connections before use
        )
        
        # Create session factory
        SessionLocal = sessionmaker(
            bind=engine,
            autoflush=False,
            autocommit=False,
            future=True  # Enable SQLAlchemy 2.0 features
        )
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        print("✅ Database connection established successfully!")
        print("✅ Database tables created/verified!")
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        print("📝 Application will continue without database functionality.")
        engine = None
        SessionLocal = None


# SQLAlchemy Models

class User(Base):
    """User model with standardized field names."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    national_id = Column(String(50), unique=True, nullable=False, index=True)
    phone_number = Column(String(20), unique=True, nullable=False, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)  # Should be hashed in production
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"


class Menu(Base):
    """Menu model with multi-language support and hierarchy."""
    __tablename__ = "menus"
    
    id = Column(Integer, primary_key=True, index=True)
    name_en = Column(String(100), nullable=False)
    name_fa = Column(String(100), nullable=False) 
    name_ar = Column(String(100), nullable=False)
    route = Column(String(200), nullable=True)  # URL route for the menu item
    parent_id = Column(Integer, ForeignKey("menus.id"), nullable=True)
    
    # Self-referential relationship for menu hierarchy
    children = relationship("Menu", backref="parent", remote_side=[id])
    
    def __repr__(self):
        return f"<Menu(id={self.id}, name_en='{self.name_en}')>"


# Dependency Injection Functions

def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency for FastAPI.
    
    Yields:
        Database session for use in API endpoints
        
    Usage:
        @app.get("/users/")
        async def get_users(db: Session = Depends(get_db)):
            return db.query(User).all()
    """
    if SessionLocal is None:
        raise Exception("Database not initialized. Check your database configuration.")
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_or_none() -> Generator[Optional[Session], None, None]:
    """
    Database session dependency that returns None if database is not available.
    
    This is useful for graceful degradation when database is not configured.
    
    Yields:
        Database session or None if database is not available
    """
    if SessionLocal is None:
        yield None
    else:
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()