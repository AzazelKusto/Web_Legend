from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename
import os
from app import db
from app.models import Vibe, SavedVibe

admin_bp = Blueprint('admin', __name__)

# --- 3. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ (ВОТ СЮДА) ---
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    # Проверяем, есть ли точка в имени и входит ли расширение в список разрешенных
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@admin_bp.route("/add_vibe", methods=["GET", "POST"])
@login_required
def add_vibe():
    if current_user.username != 'admin':
        flash('У вас нет прав на добавление контента', 'danger')
        return redirect(url_for('main.index'))

    if request.method == "POST":
        title = request.form.get("title")
        text = request.form.get("text")
        category = request.form.get("category")
        
        image_url = request.form.get("image_url")
        video_url = request.form.get("video_url")

        image_file = request.files.get("image_file")
        if image_file and image_file.filename != '':
            
            # --- ПРИМЕНЯЕМ НАШУ ФУНКЦИЮ ЗДЕСЬ ---
            if allowed_file(image_file.filename):
                filename = secure_filename(image_file.filename)
                save_path = os.path.join(current_app.root_path, 'static', 'uploads', 'images', filename)
                image_file.save(save_path)
                image_url = f'/static/uploads/images/{filename}'
            else:
                flash('Ошибка: Недопустимый формат файла. Можно только PNG, JPG, JPEG, GIF, WEBP.', 'danger')
                return redirect(url_for('admin.add_vibe'))
            # ------------------------------------

        new_vibe = Vibe(title=title, text=text, image_url=image_url, video_url=video_url, category=category)
        
        try:
            db.session.add(new_vibe)
            db.session.commit()
            flash('Вайб успешно добавлен!', 'success')
            return redirect(url_for('main.index'))
        except Exception as e:
            flash(f'Ошибка: {e}', 'danger')

    return render_template("add_vibe.html")

@admin_bp.route("/delete_vibe/<int:vibe_id>", methods=["POST"])
@login_required
def delete_vibe(vibe_id):
    if current_user.username != 'admin':
        flash('У вас нет прав', 'danger')
        return redirect(url_for('main.index'))
        
    vibe = Vibe.query.get_or_404(vibe_id)
    
    # 1. Сначала удаляем все связи этого вайба с избранным у пользователей
    SavedVibe.query.filter_by(vibe_id=vibe.id).delete()
    
    # 2. Теперь удаляем сам вайб
    db.session.delete(vibe)
    db.session.commit()
    
    flash('Вайб и его сохранения удалены из базы', 'success')
    return redirect(url_for('main.index'))

@admin_bp.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(e):
    flash('Ошибка: Файл слишком большой! Максимальный размер — 50 МБ.', 'danger')
    return redirect(url_for('admin.add_vibe'))