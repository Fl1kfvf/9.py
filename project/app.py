from flask import Flask, render_template, redirect, request, url_for
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Jobs, Department, Category, jobs_to_category
from forms import LoginForm, RegisterForm, JobForm, DepartmentForm
import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mars_explorer_secret_key_2024'

login_manager = LoginManager()
login_manager.init_app(app)

engine = create_engine('sqlite:///mars_explorer.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
db_session = Session()

def create_test_data():
    if not db_session.query(User).first():
        captain = User(
            surname="Vova",
            name="Adidas",
            age=21,
            position="captain",
            speciality="research engineer",
            address="module_1",
            email="chief",
            hashed_password=generate_password_hash("123456")
        )
        db_session.add(captain)

        colonists = [
            User(surname="Smith", name="John", age=25, position="engineer",
                 speciality="mechanical engineer", address="module_1",
                 email="john@mars.org", hashed_password=generate_password_hash("pass1")),
            User(surname="Johnson", name="Emma", age=30, position="scientist",
                 speciality="geologist", address="module_2",
                 email="emma@mars.org", hashed_password=generate_password_hash("pass2")),
            User(surname="Brown", name="Michael", age=22, position="technician",
                 speciality="electrical engineer", address="module_1",
                 email="michael@mars.org", hashed_password=generate_password_hash("pass3")),
            User(surname="Davis", name="Sarah", age=28, position="doctor",
                 speciality="medical officer", address="module_3",
                 email="sarah@mars.org", hashed_password=generate_password_hash("pass4")),
            User(surname="Wilson", name="David", age=35, position="chief",
                 speciality="operations manager", address="module_2",
                 email="david@mars.org", hashed_password=generate_password_hash("pass5"))
        ]
        db_session.add_all(colonists)
#!!!!!!
        categories = [
            Category(name="Строительство"),
            Category(name="Исследования"),
            Category(name="Техническое обслуживание"),
            Category(name="Научные работы")
        ]
        db_session.add_all(categories)
#!!!!!!
        job = Jobs(
            team_leader=1,
            job="deployment of residential modules 1 and 2",
            work_size=15,
            collaborators="2, 3",
            start_date=datetime.datetime.now(),
            is_finished=False
        )
        job.categories.append(categories[0])
        job.categories.append(categories[2])

        db_session.add(job)

        dept = Department(
            title="Геологическая разведка",
            chief=1,
            members="1, 2, 4",
            email="geology@mars.org"
        )
        db_session.add(dept)

        db_session.commit()

create_test_data()

@login_manager.user_loader
def load_user(user_id):
    return db_session.query(User).get(int(user_id))

@app.route('/')
def index():
    jobs = db_session.query(Jobs).all()
    return render_template('index.html', jobs=jobs, title='Главная страница')

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = db_session.query(User).filter(User.email == form.email.data).first()
        if user and check_password_hash(user.hashed_password, form.password.data):
            login_user(user, remember=form.remember_me.data)
            return redirect('/')
        return render_template('login.html', message="Неправильный логин или пароль", form=form)
    return render_template('login.html', title='Авторизация', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if form.password.data != form.password_again.data:
            return render_template('register.html', title='Регистрация',
                                   form=form,
                                   message="Пароли не совпадают")

        if db_session.query(User).filter(User.email == form.email.data).first():
            return render_template('register.html', title='Регистрация',
                                   form=form,
                                   message="Такой пользователь уже есть")

        hashed_password = generate_password_hash(form.password.data)
        user = User(
            surname=form.surname.data,
            name=form.name.data,
            age=form.age.data,
            position=form.position.data,
            speciality=form.speciality.data,
            address=form.address.data,
            email=form.email.data,
            hashed_password=hashed_password,
            modified_date=datetime.datetime.now()
        )

        db_session.add(user)
        db_session.commit()
        return redirect('/login')
    return render_template('register.html', title='Регистрация', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect("/")

@app.route('/add_job', methods=['GET', 'POST'])
@login_required
def add_job():
    form = JobForm()
    if form.validate_on_submit():
        job = Jobs(
            team_leader=current_user.id,
            job=form.job.data,
            work_size=form.work_size.data,
            collaborators=form.collaborators.data,
            start_date=form.start_date.data or datetime.datetime.now(),
            end_date=form.end_date.data,
            is_finished=form.is_finished.data
        )
        db_session.add(job)
        db_session.commit()
        return redirect('/')
    return render_template('index.html', title='Добавить работу', form=form)

@app.route('/edit_job/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_job(id):
    form = JobForm()
    job = db_session.query(Jobs).filter(Jobs.id == id).first()

    if not job or not (current_user.id == 1 or current_user.id == job.team_leader):
        return redirect('/')

    if request.method == "GET":
        if job:
            form.job.data = job.job
            form.work_size.data = job.work_size
            form.collaborators.data = job.collaborators
            form.start_date.data = job.start_date
            form.end_date.data = job.end_date
            form.is_finished.data = job.is_finished

    if form.validate_on_submit():
        if job:
            job.job = form.job.data
            job.work_size = form.work_size.data
            job.collaborators = form.collaborators.data
            job.start_date = form.start_date.data
            job.end_date = form.end_date.data
            job.is_finished = form.is_finished.data
            db_session.commit()
            return redirect('/')

    return render_template('index.html', title='Редактировать работу', form=form)

@app.route('/delete_job/<int:id>')
@login_required
def delete_job(id):
    job = db_session.query(Jobs).filter(Jobs.id == id).first()

    if job and (current_user.id == 1 or current_user.id == job.team_leader):
        db_session.delete(job)
        db_session.commit()

    return redirect('/')

@app.route('/departments')
def departments():
    deps = db_session.query(Department).all()
    return render_template('departments.html', departments=deps, title='Департаменты')

@app.route('/add_department', methods=['GET', 'POST'])
@login_required
def add_department():
    form = DepartmentForm()
    if form.validate_on_submit():
        department = Department(
            title=form.title.data,
            chief=current_user.id,
            members=form.members.data,
            email=form.email.data
        )
        db_session.add(department)
        db_session.commit()
        return redirect('/departments')
    return render_template('departments.html', title='Добавить департамент', form=form)

@app.route('/edit_department/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_department(id):
    form = DepartmentForm()
    department = db_session.query(Department).filter(Department.id == id).first()

    if not department or not (current_user.id == 1 or current_user.id == department.chief):
        return redirect('/departments')

    if request.method == "GET":
        if department:
            form.title.data = department.title
            form.members.data = department.members
            form.email.data = department.email

    if form.validate_on_submit():
        if department:
            department.title = form.title.data
            department.members = form.members.data
            department.email = form.email.data
            db_session.commit()
            return redirect('/departments')

    return render_template('departments.html', title='Редактировать департамент', form=form)

@app.route('/delete_department/<int:id>')
@login_required
def delete_department(id):
    department = db_session.query(Department).filter(Department.id == id).first()

    if department and (current_user.id == 1 or current_user.id == department.chief):
        db_session.delete(department)
        db_session.commit()

    return redirect('/departments')

if __name__ == '__main__':
    app.run(port=8080, host='127.0.0.1')