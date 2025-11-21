from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, BooleanField, SelectField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, Optional
from config import Config

class LoginForm(FlaskForm):
    username = StringField('Логин', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')

class FishingLocationForm(FlaskForm):
    title = StringField('Название места', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Описание', validators=[DataRequired()])
    coordinates = StringField('Координаты', validators=[Optional()])
    cover_image = FileField('Обложка', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Только изображения!')
    ])
    is_featured = BooleanField('Показать в карусели на главной')
    submit = SubmitField('Сохранить')

class FishSpeciesForm(FlaskForm):
    name = StringField('Название рыбы', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Описание')
    image = FileField('Изображение', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Только изображения!')
    ])
    submit = SubmitField('Сохранить')

class LocationFishForm(FlaskForm):
    fish_id = SelectField('Рыба', coerce=int, validators=[DataRequired()])
    best_season = StringField('Лучший сезон', validators=[Optional(), Length(max=200)])
    best_time_of_day = StringField('Лучшее время суток', validators=[Optional(), Length(max=100)])
    fishing_method = TextAreaField('Способы ловли')
    bait = TextAreaField('Приманки и наживки')
    submit = SubmitField('Добавить')

class ArticleForm(FlaskForm):
    title = StringField('Заголовок', validators=[DataRequired(), Length(max=200)])
    content = TextAreaField('Содержание', validators=[DataRequired()])
    category = SelectField('Категория', choices=[
        ('fact', 'Факт'),
        ('tip', 'Совет'),
        ('gear', 'Снаряжение')
    ], validators=[DataRequired()])
    image = FileField('Изображение', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Только изображения!')
    ])
    submit = SubmitField('Сохранить')

class DiscussionForm(FlaskForm):
    title = StringField('Тема обсуждения', validators=[DataRequired(), Length(max=200)])
    content = TextAreaField('Содержание', validators=[DataRequired()])
    admin_post = TextAreaField('Ответ администратора')
    is_closed = BooleanField('Закрыть обсуждение')
    submit = SubmitField('Сохранить')