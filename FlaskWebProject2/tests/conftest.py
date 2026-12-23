import pytest
from app import create_app, db
from config import TestConfig
from app.models import User
@pytest.fixture
def app():
    # 1. Передаем конфиг прямо в фабрику!
    app = create_app(TestConfig) 
    
    # 2. Открываем контекст
    with app.app_context():
        # 3. Создаем таблицы
        db.create_all() 
        
        # 4. Отдаем приложение тесту (тест выполняется здесь)
        yield app 
        
        # 5. Очищаем базу ТОЛЬКО после того, как тест закончился
        db.session.remove()
        db.drop_all()

# --- Не забудь раскомментировать клиент! ---
@pytest.fixture
def client(app):
    return app.test_client()
@pytest.fixture
def auth_client(client, app):
    # Фикстура для залогиненного обычного пользователя
    with app.app_context():
        # 1. Создаем пользователя в базе
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()

    # 2. Логинимся под ним (отправляем POST на маршрут /login)
    client.post('/login', data={
        'email': 'test@example.com',
        'password': 'password123'
    }, follow_redirects=True)

    # 3. Возвращаем клиент, который уже авторизован
    return client

@pytest.fixture
def admin_client(client, app):
    # Фикстура для залогиненного админа
    with app.app_context():
        # 1. Создаем пользователя с ником 'admin'
        admin = User(username='admin', email='admin@example.com')
        admin.set_password('adminpass')
        db.session.add(admin)
        db.session.commit()

    # 2. Логинимся под ним
    client.post('/login', data={
        'email': 'admin@example.com',
        'password': 'adminpass'
    }, follow_redirects=True)

    # 3. Возвращаем клиент
    return client
