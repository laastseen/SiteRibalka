import os
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from PIL import Image
import secrets
from config import Config
from models import db, User, FishingLocation, FishSpecies, LocationFish, Article, Discussion
from forms import LoginForm, FishingLocationForm, FishSpeciesForm, LocationFishForm, ArticleForm, DiscussionForm
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

# Инициализация расширений
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Пожалуйста, войдите для доступа к этой странице.'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def save_image(image_file, folder=''):
    """Сохраняет изображение и возвращает имя файла"""
    if not image_file or image_file == '':
        return None

    # Если это строка (уже существующее имя файла), возвращаем как есть
    if isinstance(image_file, str):
        return image_file

    # Если это файловый объект
    if hasattr(image_file, 'filename') and image_file.filename:
        random_hex = secrets.token_hex(8)
        _, f_ext = os.path.splitext(image_file.filename)
        filename = random_hex + f_ext
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], folder, filename)

        # Создаем папку если её нет
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        try:
            # Обрабатываем изображение
            output_size = (800, 600) if folder == '' else (400, 300)
            i = Image.open(image_file)
            i.thumbnail(output_size)
            i.save(file_path)
            return filename
        except Exception as e:
            print(f"Error saving image: {e}")
            return None

    return None


def init_db():
    """Инициализация базы данных с тестовыми данными"""
    with app.app_context():
        db.create_all()

        # Создаем администратора если его нет
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                password_hash=generate_password_hash('admin123')
            )
            db.session.add(admin)

        # Добавляем тестовые виды рыб если их нет
        if FishSpecies.query.count() == 0:
            fish_species = [
                FishSpecies(name='Щука', description='Хищная рыба, обитает в зарослях водной растительности.'),
                FishSpecies(name='Окунь', description='Стайная хищная рыба, встречается повсеместно.'),
                FishSpecies(name='Лещ', description='Мирная рыба, предпочитает глубокие участки с илистым дном.'),
                FishSpecies(name='Плотва', description='Мирная рыба, обитает в прибрежной зоне.'),
                FishSpecies(name='Карась', description='Выносливая рыба, живет в стоячих водоемах.'),
                FishSpecies(name='Судак', description='Хищник, предпочитает чистую воду с течением.'),
                FishSpecies(name='Язь', description='Всеядная рыба, держится на течении у дна.'),
            ]
            db.session.add_all(fish_species)

        # Добавляем тестовые статьи если их нет
        if Article.query.count() == 0:
            articles = [
                Article(
                    title='Плюсы рыбалки в Вологодской области',
                    content='''• Богатое разнообразие водоемов: реки, озера, водохранилища
• Чистая экология многих водоемов
• Богатые ихтиофауной угодья
• Красивая природа и живописные места
• Развитая инфраструктура для рыбаков''',
                    category='fact'
                ),
                Article(
                    title='Недостатки рыбалки в регионе',
                    content='''• Сложные погодные условия
• Отдаленность некоторых перспективных мест
• Комар и мошка в летний период
• Сезонные ограничения на ловлю
• Необходимость специального транспорта для доступа к некоторым местам''',
                    category='fact'
                ),
                Article(
                    title='Советы начинающим рыбакам',
                    content='''• Изучите правила рыболовства в регионе
• Всегда проверяйте прогноз погоды
• Берите с собой репелленты от насекомых
• Имейте запасные снасти
• Уважайте природу и других рыбаков''',
                    category='tip'
                ),
                Article(
                    title='Основное снаряжение',
                    content='''• Удочки разных типов (поплавочная, спиннинг, фидер)
• Катушки и запасные шпули
• Лески и повадки разной толщины
• Набор приманок и наживок
• Подсачек и садок
• Эхолот (по возможности)
• Аптечка и средства безопасности''',
                    category='gear'
                )
            ]
            db.session.add_all(articles)

        db.session.commit()


