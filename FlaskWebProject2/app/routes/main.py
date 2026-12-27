from flask import Blueprint, flash, render_template, redirect, request, url_for
from flask_login import login_required, current_user
from app import db
from app.models import Vibe, SavedVibe
import random
from datetime import date
from sqlalchemy import or_
main_bp = Blueprint('main', __name__)

@main_bp.route("/")
@main_bp.route("/index")
def index():
    if not current_user.is_authenticated:
        return render_template("begin.html")

    all_vibes = Vibe.query.all()
    day_seed = int(date.today().strftime("%Y%m%d"))
    rng = random.Random(day_seed)
    rng.shuffle(all_vibes)
    daily_vibes = all_vibes[:3]

    # ВОТ ЭТА СТРОКА НУЖНА:
    
    saved_ids = {sv.vibe_id for sv in SavedVibe.query.filter_by(user_id=current_user.id).all()}
    return render_template(
        "index.html",
        vibes=daily_vibes,
        saved_ids=saved_ids,
    )


@main_bp.route("/greet", methods=["GET","POST"])  
def greet():
    return render_template("begin.html")  # Возвращаем ответ
@main_bp.route("/remove_favorite/<int:saved_id>", methods=["POST"])
@login_required
def remove_favorite(saved_id):
    # Ищем запись по ID и проверяем, что она принадлежит текущему пользователю
    item = SavedVibe.query.filter_by(id=saved_id, user_id=current_user.id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    flash('Удалено из избранного', 'info')
    return redirect(url_for('main.favorites'))

@main_bp.route("/save/<int:vibe_id>", methods=["POST"])
@login_required
def save_vibe(vibe_id):
    existing = SavedVibe.query.filter_by(
        user_id=current_user.id, vibe_id=vibe_id
    ).first()

    if existing:
        flash('Ты уже сохранил это!', 'info')
    else:
        saved = SavedVibe(user_id=current_user.id, vibe_id=vibe_id)
        db.session.add(saved)
        db.session.commit()
        flash('Добавлено в избранное! ❤️', 'success')

    return redirect(url_for('main.index'))

@main_bp.route("/vibe/<int:vibe_id>")
@login_required
def vibe_detail(vibe_id):
    vibe = Vibe.query.get_or_404(vibe_id)
    return render_template("vibe_detail.html", vibe=vibe)

@main_bp.route("/favorites")
@login_required
def favorites():
    # Достаем все сохраненные вайбы текущего пользователя, сортируем по дате (новые сверху)
    # Благодаря relationship в модели SavedVibe, у нас есть доступ к объекту vibe
    saved_items = SavedVibe.query.filter_by(user_id=current_user.id).order_by(SavedVibe.saved_at.desc()).all()
    # 1. Берём номер страницы из URL, по умолчанию 1
    page = request.args.get("page", 1, type=int)

    # 2. Делаем пагинированный запрос
    pagination = SavedVibe.query.filter_by(user_id=current_user.id)\
        .order_by(SavedVibe.saved_at.desc())\
        .paginate(page=page, per_page=6, error_out=False)
    
    return render_template("favorites.html", saved_items=pagination)

@main_bp.route("/archive", methods=["GET","POST"])  
@login_required
def archive():
    page = request.args.get("page", 1, type=int)
    category = request.args.get("category")
    q = request.args.get("q", "").strip()

    query = Vibe.query

    # Фильтр по категории (если выбран)
    if category:
        query = query.filter_by(category=category)

    # Поиск по названию и тексту (если введён)
    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(Vibe.title.ilike(like), Vibe.text.ilike(like))
        )

    pagination = query.order_by(Vibe.created_at.desc())\
        .paginate(page=page, per_page=6, error_out=False)

    # Уникальные категории для кнопок-фильтров
    categories = [
        c[0] for c in db.session.query(Vibe.category).distinct().all() if c[0]
    ]

    return render_template(
        "archive.html",
        vibes=pagination,
        categories=categories,
        current_category=category,
        search_query=q
    )