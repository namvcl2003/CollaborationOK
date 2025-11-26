import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

# Test database URL
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"

@pytest.fixture(scope="function")
def db_session():
    engine = create_engine(SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
def test_user(db_session):
    from app.models.user import User, Role
    from app.core.security import get_password_hash
    
    # Create role
    role = Role(RoleId=1, RoleName="Trợ lý", RoleLevel=1)
    db_session.add(role)
    db_session.commit()
    
    # Create user
    user = User(
        Username="testuser",
        Email="test@example.com",
        PasswordHash=get_password_hash("password123"),
        FullName="Test User",
        RoleId=1,
        IsActive=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    return user