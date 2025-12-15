from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, \
    IntegerField, TextAreaField, DateField, SelectMultipleField
from wtforms.validators import DataRequired, Email

class LoginForm(FlaskForm):
    email = StringField('Почта', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    remember_me = BooleanField('Запомнить меня')
    submit = SubmitField('Войти')

class RegisterForm(FlaskForm):
    surname = StringField('Фамилия', validators=[DataRequired()])
    name = StringField('Имя', validators=[DataRequired()])
    age = IntegerField('Возраст', validators=[DataRequired()])
    position = StringField('Должность', validators=[DataRequired()])
    speciality = StringField('Специальность', validators=[DataRequired()])
    address = StringField('Адрес модуля', validators=[DataRequired()])
    email = StringField('Почта', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    password_again = PasswordField('Повторите пароль', validators=[DataRequired()])
    submit = SubmitField('Зарегистрироваться')

class JobForm(FlaskForm):
    job = StringField('Описание работы', validators=[DataRequired()])
    work_size = IntegerField('Объем работы в часах', validators=[DataRequired()])
    collaborators = StringField('ID участников (через запятую)')
    start_date = DateField('Дата начала')
    end_date = DateField('Дата окончания')
    is_finished = BooleanField('Завершена')
    submit = SubmitField('Сохранить')

class DepartmentForm(FlaskForm):
    title = StringField('Название департамента', validators=[DataRequired()])
    members = StringField('ID участников (через запятую)', validators=[DataRequired()])
    email = StringField('Email департамента', validators=[DataRequired(), Email()])
    submit = SubmitField('Сохранить')