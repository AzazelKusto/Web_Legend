# tests/test_routes.py

from app import db
from app.models import User

#Если хочешь, чтобы тестовый клиент сам прошёл по редиректу и проверил, что открылась страница логина, используй параметр follow_redirects=True:
def test_guest_index_access(client):
    response = client.get('/',follow_redirects=True)
    
    # Гость видит приветственную страницу begin.html (код 200)
    assert response.status_code == 200
    
    html_text = response.data.decode('utf-8')
    # Вставь сюда уникальный текст с твоей страницы begin.html
    assert "Твой ежедневный заряд" in html_text or "Начать бесплатно" in html_text
    
def test_admin_add_vibe(admin_client):
    # Убираем follow_redirects=True, чтобы поймать любой неожиданный редирект
    response = admin_client.get('/add_vibe')
    
    # Если пустило — код строго 200
    assert response.status_code == 200
    
    # Дополнительно убеждаемся, что открылась именно форма добавления
    html_text = response.data.decode('utf-8')
    assert "Добавить новый Вайб" in html_text
    
    #Помнишь, в conftest.py мы создавали админа с username='admin'. В твоём маршруте add_vibe стоит проверка if current_user.username != 'admin':. Поэтому этот тест реально проверяет ту самую строчку кода.
    #А теперь, когда будешь писать парный тест (test_regular_user_cannot_add_vibe с фикстурой auth_client), ты уже не сможешь просто проверить код 200 — там как раз нужно убедиться, что происходит редирект (status_code == 302) или что в ответе есть текст "У вас нет прав".
   
def test_client_add_vibe_fail(auth_client):
    response = auth_client.get('/add_vibe',follow_redirects=True)
    #Когда сервер делает redirect(...) (код 302), он возвращает пустое тело ответа и заголовок Location. Текст "У вас нет прав" (который улетел в flash) хранится в куке сессии и отрисуется только на следующей странице, куда тебя перекинут.
    #Если не добавить follow_redirects=True, то response.data будет пустым, и assert "У вас нет прав" in html_text упадёт.
    assert response.status_code == 200

    html_text = response.data.decode('utf-8')
    assert "У вас нет прав" in html_text
    
    #Вариант 2 Если тебе принципиально проверить сам факт запрета и редиректа без перехода, то код должен быть такой (и без проверки текста, потому что тела ответа при 302 нет):
    # Убеждаемся, что перекидывает на главную (main.index)
    #assert '/' in response.headers['Location']