# Маршруты для пользовательской части
@app.route('/')
def index():
    featured_locations = FishingLocation.query.filter_by(is_featured=True).all()
    facts = Article.query.filter_by(category='fact').all()
    tips = Article.query.filter_by(category='tip').limit(3).all()

    # Если нет фактов в базе, создадим временные
    if not facts:
        facts = [
            type('Fact', (), {
                'title': 'Плюсы рыбалки в Вологодской области',
                'content': '''• Богатое разнообразие водоемов: реки, озера, водохранилища
• Чистая экология многих водоемов
• Богатые ихтиофауной угодья
• Красивая природа и живописные места
• Развитая инфраструктура для рыбаков''',
                'category': 'fact'
            })(),
            type('Fact', (), {
                'title': 'Недостатки рыбалки в регионе',
                'content': '''• Сложные погодные условия
• Отдаленность некоторых перспективных мест
• Комар и мошка в летний период
• Сезонные ограничения на ловлю
• Необходимость специального транспорта для доступа к некоторым местам''',
                'category': 'fact'
            })()
        ]

    return render_template('index.html',
                           featured_locations=featured_locations,
                           facts=facts,
                           tips=tips)

@app.route('/locations')
def locations():
    fish_filter = request.args.getlist('fish')
    search = request.args.get('search', '')

    query = FishingLocation.query

    if search:
        query = query.filter(FishingLocation.title.ilike(f'%{search}%'))

    if fish_filter:
        query = query.join(LocationFish).filter(LocationFish.fish_id.in_(fish_filter))

    locations = query.distinct().all()
    all_fish = FishSpecies.query.all()

    return render_template('locations.html',
                           locations=locations,
                           all_fish=all_fish,
                           selected_fish=fish_filter,
                           search=search)


@app.route('/location/<int:location_id>')
def location_detail(location_id):
    location = FishingLocation.query.get_or_404(location_id)
    return render_template('location_detail.html', location=location)


@app.route('/gear')
def gear():
    gear_articles = Article.query.filter_by(category='gear').all()
    return render_template('gear.html', articles=gear_articles)


@app.route('/discussions')
def discussions():
    discussions_list = Discussion.query.order_by(Discussion.updated_at.desc()).all()
    return render_template('discussions.html', discussions=discussions_list)


# Аутентификация
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin_dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            flash('Вы успешно вошли в систему!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Неверное имя пользователя или пароль', 'danger')

    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))


# Админ-панель
@app.route('/admin')
@login_required
def admin_dashboard():
    stats = {
        'locations_count': FishingLocation.query.count(),
        'fish_species_count': FishSpecies.query.count(),
        'articles_count': Article.query.count(),
        'discussions_count': Discussion.query.count()
    }
    return render_template('admin/dashboard.html', stats=stats)


# CRUD для рыбных мест
@app.route('/admin/locations')
@login_required
def admin_locations():
    locations = FishingLocation.query.all()
    return render_template('admin/locations.html', locations=locations)


@app.route('/admin/location/new', methods=['GET', 'POST'])
@login_required
def new_location():
    form = FishingLocationForm()
    if form.validate_on_submit():
        filename = save_image(form.cover_image.data) if form.cover_image.data else None

        location = FishingLocation(
            title=form.title.data,
            description=form.description.data,
            coordinates=form.coordinates.data,
            cover_image=filename,
            is_featured=form.is_featured.data
        )

        db.session.add(location)
        db.session.commit()
        flash('Рыбное место успешно добавлено!', 'success')
        return redirect(url_for('admin_locations'))

    return render_template('admin/location_form.html', form=form, title='Новое место')


