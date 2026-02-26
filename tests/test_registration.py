import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Testlerden önce veri tabanını oluşturmak ve testlerden sonra temizlemek için kullanılan test düzeneği."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Test sırasında veri tabanı bağlantısı oluşturur ve testten sonra bağlantıyı kapatır."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Veri tabanı ve 'users' tablosunun oluşturulmasını test eder."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "'users' tablosu veri tabanında bulunmalıdır."

def test_add_new_user(setup_database, connection):
    """Yeni bir kullanıcının eklenmesini test eder."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Kullanıcı veri tabanına eklenmiş olmalıdır."

# İşte yazabileceğiniz bazı testler:
def test_add_duplicate_user(setup_database):
    """Var olan kullanıcı adıyla ekleme yapmanın başarısız olduğunu test eder."""
    add_user('tekrar', 'tekrar@mail.com', '123')
    result = add_user('tekrar', 'baska@mail.com', '456')
    assert result is False, "Aynı kullanıcı adı tekrar eklenememeli."

def test_successful_auth(setup_database):
    """Başarılı girişi test eder."""
    add_user('ali', 'ali@mail.com', '12345')
    assert authenticate_user('ali', '12345') is True

def test_wrong_password_auth(setup_database):
    """Yanlış şifre ile girişin başarısız olduğunu test eder."""
    assert authenticate_user('ali', 'yanlis_sifre') is False