# tests/test_auth.py
from app import db
from app.models import User
def test_login_page_access(client):
    # 1. Делаем GET-запрос на страницу входа
    response = client.get('/login')
    
    # 2. Проверяем код ответа
    assert response.status_code == 200
    
    # 3. Проверяем текст (правильный синтаксис с or)
    html_text = response.data.decode('utf-8')
    assert "Вход" in html_text or "Пароль" in html_text

def test_access(client):
    data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123',
        'confirm': 'password123'
    }
    response = client.post('/register',data=data)
    
    assert response.status_code == 302
    

def test_login_page_fail(client, app):
    # 1. ПОДГОТОВКА: Создаем пользователя в тестовой базе
    with app.app_context():
        user = User(username='testuser', email='test@example.com')
        user.set_password('correct_password') # Устанавливаем ПРАВИЛЬНЫЙ пароль
        db.session.add(user)
        db.session.commit()

    # 2. ДЕЙСТВИЕ: Пытаемся залогиниться с НЕПРАВИЛЬНЫМ паролем
    data = {'email': 'test@example.com', 'password': 'wrong_password'}
    response = client.post('/login', data=data)
    
    # 3. ПРОВЕРКА: Остались на странице с ошибкой
    assert response.status_code == 200
    html_text = response.data.decode('utf-8')
    assert "Неверный email или пароль" in html_text


#Проверка кода ответа: assert response.status_code == 200

#Проверка текста на странице: assert "Успешно".encode() in response.data (в Flask response.data возвращает байты, поэтому русский текст нужно либо переводить в байты через .encode(), либо декодировать response.data.decode('utf-8')).

#Проверка базы данных: Делаешь запрос User.query.filter_by(email='...').first() и проверяешь, что он не равен None.