@app.route('/admin/location/<int:location_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_location(location_id):
    location = FishingLocation.query.get_or_404(location_id)
    form = FishingLocationForm(obj=location)

    if form.validate_on_submit():
        if form.cover_image.data and hasattr(form.cover_image.data, 'filename') and form.cover_image.data.filename:
            location.cover_image = save_image(form.cover_image.data)

        location.title = form.title.data
        location.description = form.description.data
        location.coordinates = form.coordinates.data
        location.is_featured = form.is_featured.data

        db.session.commit()
        flash('Рыбное место успешно обновлено!', 'success')
        return redirect(url_for('admin_locations'))

    return render_template('admin/location_form.html', form=form, location=location, title='Редактирование места')


@app.route('/admin/location/<int:location_id>/delete', methods=['POST'])
@login_required
def delete_location(location_id):
    location = FishingLocation.query.get_or_404(location_id)
    db.session.delete(location)
    db.session.commit()
    flash('Рыбное место успешно удалено!', 'success')
    return redirect(url_for('admin_locations'))


# CRUD для видов рыб
@app.route('/admin/fish-species')
@login_required
def admin_fish_species():
    fish_species = FishSpecies.query.all()
    return render_template('admin/fish_species.html', fish_species=fish_species)


@app.route('/admin/fish-species/new', methods=['GET', 'POST'])
@login_required
def new_fish_species():
    form = FishSpeciesForm()
    if form.validate_on_submit():
        filename = save_image(form.image.data, 'fish') if form.image.data else None

        fish = FishSpecies(
            name=form.name.data,
            description=form.description.data,
            image=filename
        )

        db.session.add(fish)
        db.session.commit()
        flash('Вид рыбы успешно добавлен!', 'success')
        return redirect(url_for('admin_fish_species'))

    return render_template('admin/fish_species_form.html', form=form, title='Новый вид рыбы')


@app.route('/admin/fish-species/<int:fish_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_fish_species(fish_id):
    fish = FishSpecies.query.get_or_404(fish_id)
    form = FishSpeciesForm(obj=fish)

    if form.validate_on_submit():
        # Проверяем, загружен ли новый файл
        if form.image.data and hasattr(form.image.data, 'filename') and form.image.data.filename:
            fish.image = save_image(form.image.data, 'fish')
        elif request.form.get('remove_image'):
            fish.image = None

        fish.name = form.name.data
        fish.description = form.description.data

        db.session.commit()
        flash('Вид рыбы успешно обновлен!', 'success')
        return redirect(url_for('admin_fish_species'))

    return render_template('admin/fish_species_form.html', form=form, fish=fish, title='Редактирование вида рыбы')


@app.route('/admin/fish-species/<int:fish_id>/delete', methods=['POST'])
@login_required
def delete_fish_species(fish_id):
    fish = FishSpecies.query.get_or_404(fish_id)

    # Проверяем, используется ли вид рыбы в каких-то местах
    if fish.location_fish:
        flash('Нельзя удалить вид рыбы, который используется в рыбных местах!', 'danger')
        return redirect(url_for('admin_fish_species'))

    db.session.delete(fish)
    db.session.commit()
    flash('Вид рыбы успешно удален!', 'success')
    return redirect(url_for('admin_fish_species'))


# CRUD для связи место-рыба
@app.route('/admin/location/<int:location_id>/fish')
@login_required
def admin_location_fish(location_id):
    location = FishingLocation.query.get_or_404(location_id)
    form = LocationFishForm()
    form.fish_id.choices = [(fish.id, fish.name) for fish in FishSpecies.query.all()]
    return render_template('admin/location_fish.html', location=location, form=form)


@app.route('/admin/location/<int:location_id>/fish/add', methods=['POST'])
@login_required
def add_location_fish(location_id):
    form = LocationFishForm()
    form.fish_id.choices = [(fish.id, fish.name) for fish in FishSpecies.query.all()]

    if form.validate_on_submit():
        location_fish = LocationFish(
            location_id=location_id,
            fish_id=form.fish_id.data,
            best_season=form.best_season.data,
            best_time_of_day=form.best_time_of_day.data,
            fishing_method=form.fishing_method.data,
            bait=form.bait.data
        )

        db.session.add(location_fish)
        db.session.commit()
        flash('Информация о рыбе добавлена!', 'success')

    return redirect(url_for('admin_location_fish', location_id=location_id))


@app.route('/admin/location-fish/<int:location_fish_id>/delete', methods=['POST'])
@login_required
def delete_location_fish(location_fish_id):
    location_fish = LocationFish.query.get_or_404(location_fish_id)
    location_id = location_fish.location_id
    db.session.delete(location_fish)
    db.session.commit()
    flash('Информация о рыбе удалена!', 'success')
    return redirect(url_for('admin_location_fish', location_id=location_id))


# CRUD для статей
@app.route('/admin/articles')
@login_required
def admin_articles():
    articles = Article.query.all()
    return render_template('admin/articles.html', articles=articles)


@app.route('/admin/article/new', methods=['GET', 'POST'])
@login_required
def new_article():
    form = ArticleForm()
    if form.validate_on_submit():
        filename = save_image(form.image.data, 'articles') if form.image.data else None

        article = Article(
            title=form.title.data,
            content=form.content.data,
            category=form.category.data,
            image=filename
        )

        db.session.add(article)
        db.session.commit()
        flash('Статья успешно добавлена!', 'success')
        return redirect(url_for('admin_articles'))

    return render_template('admin/article_form.html', form=form, title='Новая статья')


@app.route('/admin/article/<int:article_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_article(article_id):
    article = Article.query.get_or_404(article_id)
    form = ArticleForm(obj=article)

    if form.validate_on_submit():
        # Проверяем, загружен ли новый файл
        if form.image.data and hasattr(form.image.data, 'filename') and form.image.data.filename:
            article.image = save_image(form.image.data, 'articles')
        elif request.form.get('remove_image'):
            article.image = None

        article.title = form.title.data
        article.content = form.content.data
        article.category = form.category.data
        article.updated_at = datetime.utcnow()

        db.session.commit()
        flash('Статья успешно обновлена!', 'success')
        return redirect(url_for('admin_articles'))

    return render_template('admin/article_form.html', form=form, article=article, title='Редактирование статьи')


@app.route('/admin/article/<int:article_id>/delete', methods=['POST'])
@login_required
def delete_article(article_id):
    article = Article.query.get_or_404(article_id)
    db.session.delete(article)
    db.session.commit()
    flash('Статья успешно удалена!', 'success')
    return redirect(url_for('admin_articles'))


# CRUD для обсуждений
@app.route('/admin/discussions')
@login_required
def admin_discussions():
    discussions = Discussion.query.all()
    return render_template('admin/discussions.html', discussions=discussions)


@app.route('/admin/discussion/new', methods=['GET', 'POST'])
@login_required
def new_discussion():
    form = DiscussionForm()
    if form.validate_on_submit():
        discussion = Discussion(
            title=form.title.data,
            content=form.content.data,
            admin_post=form.admin_post.data,
            is_closed=form.is_closed.data
        )

        db.session.add(discussion)
        db.session.commit()
        flash('Обсуждение успешно создано!', 'success')
        return redirect(url_for('admin_discussions'))

    return render_template('admin/discussion_form.html', form=form, title='Новое обсуждение')


@app.route('/admin/discussion/<int:discussion_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_discussion(discussion_id):
    discussion = Discussion.query.get_or_404(discussion_id)
    form = DiscussionForm(obj=discussion)

    if form.validate_on_submit():
        discussion.title = form.title.data
        discussion.content = form.content.data
        discussion.admin_post = form.admin_post.data
        discussion.is_closed = form.is_closed.data
        discussion.updated_at = datetime.utcnow()

        db.session.commit()
        flash('Обсуждение успешно обновлено!', 'success')
        return redirect(url_for('admin_discussions'))

    return render_template('admin/discussion_form.html', form=form, discussion=discussion,
                           title='Редактирование обсуждения')


@app.route('/admin/discussion/<int:discussion_id>/delete', methods=['POST'])
@login_required
def delete_discussion(discussion_id):
    discussion = Discussion.query.get_or_404(discussion_id)
    db.session.delete(discussion)
    db.session.commit()
    flash('Обсуждение успешно удалено!', 'success')
    return redirect(url_for('admin_discussions'))


if __name__ == '__main__':
    init_db()
    app.run(debug=True)