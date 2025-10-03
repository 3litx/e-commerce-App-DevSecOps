"""
Security-focused tests for the e-commerce application
"""

import pytest
import json
import secrets
from flask import url_for
from app import create_app
from models import db
from models.models import User

class TestSecurity:
    """Security test cases"""
    
    @pytest.fixture
    def app(self):
        app = create_app('testing')
        with app.app_context():
            db.create_all()
            yield app
            db.drop_all()
    
    @pytest.fixture
    def client(self, app):
        return app.test_client()
    
    def test_sql_injection_prevention(self, client):
        """Test SQL injection prevention"""
        # Attempt SQL injection in login
        response = client.post('/auth/login', data={
            'email': "admin' OR '1'='1' --",
            'password': 'anything'
        })
        # Should not log in with SQL injection
        assert response.status_code != 302  # Should not redirect to success
    
    def test_xss_prevention(self, client):
        """Test XSS prevention in user input"""
        # Attempt XSS in product search
        response = client.get('/catalog?search=<script>alert("XSS")</script>')
        assert b'<script>' not in response.data
    
    def test_csrf_protection(self, client):
        """Test CSRF protection"""
        # Attempt to submit form without CSRF token
        response = client.post('/auth/register', data={
            'email': 'test@example.com',
            'password': 'password123',
            'first_name': 'Test',
            'last_name': 'User'
        }, follow_redirects=False)
        # Should not accept without proper CSRF protection
        assert response.status_code in [400, 403, 302]
    
    def test_password_complexity(self, client):
        """Test password complexity requirements"""
        weak_passwords = ['123', 'password', 'abc', '123456']
        
        for password in weak_passwords:
            response = client.post('/auth/register', data={
                'email': f'test{secrets.token_hex(4)}@example.com',
                'password': password,
                'first_name': 'Test',
                'last_name': 'User'
            })
            # Should reject weak passwords
            assert b'weak' in response.data.lower() or response.status_code != 302
    
    def test_authentication_required(self, client):
        """Test that authentication is required for protected routes"""
        protected_routes = [
            '/user/profile',
            '/cart',
            '/checkout',
            '/admin'
        ]
        
        for route in protected_routes:
            response = client.get(route, follow_redirects=False)
            assert response.status_code in [302, 401]  # Should redirect or deny
    
    def test_admin_authorization(self, client):
        """Test that admin routes require admin privileges"""
        # Create regular user
        user = User(
            email='user@example.com',
            first_name='Regular',
            last_name='User'
        )
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        # Login as regular user
        client.post('/auth/login', data={
            'email': 'user@example.com',
            'password': 'password123'
        })
        
        # Attempt to access admin routes
        admin_routes = ['/admin', '/admin/products', '/admin/orders']
        
        for route in admin_routes:
            response = client.get(route, follow_redirects=False)
            assert response.status_code in [302, 403]  # Should redirect or forbid
    
    def test_secure_headers(self, client):
        """Test that secure headers are present"""
        response = client.get('/')
        security_headers = [
            'X-Content-Type-Options',
            'X-Frame-Options', 
            'X-XSS-Protection',
            'Strict-Transport-Security'
        ]
        
        for header in security_headers:
            assert header in response.headers
    
    def test_session_security(self, client):
        """Test session security settings"""
        response = client.get('/')
        cookies = response.headers.getlist('Set-Cookie')
        
        session_cookie = next((c for c in cookies if 'session' in c), None)
        assert session_cookie is not None
        
        # Check secure flags
        assert 'HttpOnly' in session_cookie
        if 'https' in response.headers.get('Location', ''):
            assert 'Secure' in session_cookie
    
    def test_rate_limiting(self, client):
        """Test rate limiting on authentication endpoints"""
        for i in range(10):
            response = client.post('/auth/login', data={
                'email': f'test{i}@example.com',
                'password': 'wrongpassword'
            })
        
        # After multiple attempts, should be rate limited
        response = client.post('/auth/login', data={
            'email': 'test@example.com',
            'password': 'password'
        })
        assert response.status_code == 429  # Too Many Requests
