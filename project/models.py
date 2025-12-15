from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Table
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
from flask_login import UserMixin

Base = declarative_base()

jobs_to_category = Table(
    'jobs_to_category',
    Base.metadata,
    Column('job_id', Integer, ForeignKey('jobs.id')),
    Column('category_id', Integer, ForeignKey('category.id'))
)

class User(Base, UserMixin):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    surname = Column(String)
    name = Column(String)
    age = Column(Integer)
    position = Column(String)
    speciality = Column(String)
    address = Column(String)
    email = Column(String, unique=True)
    hashed_password = Column(String)
    modified_date = Column(DateTime, default=datetime.now)

    jobs_led = relationship("Jobs", back_populates="team_leader_rel")
    departments_led = relationship("Department", back_populates="chief_rel")

    def __repr__(self):
        return f"<Colonist> {self.id} {self.surname} {self.name}"

class Jobs(Base):
    __tablename__ = 'jobs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    team_leader = Column(Integer, ForeignKey('users.id'))
    job = Column(String)
    work_size = Column(Integer)
    collaborators = Column(String)
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime)
    is_finished = Column(Boolean, default=False)

    team_leader_rel = relationship("User", back_populates="jobs_led")
    categories = relationship("Category", secondary=jobs_to_category, back_populates="jobs")

    def __repr__(self):
        return f"<Job> {self.job}"

class Department(Base):
    __tablename__ = 'department'

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    chief = Column(Integer, ForeignKey('users.id'))
    members = Column(String)
    email = Column(String)

    chief_rel = relationship("User", back_populates="departments_led")

    def __repr__(self):
        return f"<Department> {self.title}"

class Category(Base):
    __tablename__ = 'category'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True)

    jobs = relationship("Jobs", secondary=jobs_to_category, back_populates="categories")

    def __repr__(self):
        return f"<Category> {self.name}"