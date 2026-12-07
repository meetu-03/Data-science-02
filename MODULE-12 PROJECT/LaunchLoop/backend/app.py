"""LaunchLoop API. Local SQLite is the default; configure DATABASE_URL and LAUNCHLOOP_SECRET in production."""
import os, json, uuid, secrets, hashlib, smtplib, csv, io, random
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from typing import Generator
from pathlib import Path
from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import jwt
from jwt import InvalidTokenError as JWTError
from pydantic import BaseModel, EmailStr, Field
from pwdlib import PasswordHash
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

def normalize_database_url(url: str) -> str:
    if url.startswith('postgres://'):
        return 'postgresql+psycopg://' + url[len('postgres://'):]
    if url.startswith('postgresql://'):
        return 'postgresql+psycopg://' + url[len('postgresql://'):]
    return url

DEFAULT_DATABASE_URL=f"sqlite:///{(Path(__file__).resolve().parent / 'launchloop.db').as_posix()}"
DATABASE_URL=normalize_database_url(os.getenv('DATABASE_URL',DEFAULT_DATABASE_URL)); SECRET=os.getenv('LAUNCHLOOP_SECRET','local-only-change-me'); ALGORITHM='HS256'
engine=create_engine(DATABASE_URL,connect_args={'check_same_thread':False} if DATABASE_URL.startswith('sqlite') else {},pool_pre_ping=True)
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__='users'; id:Mapped[int]=mapped_column(primary_key=True); name:Mapped[str]=mapped_column(String(120)); email:Mapped[str]=mapped_column(String(200),unique=True,index=True); password_hash:Mapped[str]=mapped_column(String(300)); role:Mapped[str]=mapped_column(String(30),default='student',index=True); is_active:Mapped[bool]=mapped_column(Boolean,default=True); created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Role(Base):
    __tablename__='roles'; id:Mapped[int]=mapped_column(primary_key=True); name:Mapped[str]=mapped_column(String(30),unique=True)
class StudentProfile(Base):
    __tablename__='students'; id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id'),unique=True); education:Mapped[str]=mapped_column(String(300),default=''); bio:Mapped[str]=mapped_column(Text,default='')
class RecruiterProfile(Base):
    __tablename__='recruiters'; id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id'),unique=True); company_id:Mapped[int|None]=mapped_column(ForeignKey('companies.id'),nullable=True); verified:Mapped[bool]=mapped_column(Boolean,default=False)
class Company(Base):
    __tablename__='companies'; id:Mapped[int]=mapped_column(primary_key=True); name:Mapped[str]=mapped_column(String(160)); website:Mapped[str]=mapped_column(String(300),default=''); description:Mapped[str]=mapped_column(Text,default='')
class Skill(Base):
    __tablename__='skills'; id:Mapped[int]=mapped_column(primary_key=True); name:Mapped[str]=mapped_column(String(80),unique=True)
class StudentSkill(Base):
    __tablename__='student_skills'; __table_args__=(UniqueConstraint('student_id','skill_id'),); id:Mapped[int]=mapped_column(primary_key=True); student_id:Mapped[int]=mapped_column(ForeignKey('students.id')); skill_id:Mapped[int]=mapped_column(ForeignKey('skills.id')); level:Mapped[int]=mapped_column(Integer,default=1)
class Course(Base):
    __tablename__='courses'; id:Mapped[int]=mapped_column(primary_key=True); title:Mapped[str]=mapped_column(String(160)); category:Mapped[str]=mapped_column(String(40)); level:Mapped[str]=mapped_column(String(40)); duration:Mapped[str]=mapped_column(String(40)); description:Mapped[str]=mapped_column(Text)
class CourseModule(Base):
    __tablename__='course_modules'; id:Mapped[int]=mapped_column(primary_key=True); course_id:Mapped[int]=mapped_column(ForeignKey('courses.id')); title:Mapped[str]=mapped_column(String(160)); position:Mapped[int]=mapped_column(Integer)
class Lesson(Base):
    __tablename__='course_lessons'; id:Mapped[int]=mapped_column(primary_key=True); module_id:Mapped[int]=mapped_column(ForeignKey('course_modules.id')); title:Mapped[str]=mapped_column(String(160)); content:Mapped[str]=mapped_column(Text); position:Mapped[int]=mapped_column(Integer)
class LessonProgress(Base):
    __tablename__='lesson_progress'; __table_args__=(UniqueConstraint('user_id','lesson_id'),); id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); lesson_id:Mapped[int]=mapped_column(ForeignKey('course_lessons.id')); completed:Mapped[bool]=mapped_column(Boolean,default=False); completed_at:Mapped[datetime|None]=mapped_column(DateTime,nullable=True)
class LessonReflection(Base):
    __tablename__='lesson_reflections'; __table_args__=(UniqueConstraint('user_id','lesson_id'),); id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); lesson_id:Mapped[int]=mapped_column(ForeignKey('course_lessons.id')); content:Mapped[str]=mapped_column(Text); updated_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc),onupdate=lambda:datetime.now(timezone.utc))
class Enrollment(Base):
    __tablename__='course_enrollments'; __table_args__=(UniqueConstraint('user_id','course_id'),); id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); course_id:Mapped[int]=mapped_column(ForeignKey('courses.id')); progress:Mapped[int]=mapped_column(Integer,default=0); enrolled_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Project(Base):
    __tablename__='projects'; id:Mapped[int]=mapped_column(primary_key=True); title:Mapped[str]=mapped_column(String(160)); difficulty:Mapped[str]=mapped_column(String(40)); time:Mapped[str]=mapped_column(String(40)); tag:Mapped[str]=mapped_column(String(40)); description:Mapped[str]=mapped_column(Text)
class ProjectMilestone(Base):
    __tablename__='project_milestones'; id:Mapped[int]=mapped_column(primary_key=True); project_id:Mapped[int]=mapped_column(ForeignKey('projects.id')); title:Mapped[str]=mapped_column(String(160)); position:Mapped[int]=mapped_column(Integer)
class StudentProject(Base):
    __tablename__='student_projects'; __table_args__=(UniqueConstraint('student_id','project_id'),); id:Mapped[int]=mapped_column(primary_key=True); student_id:Mapped[int]=mapped_column(ForeignKey('users.id')); project_id:Mapped[int]=mapped_column(ForeignKey('projects.id')); status:Mapped[str]=mapped_column(String(30),default='in_progress'); progress:Mapped[int]=mapped_column(Integer,default=0); started_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Mentor(Base):
    __tablename__='mentors'; id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int|None]=mapped_column(ForeignKey('users.id'),unique=True,nullable=True); name:Mapped[str]=mapped_column(String(120)); role:Mapped[str]=mapped_column(String(160)); bio:Mapped[str]=mapped_column(Text,default=''); expertise:Mapped[str]=mapped_column(String(500),default=''); experience_years:Mapped[int]=mapped_column(Integer,default=0); rating:Mapped[float]=mapped_column(Float,default=5.0); initials:Mapped[str]=mapped_column(String(5)); color:Mapped[str]=mapped_column(String(30)); verified:Mapped[bool]=mapped_column(Boolean,default=False)
class Availability(Base):
    __tablename__='mentor_availability'; id:Mapped[int]=mapped_column(primary_key=True); mentor_id:Mapped[int]=mapped_column(ForeignKey('mentors.id')); starts_at:Mapped[datetime]=mapped_column(DateTime,index=True); ends_at:Mapped[datetime]=mapped_column(DateTime); is_booked:Mapped[bool]=mapped_column(Boolean,default=False)
class Appointment(Base):
    __tablename__='appointments'; __table_args__=(UniqueConstraint('mentor_id','starts_at'),); id:Mapped[int]=mapped_column(primary_key=True); student_id:Mapped[int]=mapped_column(ForeignKey('users.id')); mentor_id:Mapped[int]=mapped_column(ForeignKey('mentors.id')); starts_at:Mapped[datetime]=mapped_column(DateTime,index=True); ends_at:Mapped[datetime]=mapped_column(DateTime); status:Mapped[str]=mapped_column(String(30),default='booked'); notes:Mapped[str]=mapped_column(Text,default='')
class Internship(Base):
    __tablename__='internships'; id:Mapped[int]=mapped_column(primary_key=True); recruiter_id:Mapped[int|None]=mapped_column(ForeignKey('users.id'),nullable=True); company:Mapped[str]=mapped_column(String(120)); title:Mapped[str]=mapped_column(String(160)); location:Mapped[str]=mapped_column(String(120)); skills:Mapped[str]=mapped_column(String(300)); type:Mapped[str]=mapped_column(String(40)); deadline:Mapped[datetime|None]=mapped_column(DateTime,nullable=True); verified:Mapped[bool]=mapped_column(Boolean,default=False)
class Application(Base):
    __tablename__='internship_applications'; __table_args__=(UniqueConstraint('student_id','internship_id'),); id:Mapped[int]=mapped_column(primary_key=True); student_id:Mapped[int]=mapped_column(ForeignKey('users.id')); internship_id:Mapped[int]=mapped_column(ForeignKey('internships.id')); status:Mapped[str]=mapped_column(String(30),default='submitted'); created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Shortlist(Base):
    __tablename__='candidate_shortlists'; __table_args__=(UniqueConstraint('recruiter_id','student_id'),); id:Mapped[int]=mapped_column(primary_key=True); recruiter_id:Mapped[int]=mapped_column(ForeignKey('users.id')); student_id:Mapped[int]=mapped_column(ForeignKey('users.id')); created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Question(Base):
    __tablename__='questions'; id:Mapped[int]=mapped_column(primary_key=True); course_id:Mapped[int]=mapped_column(ForeignKey('courses.id')); module_id:Mapped[int|None]=mapped_column(ForeignKey('course_modules.id'),nullable=True); topic:Mapped[str]=mapped_column(String(120),default='General'); skill_id:Mapped[int|None]=mapped_column(ForeignKey('skills.id'),nullable=True); prompt:Mapped[str]=mapped_column(Text); question_type:Mapped[str]=mapped_column(String(30)); options:Mapped[str]=mapped_column(Text,default=''); answer:Mapped[str]=mapped_column(String(500)); explanation:Mapped[str]=mapped_column(Text); difficulty:Mapped[str]=mapped_column(String(30)); marks:Mapped[int]=mapped_column(Integer,default=1); time_limit:Mapped[int]=mapped_column(Integer,default=120); active:Mapped[bool]=mapped_column(Boolean,default=True)
class AssessmentAttempt(Base):
    __tablename__='assessment_attempts'; id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); course_id:Mapped[int]=mapped_column(ForeignKey('courses.id')); started_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc)); expires_at:Mapped[datetime]=mapped_column(DateTime); status:Mapped[str]=mapped_column(String(20),default='in_progress'); answers:Mapped[str]=mapped_column(Text,default='{}'); score:Mapped[int|None]=mapped_column(Integer,nullable=True); total:Mapped[int|None]=mapped_column(Integer,nullable=True)
class AssessmentAnswer(Base):
    __tablename__='assessment_answers'; __table_args__=(UniqueConstraint('attempt_id','question_id'),); id:Mapped[int]=mapped_column(primary_key=True); attempt_id:Mapped[int]=mapped_column(ForeignKey('assessment_attempts.id')); question_id:Mapped[int]=mapped_column(ForeignKey('questions.id')); answer:Mapped[str]=mapped_column(Text,default=''); is_correct:Mapped[bool]=mapped_column(Boolean,default=False); marks_earned:Mapped[int]=mapped_column(Integer,default=0)
class AssessmentResult(Base):
    __tablename__='assessment_results'; id:Mapped[int]=mapped_column(primary_key=True); attempt_id:Mapped[int]=mapped_column(ForeignKey('assessment_attempts.id'),unique=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); course_id:Mapped[int]=mapped_column(ForeignKey('courses.id')); score:Mapped[int]=mapped_column(Integer); total:Mapped[int]=mapped_column(Integer); percentage:Mapped[int]=mapped_column(Integer); weak_topics:Mapped[str]=mapped_column(Text,default='[]'); created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class SkillScore(Base):
    __tablename__='skill_scores'; id:Mapped[int]=mapped_column(primary_key=True); result_id:Mapped[int]=mapped_column(ForeignKey('assessment_results.id')); user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); course_id:Mapped[int]=mapped_column(ForeignKey('courses.id')); skill_name:Mapped[str]=mapped_column(String(120)); score:Mapped[int]=mapped_column(Integer); total:Mapped[int]=mapped_column(Integer)
class AuditLog(Base):
    __tablename__='audit_logs'; id:Mapped[int]=mapped_column(primary_key=True); actor_id:Mapped[int]=mapped_column(ForeignKey('users.id')); action:Mapped[str]=mapped_column(String(120)); created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class PasswordReset(Base):
    __tablename__='password_resets'; id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); token_hash:Mapped[str]=mapped_column(String(128),unique=True,index=True); expires_at:Mapped[datetime]=mapped_column(DateTime); used:Mapped[bool]=mapped_column(Boolean,default=False)
class PortfolioItem(Base):
    __tablename__='portfolio_items'; id:Mapped[int]=mapped_column(primary_key=True); student_id:Mapped[int]=mapped_column(ForeignKey('users.id')); title:Mapped[str]=mapped_column(String(160)); summary:Mapped[str]=mapped_column(Text); url:Mapped[str]=mapped_column(String(500),default=''); skills:Mapped[str]=mapped_column(String(300),default=''); featured:Mapped[bool]=mapped_column(Boolean,default=False)
class Resume(Base):
    __tablename__='resumes'; id:Mapped[int]=mapped_column(primary_key=True); student_id:Mapped[int]=mapped_column(ForeignKey('users.id')); filename:Mapped[str]=mapped_column(String(240)); content_type:Mapped[str]=mapped_column(String(120)); size_bytes:Mapped[int]=mapped_column(Integer); created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Notification(Base):
    __tablename__='notifications'; id:Mapped[int]=mapped_column(primary_key=True); user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); title:Mapped[str]=mapped_column(String(160)); body:Mapped[str]=mapped_column(Text); read:Mapped[bool]=mapped_column(Boolean,default=False); created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Feedback(Base):
    __tablename__='feedback'; id:Mapped[int]=mapped_column(primary_key=True); from_user_id:Mapped[int]=mapped_column(ForeignKey('users.id')); mentor_id:Mapped[int]=mapped_column(ForeignKey('mentors.id')); rating:Mapped[int]=mapped_column(Integer); comment:Mapped[str]=mapped_column(Text,default='')
Base.metadata.create_all(engine)
def get_db():
    db=Session(engine)
    try: yield db
    finally: db.close()
password_hash=PasswordHash.recommended()
def seed():
    db=Session(engine)
    try:
        if db.scalar(select(Course).limit(1)): return
        rows=[('Data Structures & Algorithms','Core','Intermediate','8 weeks','Build the mental models and coding fluency to solve real engineering problems.'),('Full-Stack Development','Advanced','Advanced','10 weeks','Ship production-grade web products with modern frontend and backend architecture.'),('Machine Learning Foundations','Advanced','Intermediate','6 weeks','Turn datasets into useful predictions while learning the intuition behind the models.'),('Computer Networks','Core','Intermediate','4 weeks','Understand the protocols and systems that keep the internet moving.'),('Database Systems','Core','Intermediate','5 weeks','Model, query and scale reliable data systems.')]
        db.add_all([Course(title=a,category=b,level=c,duration=d,description=e) for a,b,c,d,e in rows]); db.add_all([Project(title='Build a developer portfolio',difficulty='Starter',time='1–2 weeks',tag='Career-ready',description='Create a polished portfolio with case studies and measurable outcomes.'),Project(title='Ship a collaborative task board',difficulty='Intermediate',time='3–4 weeks',tag='Full-stack',description='Build a planning tool with auth, teams, filters and deployment.'),Project(title='ML-powered internship matcher',difficulty='Advanced',time='4–6 weeks',tag='AI + data',description='Match student strengths to opportunity requirements using ranking signals.')]); db.add_all([Mentor(name='Aarav Mehta',role='Staff Engineer · Cloud systems',rating=4.9,initials='AM',color='blue',verified=True),Mentor(name='Mira Shah',role='Product Engineer · AI tooling',rating=4.8,initials='MS',color='purple',verified=True),Mentor(name='Noah Williams',role='Security Researcher',rating=5.0,initials='NW',color='cyan',verified=True)]); db.add_all([Internship(company='Northstar Labs',title='Frontend Engineering Intern',location='Remote · 12 weeks',skills='React,TypeScript',type='Paid',verified=True),Internship(company='Orbit Systems',title='Backend Engineering Intern',location='Bengaluru · 16 weeks',skills='Python,FastAPI,SQL',type='Paid',verified=True),Internship(company='Bytewise',title='Data Science Intern',location='Hybrid · 12 weeks',skills='Python,Pandas,ML',type='Paid',verified=True)]); db.add_all([Question(course_id=1,prompt='What is the average lookup complexity of a hash table?',question_type='MCQ',options=json.dumps(['O(1)','O(log n)','O(n)','O(n log n)']),answer='O(1)',explanation='A well-distributed hash table provides constant expected-time lookup.',difficulty='Easy',marks=1),Question(course_id=1,prompt='A stack follows which ordering rule?',question_type='MCQ',options=json.dumps(['FIFO','LIFO','Random','Priority']),answer='LIFO',explanation='The last item pushed is the first item popped.',difficulty='Easy',marks=1)]); db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): seed()
def ensure_course_catalog():
    catalog=[('C Programming','Core','Beginner','4 weeks'),('C++ Programming','Core','Intermediate','5 weeks'),('Java Programming','Core','Intermediate','6 weeks'),('Python Programming','Core','Beginner','4 weeks'),('Object-Oriented Programming','Core','Intermediate','4 weeks'),('Data Structures and Algorithms','Core','Intermediate','8 weeks'),('DBMS','Core','Intermediate','5 weeks'),('SQL','Core','Beginner','3 weeks'),('Operating Systems','Core','Advanced','6 weeks'),('Computer Networks','Core','Intermediate','4 weeks'),('Computer Organization and Architecture','Core','Advanced','5 weeks'),('Software Engineering','Core','Intermediate','4 weeks'),('Discrete Mathematics','Core','Advanced','6 weeks'),('Web Development','Core','Beginner','6 weeks'),('Full-Stack Development','Advanced','Advanced','10 weeks'),('Artificial Intelligence','Advanced','Advanced','8 weeks'),('Machine Learning','Advanced','Intermediate','8 weeks'),('Data Science','Advanced','Intermediate','8 weeks'),('Cybersecurity','Advanced','Advanced','8 weeks'),('Cloud Computing','Advanced','Intermediate','6 weeks'),('DevOps','Advanced','Advanced','6 weeks'),('Mobile App Development','Advanced','Intermediate','8 weeks'),('Blockchain','Advanced','Advanced','6 weeks'),('Generative AI','Advanced','Advanced','6 weeks')]
    db=Session(engine)
    try:
        existing={x.title for x in db.scalars(select(Course)).all()}
        for title,category,level,duration in catalog:
            if title not in existing: db.add(Course(title=title,category=category,level=level,duration=duration,description=f'Build practical {title} skills through focused lessons, exercises and projects.'))
        db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_course_catalog()
def ensure_roles():
    db=Session(engine)
    try:
        existing={x.name for x in db.scalars(select(Role)).all()}
        for name in ('student','mentor','recruiter','admin'):
            if name not in existing: db.add(Role(name=name))
        db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_roles()
def ensure_project_milestones():
    db=Session(engine)
    try:
        if db.scalar(select(ProjectMilestone).limit(1)): return
        for project in db.scalars(select(Project)).all():
            for position,title in enumerate(('Define the problem','Build the first working version','Add a measurable outcome','Publish the project story'),1): db.add(ProjectMilestone(project_id=project.id,title=title,position=position))
        db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_project_milestones()
def ensure_course_content():
    db=Session(engine)
    try:
        if db.scalar(select(CourseModule).limit(1)): return
        modules=[('Foundations and complexity',['Big-O notation','Arrays and strings','Hashing patterns']),('Trees and graphs',['Tree traversal','Graph search','Shortest paths']),('Problem-solving patterns',['Two pointers','Sliding window','Dynamic programming'])]
        for pos,(title,lessons) in enumerate(modules,1):
            module=CourseModule(course_id=1,title=title,position=pos); db.add(module); db.flush()
            for lesson_pos,lesson_title in enumerate(lessons,1): db.add(Lesson(module_id=module.id,title=lesson_title,content=f'Learn the core ideas behind {lesson_title.lower()} and apply them in a small coding exercise.',position=lesson_pos))
        db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_course_content()
def ensure_all_course_content():
    db=Session(engine)
    try:
        existing={x.course_id for x in db.scalars(select(CourseModule)).all()}
        for course in db.scalars(select(Course).order_by(Course.id)).all():
            if course.id in existing: continue
            module_specs=[('Core concepts',('Foundations and vocabulary','Key patterns and trade-offs','Guided practice')),('Applied practice',('Solve a small problem','Debug and test your work','Ship a mini project'))]
            for position,(module_title,lesson_titles) in enumerate(module_specs,1):
                module=CourseModule(course_id=course.id,title=f'{course.title}: {module_title}',position=position); db.add(module); db.flush()
                for lesson_position,lesson_title in enumerate(lesson_titles,1): db.add(Lesson(module_id=module.id,title=lesson_title,content=f'Learn {lesson_title.lower()} through a focused {course.title} exercise and connect the concept to a practical project.',position=lesson_position))
        db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_all_course_content()
def ensure_lesson_reading_content():
    db=Session(engine)
    try:
        for module in db.scalars(select(CourseModule)).all():
            course=db.get(Course,module.course_id)
            for lesson in db.scalars(select(Lesson).where(Lesson.module_id==module.id)).all():
                if lesson.content.startswith('Learn the core ideas') or lesson.content.startswith('Learn '):
                    lesson.content=f'Core idea: {lesson.title} is a practical part of {course.title}.\n\nStudy the concept, inspect its trade-offs, and connect it to a small build rather than memorizing it in isolation.\n\nPractice: Write one example of where you would use {lesson.title.lower()} and explain what result you expect.'
        db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_lesson_reading_content()
def ensure_availability():
    db=Session(engine)
    try:
        if db.scalar(select(Availability).limit(1)): return
        base=datetime.now(timezone.utc).replace(minute=0,second=0,microsecond=0)
        for mentor_id in (1,2,3):
            for offset in (1,2):
                start=base+timedelta(days=offset,hours=10); db.add(Availability(mentor_id=mentor_id,starts_at=start,ends_at=start+timedelta(hours=1)))
        db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_availability()
def ensure_questions():
    db=Session(engine)
    try:
        if db.scalar(select(Question).limit(1)): return
        db.add_all([Question(course_id=1,prompt='What is the average lookup complexity of a hash table?',question_type='MCQ',options=json.dumps(['O(1)','O(log n)','O(n)','O(n log n)']),answer='O(1)',explanation='A well-distributed hash table provides constant expected-time lookup.',difficulty='Easy',marks=1),Question(course_id=1,prompt='A stack follows which ordering rule?',question_type='MCQ',options=json.dumps(['FIFO','LIFO','Random','Priority']),answer='LIFO',explanation='The last item pushed is the first item popped.',difficulty='Easy',marks=1)]); db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_questions()
def ensure_question_types():
    db=Session(engine)
    try:
        existing={x.question_type for x in db.scalars(select(Question).where(Question.course_id==1)).all()}
        specs=[('True/False','A breadth-first search uses a queue.','True','BFS explores level by level using a queue.','Easy'),('Short answer','Name the principle used to choose the smallest subproblem solution in dynamic programming.','Optimal substructure','Dynamic programming relies on optimal substructure.','Intermediate'),('Code output','What does print(len([1, 2, 3])) output?','3','The list contains three values.','Easy'),('Debugging','Which issue causes an infinite loop when a while-loop counter is never updated?','Missing loop progress','Every loop iteration must move toward its stopping condition.','Easy'),('Scenario-based','You need the shortest unweighted path between two nodes. Which traversal should you choose?','BFS','BFS finds shortest paths in unweighted graphs.','Intermediate'),('SQL query','Which SQL keyword removes duplicate rows from a SELECT result?','DISTINCT','DISTINCT removes duplicate result rows.','Easy'),('Programming problem','What is the common time complexity of binary search on a sorted array?','O(log n)','The search space halves on each comparison.','Easy')]
        for qtype,prompt,answer,explanation,difficulty in specs:
            if qtype not in existing: db.add(Question(course_id=1,prompt=prompt,question_type=qtype,options=json.dumps([]),answer=answer,explanation=explanation,difficulty=difficulty,marks=1))
        db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_question_types()
def ensure_assessment_catalog():
    db=Session(engine)
    try:
        existing={}
        for question in db.scalars(select(Question)).all(): existing.setdefault(question.course_id,set()).add(question.question_type)
        for course in db.scalars(select(Course).order_by(Course.id)).all():
            topic=course.title
            specs=[
                ('MCQ',f'Which learning outcome is central to {topic}?',[f'Apply {topic} concepts to practical problems','Only memorize definitions','Avoid testing and debugging','Skip hands-on work'],f'Apply {topic} concepts to practical problems',f'{topic} is best learned by applying its concepts to practical computer science problems.'),
                ('True/False',f'A strong {topic} path combines theory with deliberate practice.',['True','False'],'True','Concepts become durable when learners apply them in exercises and projects.'),
                ('Short answer',f'In one word, what should {topic} help a learner build?',[],'practice','A practical learning path builds practice and usable skill, not only recall.'),
                ('Code output',f'What should a tested {topic} exercise produce?',[],'A tested result','A useful exercise should produce a result that can be checked and explained.'),
                ('Debugging',f'When a {topic} implementation fails, what is the best first step?',[],'Inspect the failing case','Reproduce and inspect the failing case before changing code.'),
                ('Scenario-based',f'When applying {topic} in a real system, which habit is most valuable?',[],'Measure before optimizing','Measurement helps teams choose improvements based on evidence.'),
                ('SQL query',f'Which SQL clause filters rows before grouping in a {topic} data workflow?',[],'WHERE','WHERE filters source rows before grouping and aggregation.'),
                ('Programming problem',f'What is a strong first step for a {topic} programming problem?',[],'Clarify input and output','Clarifying inputs, outputs and constraints prevents solving the wrong problem.')
            ]
            missing=existing.setdefault(course.id,set())
            for qtype,prompt,options,answer,explanation in specs:
                if qtype not in missing: db.add(Question(course_id=course.id,prompt=prompt,question_type=qtype,options=json.dumps(options),answer=answer,explanation=explanation,difficulty='Easy',marks=1))
        db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_assessment_catalog()
def ensure_admin_bootstrap():
    email=os.getenv('ADMIN_EMAIL'); password=os.getenv('ADMIN_PASSWORD')
    if not email or not password: return
    db=Session(engine)
    try:
        if not db.scalar(select(User).where(User.email==email)): db.add(User(name='LaunchLoop Admin',email=email,password_hash=password_hash.hash(password),role='admin')); db.commit()
    finally: db.close()
if not os.getenv('LAUNCHLOOP_MIGRATIONS'): ensure_admin_bootstrap()
app=FastAPI(title='LaunchLoop API',version='1.0.0'); app.add_middleware(CORSMiddleware,allow_origins=[origin.strip() for origin in os.getenv('CORS_ORIGINS','http://localhost:5173,http://127.0.0.1:5173').split(',') if origin.strip()],allow_credentials=True,allow_methods=['*'],allow_headers=['*'])
@app.exception_handler(HTTPException)
async def http_error(_:Request,exc:HTTPException): return JSONResponse(status_code=exc.status_code,content={'error':{'code':exc.status_code,'message':str(exc.detail)}})
@app.exception_handler(RequestValidationError)
async def validation_error(_:Request,exc:RequestValidationError): return JSONResponse(status_code=422,content={'error':{'code':422,'message':'Request validation failed','details':exc.errors()}})
@app.middleware('http')
async def security_headers(request,call_next):
    request_id=request.headers.get('X-Request-ID',uuid.uuid4().hex); response=await call_next(request); response.headers['X-Request-ID']=request_id; response.headers['X-Content-Type-Options']='nosniff'; response.headers['X-Frame-Options']='DENY'; response.headers['Referrer-Policy']='strict-origin-when-cross-origin'; response.headers['Permissions-Policy']='camera=(), microphone=(), geolocation=()'; return response
def row(obj): return {column.name:getattr(obj,column.name) for column in obj.__table__.columns}
def token_for(user): return jwt.encode({'sub':str(user.id),'role':user.role,'type':'access','exp':datetime.now(timezone.utc)+timedelta(minutes=30)},SECRET,algorithm=ALGORITHM)
def refresh_for(user): return jwt.encode({'sub':str(user.id),'role':user.role,'type':'refresh','exp':datetime.now(timezone.utc)+timedelta(days=14)},SECRET,algorithm=ALGORITHM)
def current_user(authorization:str|None=Header(default=None),db:Session=Depends(get_db)):
    if not authorization or not authorization.startswith('Bearer '): raise HTTPException(401,'Authentication required')
    try: payload=jwt.decode(authorization[7:],SECRET,algorithms=[ALGORITHM]); uid=int(payload['sub'])
    except (JWTError,KeyError,ValueError): raise HTTPException(401,'Invalid or expired token')
    if payload.get('type')!='access': raise HTTPException(401,'Access token required')
    user=db.get(User,uid)
    if not user or not user.is_active: raise HTTPException(401,'Account unavailable')
    return user
def require(*roles):
    def dep(user=Depends(current_user)):
        if roles and user.role not in roles: raise HTTPException(403,'Insufficient role permissions')
        return user
    return dep
class AuthIn(BaseModel): name:str|None=None; email:EmailStr; password:str=Field(min_length=8); role:str='student'
class ProgressIn(BaseModel): progress:int=Field(ge=0,le=100)
class AppointmentIn(BaseModel): mentor_id:int; starts_at:datetime; ends_at:datetime; availability_id:int|None=None
class AvailabilityIn(BaseModel): starts_at:datetime; ends_at:datetime
class RefreshIn(BaseModel): refresh_token:str
class ResetRequest(BaseModel): email:EmailStr
class ResetConfirm(BaseModel): token:str; password:str=Field(min_length=8)
def deliver_reset_email(recipient:str,token:str):
    host=os.getenv('SMTP_HOST')
    if not host:
        if os.getenv('ENVIRONMENT','development')=='production': raise HTTPException(503,'Password reset email delivery is not configured')
        return
    from email.message import EmailMessage
    message=EmailMessage(); message['Subject']='LaunchLoop password reset'; message['From']=os.getenv('SMTP_FROM','no-reply@launchloop.dev'); message['To']=recipient; message.set_content(f'Use this LaunchLoop reset token within 30 minutes: {token}')
    try:
        with smtplib.SMTP(host,int(os.getenv('SMTP_PORT','587')),timeout=10) as smtp:
            smtp.starttls(); smtp.login(os.getenv('SMTP_USER',''),os.getenv('SMTP_PASSWORD','')); smtp.send_message(message)
    except (OSError,smtplib.SMTPException) as exc:
        raise HTTPException(503,'Password reset email delivery failed') from exc
class ApplicationIn(BaseModel): internship_id:int
class InternshipIn(BaseModel): company:str; title:str; location:str; skills:list[str]; type:str='Paid'; deadline:datetime|None=None
class AssessmentSubmit(BaseModel): course_id:int; answers:dict[str,str]
class AssessmentSave(BaseModel): answers:dict[str,str]
class ReflectionIn(BaseModel): content:str=Field(min_length=20,max_length=5000)
class PortfolioIn(BaseModel): title:str; summary:str; url:str=''; skills:list[str]=[]; featured:bool=False
class FeedbackIn(BaseModel): mentor_id:int; rating:int=Field(ge=1,le=5); comment:str=''
class SessionNoteIn(BaseModel): notes:str=Field(min_length=1,max_length=5000)
class ProfileUpdate(BaseModel): name:str=Field(min_length=2,max_length=120)
class StudentProfileIn(BaseModel): education:str=''; bio:str=''
class SkillIn(BaseModel): name:str=Field(min_length=1,max_length=80); level:int=Field(default=1,ge=1,le=5)
class CompanyIn(BaseModel): name:str=Field(min_length=2,max_length=160); website:str=''; description:str=''
class MentorProfileIn(BaseModel): role:str=Field(min_length=2,max_length=160); bio:str=Field(default='',max_length=5000); expertise:str=Field(default='',max_length=500); experience_years:int=Field(default=0,ge=0,le=80)
class StudentProjectUpdate(BaseModel): status:str|None=None; progress:int|None=Field(default=None,ge=0,le=100)
class PasswordChange(BaseModel): current_password:str; new_password:str=Field(min_length=8)
@app.get('/api/health')
def health(db:Session=Depends(get_db)):
    try:
        db.execute(select(1))
    except Exception:
        raise HTTPException(503,'Database is unavailable')
    return {'status':'ok','service':'launchloop-api','database':'ok'}
@app.get('/api/courses')
def courses(limit:int=50,offset:int=0,category:str|None=None,q:str='',db:Session=Depends(get_db)):
    stmt=select(Course)
    if category: stmt=stmt.where(Course.category.ilike(category))
    if q.strip(): stmt=stmt.where(Course.title.ilike(f'%{q.strip()}%'))
    return [row(x)|{'progress':0,'skills':['Python','Algorithms','Problem solving']} for x in db.scalars(stmt.order_by(Course.id).offset(max(offset,0)).limit(min(max(limit,1),100))).all()]
@app.get('/api/courses/{course_id}/modules')
def course_modules(course_id:int,db:Session=Depends(get_db)):
    if not db.get(Course,course_id): raise HTTPException(404,'Course not found')
    modules=db.scalars(select(CourseModule).where(CourseModule.course_id==course_id).order_by(CourseModule.position)).all(); result=[]
    for module in modules:
        lessons=db.scalars(select(Lesson).where(Lesson.module_id==module.id).order_by(Lesson.position)).all(); result.append({**row(module),'lessons':[row(x) for x in lessons]})
    return result
@app.post('/api/lessons/{lesson_id}/complete')
def complete_lesson(lesson_id:int,user=Depends(require('student')),db:Session=Depends(get_db)):
    if not db.get(Lesson,lesson_id): raise HTTPException(404,'Lesson not found')
    if not db.scalar(select(LessonReflection).where(LessonReflection.user_id==user.id,LessonReflection.lesson_id==lesson_id)): raise HTTPException(409,'Submit a lesson reflection before completing this lesson')
    progress=db.scalar(select(LessonProgress).where(LessonProgress.user_id==user.id,LessonProgress.lesson_id==lesson_id))
    if not progress: progress=LessonProgress(user_id=user.id,lesson_id=lesson_id); db.add(progress)
    progress.completed=True; progress.completed_at=datetime.now(timezone.utc); db.commit(); return row(progress)
@app.put('/api/lessons/{lesson_id}/reflection')
def save_lesson_reflection(lesson_id:int,payload:ReflectionIn,user=Depends(require('student')),db:Session=Depends(get_db)):
    if not db.get(Lesson,lesson_id): raise HTTPException(404,'Lesson not found')
    reflection=db.scalar(select(LessonReflection).where(LessonReflection.user_id==user.id,LessonReflection.lesson_id==lesson_id))
    if not reflection: reflection=LessonReflection(user_id=user.id,lesson_id=lesson_id,content=payload.content); db.add(reflection)
    else: reflection.content=payload.content; reflection.updated_at=datetime.now(timezone.utc)
    db.commit(); db.refresh(reflection); return row(reflection)
@app.get('/api/projects')
def projects(limit:int=50,offset:int=0,q:str='',db:Session=Depends(get_db)):
    stmt=select(Project)
    if q.strip(): stmt=stmt.where(Project.title.ilike(f'%{q.strip()}%'))
    return [row(x) for x in db.scalars(stmt.order_by(Project.id).offset(max(offset,0)).limit(min(max(limit,1),100))).all()]
@app.get('/api/projects/{project_id}')
def project_detail(project_id:int,db:Session=Depends(get_db)):
    item=db.get(Project,project_id)
    if not item: raise HTTPException(404,'Project not found')
    return {**row(item),'milestones':[row(x) for x in db.scalars(select(ProjectMilestone).where(ProjectMilestone.project_id==project_id).order_by(ProjectMilestone.position)).all()]}
@app.post('/api/projects/{project_id}/start')
def start_project(project_id:int,user=Depends(require('student')),db:Session=Depends(get_db)):
    if not db.get(Project,project_id): raise HTTPException(404,'Project not found')
    item=db.scalar(select(StudentProject).where(StudentProject.student_id==user.id,StudentProject.project_id==project_id))
    if not item: item=StudentProject(student_id=user.id,project_id=project_id); db.add(item); db.commit(); db.refresh(item)
    return row(item)
@app.patch('/api/student/projects/{project_id}')
def update_student_project(project_id:int,payload:StudentProjectUpdate,user=Depends(require('student')),db:Session=Depends(get_db)):
    item=db.scalar(select(StudentProject).where(StudentProject.student_id==user.id,StudentProject.project_id==project_id))
    if not item: raise HTTPException(404,'Project is not started')
    if payload.status is not None:
        if payload.status not in ('in_progress','completed','paused'): raise HTTPException(422,'Invalid project status')
        item.status=payload.status
    if payload.progress is not None: item.progress=payload.progress
    if item.progress==100: item.status='completed'
    db.commit(); return row(item)
@app.get('/api/mentors')
def mentors(limit:int=50,offset:int=0,q:str='',db:Session=Depends(get_db)):
    stmt=select(Mentor).where(Mentor.verified==True)
    if q.strip(): stmt=stmt.where(Mentor.name.ilike(f'%{q.strip()}%')|Mentor.role.ilike(f'%{q.strip()}%'))
    return [row(x) for x in db.scalars(stmt.order_by(Mentor.name).offset(max(offset,0)).limit(min(max(limit,1),100))).all()]
@app.get('/api/mentor/profile')
def mentor_profile(user=Depends(require('mentor')),db:Session=Depends(get_db)):
    mentor=db.scalar(select(Mentor).where(Mentor.user_id==user.id)) or db.scalar(select(Mentor).where(Mentor.name==user.name))
    if not mentor: raise HTTPException(404,'Mentor profile not found')
    return row(mentor)
@app.patch('/api/mentor/profile')
def update_mentor_profile(payload:MentorProfileIn,user=Depends(require('mentor')),db:Session=Depends(get_db)):
    mentor=db.scalar(select(Mentor).where(Mentor.user_id==user.id)) or db.scalar(select(Mentor).where(Mentor.name==user.name))
    if not mentor: raise HTTPException(404,'Mentor profile not found')
    mentor.role=payload.role; mentor.bio=payload.bio; mentor.expertise=payload.expertise; mentor.experience_years=payload.experience_years; db.commit(); db.refresh(mentor); return row(mentor)
@app.get('/api/internships')
def internships(limit:int=50,offset:int=0,q:str='',location:str='',db:Session=Depends(get_db)):
    stmt=select(Internship).where(Internship.verified==True)
    if q.strip(): stmt=stmt.where(Internship.title.ilike(f'%{q.strip()}%')|Internship.company.ilike(f'%{q.strip()}%')|Internship.skills.ilike(f'%{q.strip()}%'))
    if location.strip(): stmt=stmt.where(Internship.location.ilike(f'%{location.strip()}%'))
    return [{**row(x),'skills':x.skills.split(',')} for x in db.scalars(stmt.order_by(Internship.id).offset(max(offset,0)).limit(min(max(limit,1),100))).all()]
@app.post('/api/auth/register')
def register(payload:AuthIn,db:Session=Depends(get_db)):
    if db.scalar(select(User).where(User.email==payload.email)): raise HTTPException(409,'Email already registered')
    role=payload.role if payload.role in ('student','mentor','recruiter') else 'student'; user=User(name=payload.name or payload.email.split('@')[0].title(),email=payload.email,password_hash=password_hash.hash(payload.password),role=role); db.add(user); db.flush();
    if role=='mentor': db.add(Mentor(user_id=user.id,name=user.name,role='New LaunchLoop mentor',rating=0,initials=''.join(part[0] for part in user.name.split()[:2]).upper(),color='blue',verified=False))
    if role=='student': db.add(StudentProfile(user_id=user.id))
    if role=='recruiter': db.add(RecruiterProfile(user_id=user.id))
    db.commit(); db.refresh(user); return {'access_token':token_for(user),'refresh_token':refresh_for(user),'name':user.name,'role':user.role,'email':user.email}
@app.post('/api/auth/login')
def login(payload:AuthIn,db:Session=Depends(get_db)):
    user=db.scalar(select(User).where(User.email==payload.email))
    if not user or not password_hash.verify(payload.password,user.password_hash): raise HTTPException(401,'Invalid email or password')
    return {'access_token':token_for(user),'refresh_token':refresh_for(user),'name':user.name,'role':user.role,'email':user.email}
@app.post('/api/auth/refresh')
def refresh(payload:RefreshIn,db:Session=Depends(get_db)):
    try: data=jwt.decode(payload.refresh_token,SECRET,algorithms=[ALGORITHM]); uid=int(data['sub'])
    except (JWTError,KeyError,ValueError): raise HTTPException(401,'Invalid refresh token')
    if data.get('type')!='refresh': raise HTTPException(401,'Refresh token required')
    user=db.get(User,uid)
    if not user or not user.is_active: raise HTTPException(401,'Account unavailable')
    return {'access_token':token_for(user),'refresh_token':refresh_for(user)}
@app.post('/api/auth/forgot-password')
def forgot_password(payload:ResetRequest,db:Session=Depends(get_db)):
    user=db.scalar(select(User).where(User.email==payload.email)); response={'message':'If that account exists, reset instructions have been created.'}
    if user:
        raw=secrets.token_urlsafe(32); deliver_reset_email(user.email,raw); db.add(PasswordReset(user_id=user.id,token_hash=hashlib.sha256(raw.encode()).hexdigest(),expires_at=datetime.now(timezone.utc)+timedelta(minutes=30))); db.commit()
        if os.getenv('ENVIRONMENT','development')!='production': response['dev_token']=raw
    return response
@app.post('/api/auth/reset-password')
def reset_password(payload:ResetConfirm,db:Session=Depends(get_db)):
    hashed=hashlib.sha256(payload.token.encode()).hexdigest(); item=db.scalar(select(PasswordReset).where(PasswordReset.token_hash==hashed,PasswordReset.used==False))
    if not item or item.expires_at<datetime.now(timezone.utc).replace(tzinfo=None): raise HTTPException(400,'Invalid or expired reset token')
    user=db.get(User,item.user_id); user.password_hash=password_hash.hash(payload.password); item.used=True; db.commit(); return {'message':'Password reset successfully'}
@app.get('/api/me')
def me(user=Depends(current_user),db:Session=Depends(get_db)):
    result={'id':user.id,'name':user.name,'email':user.email,'role':user.role}
    if user.role=='student':
        profile=db.scalar(select(StudentProfile).where(StudentProfile.user_id==user.id)); result['profile']=row(profile) if profile else None
    if user.role=='recruiter':
        profile=db.scalar(select(RecruiterProfile).where(RecruiterProfile.user_id==user.id)); result['profile']=row(profile) if profile else None
    return result
@app.patch('/api/me')
def update_me(payload:ProfileUpdate,user=Depends(current_user),db:Session=Depends(get_db)):
    user.name=payload.name; db.commit(); return {'id':user.id,'name':user.name,'email':user.email,'role':user.role}
@app.patch('/api/student/profile')
def update_student_profile(payload:StudentProfileIn,user=Depends(require('student')),db:Session=Depends(get_db)):
    profile=db.scalar(select(StudentProfile).where(StudentProfile.user_id==user.id))
    if not profile: profile=StudentProfile(user_id=user.id); db.add(profile)
    profile.education=payload.education; profile.bio=payload.bio; db.commit(); db.refresh(profile); return row(profile)
@app.get('/api/skills')
def list_skills(db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(Skill).order_by(Skill.name)).all()]
@app.get('/api/student/skills')
def student_skills(user=Depends(require('student')),db:Session=Depends(get_db)):
    links=db.scalars(select(StudentSkill).where(StudentSkill.student_id==user.id)).all()
    return [{'id':link.skill_id,'name':db.get(Skill,link.skill_id).name,'level':link.level} for link in links if db.get(Skill,link.skill_id)]
@app.put('/api/student/skills')
def set_student_skill(payload:SkillIn,user=Depends(require('student')),db:Session=Depends(get_db)):
    skill=db.scalar(select(Skill).where(Skill.name.ilike(payload.name.strip())))
    if not skill: skill=Skill(name=payload.name.strip()); db.add(skill); db.flush()
    link=db.scalar(select(StudentSkill).where(StudentSkill.student_id==user.id,StudentSkill.skill_id==skill.id))
    if not link: link=StudentSkill(student_id=user.id,skill_id=skill.id); db.add(link)
    link.level=payload.level; db.commit(); return {'id':skill.id,'name':skill.name,'level':link.level}
@app.get('/api/recruiter/company')
def recruiter_company(user=Depends(require('recruiter')),db:Session=Depends(get_db)):
    profile=db.scalar(select(RecruiterProfile).where(RecruiterProfile.user_id==user.id))
    return row(db.get(Company,profile.company_id)) if profile and profile.company_id else None
@app.put('/api/recruiter/company')
def update_recruiter_company(payload:CompanyIn,user=Depends(require('recruiter')),db:Session=Depends(get_db)):
    profile=db.scalar(select(RecruiterProfile).where(RecruiterProfile.user_id==user.id))
    if not profile: profile=RecruiterProfile(user_id=user.id); db.add(profile); db.flush()
    company=db.get(Company,profile.company_id) if profile.company_id else None
    if not company: company=Company(name=payload.name,website=payload.website,description=payload.description); db.add(company); db.flush(); profile.company_id=company.id
    else: company.name=payload.name; company.website=payload.website; company.description=payload.description
    db.commit(); db.refresh(company); return row(company)
@app.post('/api/me/change-password')
def change_password(payload:PasswordChange,user=Depends(current_user),db:Session=Depends(get_db)):
    if not password_hash.verify(payload.current_password,user.password_hash): raise HTTPException(401,'Current password is incorrect')
    user.password_hash=password_hash.hash(payload.new_password); db.commit(); return {'message':'Password changed successfully'}
@app.post('/api/courses/{course_id}/enroll')
def enroll(course_id:int,user=Depends(require('student')),db:Session=Depends(get_db)):
    if not db.get(Course,course_id): raise HTTPException(404,'Course not found')
    item=db.scalar(select(Enrollment).where(Enrollment.user_id==user.id,Enrollment.course_id==course_id))
    if not item: db.add(Enrollment(user_id=user.id,course_id=course_id)); db.commit()
    return {'status':'enrolled','course_id':course_id}
@app.patch('/api/courses/{course_id}/progress')
def update_progress(course_id:int,payload:ProgressIn,user=Depends(require('student')),db:Session=Depends(get_db)):
    item=db.scalar(select(Enrollment).where(Enrollment.user_id==user.id,Enrollment.course_id==course_id))
    if not item: raise HTTPException(409,'Enroll in the course first')
    item.progress=payload.progress; db.commit(); return {'course_id':course_id,'progress':item.progress}
@app.get('/api/student/skill-gap')
def student_skill_gap(user=Depends(require('student')),db:Session=Depends(get_db)):
    enrollments=db.scalars(select(Enrollment).where(Enrollment.user_id==user.id)).all(); gaps=[]; strengths=[]
    for enrollment in enrollments:
        course=db.get(Course,enrollment.course_id)
        if not course: continue
        (strengths if enrollment.progress>=70 else gaps).append({'course_id':course.id,'course':course.title,'progress':enrollment.progress})
    if not gaps: gaps=[{'course_id':1,'course':'Data Structures and Algorithms','progress':0},{'course_id':8,'course':'SQL','progress':0}]
    return {'strengths':strengths,'gaps':gaps,'next_steps':[f'Complete {item["course"]} foundations' for item in gaps[:3]]}
@app.get('/api/student/roadmap')
def student_roadmap(user=Depends(require('student')),db:Session=Depends(get_db)):
    enrollments=db.scalars(select(Enrollment).where(Enrollment.user_id==user.id)).all(); done={x.course_id:x.progress for x in enrollments}; titles=['Master core data structures','Ship a portfolio project','Complete a timed assessment','Book mentor feedback','Apply to three internships']
    return [{'position':i+1,'title':title,'status':'complete' if i==0 and any(value>=70 for value in done.values()) else 'up_next' if i==0 else 'locked'} for i,title in enumerate(titles)]
@app.get('/api/student/analytics')
def student_analytics(user=Depends(require('student')),db:Session=Depends(get_db)):
    enrollments=db.scalars(select(Enrollment).where(Enrollment.user_id==user.id)).all(); lessons=len(db.scalars(select(LessonProgress).where(LessonProgress.user_id==user.id,LessonProgress.completed==True)).all())
    portfolio_count=len(db.scalars(select(PortfolioItem).where(PortfolioItem.student_id==user.id)).all()); appointments=len(db.scalars(select(Appointment).where(Appointment.student_id==user.id)).all()); applications=len(db.scalars(select(Application).where(Application.student_id==user.id)).all()); average=round(sum(x.progress for x in enrollments)/len(enrollments)) if enrollments else 0
    return {'momentum':average,'enrolled_courses':len(enrollments),'completed_lessons':lessons,'portfolio_items':portfolio_count,'mentor_sessions':appointments,'applications':applications}
@app.post('/api/appointments')
def book_appointment(payload:AppointmentIn,user=Depends(require('student')),db:Session=Depends(get_db)):
    if payload.ends_at<=payload.starts_at: raise HTTPException(422,'End time must be after start time')
    if payload.availability_id:
        slot=db.get(Availability,payload.availability_id)
        if not slot or slot.is_booked or slot.mentor_id!=payload.mentor_id or slot.starts_at!=payload.starts_at or slot.ends_at!=payload.ends_at: raise HTTPException(409,'That availability slot is no longer available')
        slot.is_booked=True
    if db.scalar(select(Appointment).where(Appointment.mentor_id==payload.mentor_id,Appointment.starts_at==payload.starts_at,Appointment.status=='booked')): raise HTTPException(409,'That mentor slot is already booked')
    item=Appointment(student_id=user.id,mentor_id=payload.mentor_id,starts_at=payload.starts_at,ends_at=payload.ends_at); db.add(item)
    try: db.commit()
    except IntegrityError:
        db.rollback(); raise HTTPException(409,'That mentor slot is already booked')
    db.refresh(item); return row(item)
@app.get('/api/appointments')
def my_appointments(user=Depends(current_user),db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(Appointment).where(Appointment.student_id==user.id)).all()]
@app.patch('/api/appointments/{appointment_id}/cancel')
def cancel_appointment(appointment_id:int,user=Depends(current_user),db:Session=Depends(get_db)):
    item=db.get(Appointment,appointment_id)
    if not item or item.student_id!=user.id: raise HTTPException(404,'Appointment not found')
    if item.status!='booked': raise HTTPException(409,'Appointment is already closed')
    item.status='cancelled'
    slot=db.scalar(select(Availability).where(Availability.mentor_id==item.mentor_id,Availability.starts_at==item.starts_at,Availability.ends_at==item.ends_at))
    if slot: slot.is_booked=False
    db.commit(); return row(item)
@app.get('/api/mentor/appointments')
def mentor_appointments(user=Depends(require('mentor')),db:Session=Depends(get_db)):
    mentor=db.scalar(select(Mentor).where(Mentor.user_id==user.id)) or db.scalar(select(Mentor).where(Mentor.name==user.name));
    if not mentor: return []
    return [row(x) for x in db.scalars(select(Appointment).where(Appointment.mentor_id==mentor.id)).all()]
@app.patch('/api/appointments/{appointment_id}/notes')
def update_session_notes(appointment_id:int,payload:SessionNoteIn,user=Depends(current_user),db:Session=Depends(get_db)):
    item=db.get(Appointment,appointment_id)
    if not item: raise HTTPException(404,'Appointment not found')
    mentor=db.scalar(select(Mentor).where(Mentor.user_id==user.id)) or db.scalar(select(Mentor).where(Mentor.name==user.name))
    if user.role!='admin' and item.student_id!=user.id and (not mentor or item.mentor_id!=mentor.id): raise HTTPException(403,'Not allowed to edit this session')
    item.notes=payload.notes; db.commit(); return row(item)
@app.get('/api/mentors/{mentor_id}/availability')
def mentor_availability(mentor_id:int,db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(Availability).where(Availability.mentor_id==mentor_id,Availability.is_booked==False)).all()]
@app.post('/api/mentor/availability')
def add_availability(payload:AvailabilityIn,user=Depends(require('mentor')),db:Session=Depends(get_db)):
    if payload.ends_at<=payload.starts_at: raise HTTPException(422,'End time must be after start time')
    mentor=db.scalar(select(Mentor).where(Mentor.user_id==user.id)) or db.scalar(select(Mentor).where(Mentor.name==user.name))
    item=Availability(mentor_id=mentor.id if mentor else 1,starts_at=payload.starts_at,ends_at=payload.ends_at); db.add(item); db.commit(); db.refresh(item); return row(item)
@app.get('/api/assessments/{course_id}')
def assessment(course_id:int,user=Depends(current_user),db:Session=Depends(get_db)):
    items=db.scalars(select(Question).where(Question.course_id==course_id,Question.active==True)).all()
    random.shuffle(items)
    return [{k:v for k,v in row(x).items() if k not in ('answer',)} for x in items]
def assessment_payload(attempt:AssessmentAttempt,db:Session):
    questions=db.scalars(select(Question).where(Question.course_id==attempt.course_id,Question.active==True)).all()
    random.shuffle(questions)
    return {'attempt_id':attempt.id,'course_id':attempt.course_id,'expires_at':attempt.expires_at,'time_limit_seconds':900,'answers':json.loads(attempt.answers or '{}'),'questions':[{k:v for k,v in row(x).items() if k not in ('answer',)} for x in questions]}
@app.post('/api/assessments/{course_id}/attempts')
def start_assessment(course_id:int,user=Depends(require('student')),db:Session=Depends(get_db)):
    if not db.get(Course,course_id): raise HTTPException(404,'Course not found')
    now=datetime.now(timezone.utc).replace(tzinfo=None)
    existing=db.scalar(select(AssessmentAttempt).where(AssessmentAttempt.user_id==user.id,AssessmentAttempt.course_id==course_id,AssessmentAttempt.status=='in_progress').order_by(AssessmentAttempt.started_at.desc()))
    if existing and existing.expires_at>now: return assessment_payload(existing,db)
    if existing: existing.status='expired'
    attempt=AssessmentAttempt(user_id=user.id,course_id=course_id,expires_at=now+timedelta(minutes=15)); db.add(attempt); db.commit(); db.refresh(attempt); return assessment_payload(attempt,db)
@app.patch('/api/assessments/attempts/{attempt_id}')
def save_assessment(attempt_id:int,payload:AssessmentSave,user=Depends(require('student')),db:Session=Depends(get_db)):
    attempt=db.get(AssessmentAttempt,attempt_id); now=datetime.now(timezone.utc).replace(tzinfo=None)
    if not attempt or attempt.user_id!=user.id: raise HTTPException(404,'Assessment attempt not found')
    if attempt.status!='in_progress' or attempt.expires_at<=now: attempt.status='expired'; db.commit(); raise HTTPException(409,'Assessment time has expired')
    attempt.answers=json.dumps(payload.answers); db.commit(); return {'attempt_id':attempt.id,'saved':True,'expires_at':attempt.expires_at}
@app.post('/api/assessments/attempts/{attempt_id}/submit')
def submit_assessment_attempt(attempt_id:int,user=Depends(require('student')),db:Session=Depends(get_db)):
    attempt=db.get(AssessmentAttempt,attempt_id)
    if not attempt or attempt.user_id!=user.id: raise HTTPException(404,'Assessment attempt not found')
    if attempt.status!='in_progress': raise HTTPException(409,'Assessment attempt is already closed')
    items=db.scalars(select(Question).where(Question.course_id==attempt.course_id,Question.active==True)).all(); answers=json.loads(attempt.answers or '{}'); earned=0; total=sum(x.marks for x in items); breakdown=[]
    skill_totals={}; weak_topics=[]
    for q in items:
        given=str(answers.get(str(q.id),'')).strip(); correct=given.lower()==q.answer.strip().lower(); earned_marks=q.marks if correct else 0; earned+=earned_marks
        db.add(AssessmentAnswer(attempt_id=attempt.id,question_id=q.id,answer=given,is_correct=correct,marks_earned=earned_marks))
        topic=q.topic or q.question_type; bucket=skill_totals.setdefault(topic,[0,0]); bucket[0]+=earned_marks; bucket[1]+=q.marks
        if not correct: weak_topics.append(topic)
        breakdown.append({'question_id':q.id,'correct':correct,'explanation':q.explanation})
    percentage=round(earned/total*100) if total else 0
    attempt.status='submitted'; attempt.score=earned; attempt.total=total
    result=AssessmentResult(attempt_id=attempt.id,user_id=user.id,course_id=attempt.course_id,score=earned,total=total,percentage=percentage,weak_topics=json.dumps(sorted(set(weak_topics))))
    db.add(result); db.flush()
    for skill_name,(skill_score,skill_total) in skill_totals.items(): db.add(SkillScore(result_id=result.id,user_id=user.id,course_id=attempt.course_id,skill_name=skill_name,score=skill_score,total=skill_total))
    db.commit(); return {'score':earned,'total':total,'percentage':percentage,'breakdown':breakdown,'weak_topics':sorted(set(weak_topics)),'skill_breakdown':[{'skill':name,'score':score,'total':skill_total} for name,(score,skill_total) in skill_totals.items()]}
@app.get('/api/assessments/results/{course_id}')
def assessment_results(course_id:int,user=Depends(require('student')),db:Session=Depends(get_db)):
    results=db.scalars(select(AssessmentResult).where(AssessmentResult.user_id==user.id,AssessmentResult.course_id==course_id).order_by(AssessmentResult.created_at.desc())).all()
    return [{'id':x.id,'attempt_id':x.attempt_id,'score':x.score,'total':x.total,'percentage':x.percentage,'weak_topics':json.loads(x.weak_topics or '[]'),'created_at':x.created_at} for x in results]
@app.post('/api/assessments/submit')
def submit_assessment(payload:AssessmentSubmit,user=Depends(require('student')),db:Session=Depends(get_db)):
    items=db.scalars(select(Question).where(Question.course_id==payload.course_id,Question.active==True)).all(); earned=0; total=sum(x.marks for x in items); breakdown=[]
    for q in items:
        given=payload.answers.get(str(q.id),''); correct=given.strip().lower()==q.answer.strip().lower(); earned+=q.marks if correct else 0; breakdown.append({'question_id':q.id,'correct':correct,'explanation':q.explanation})
    return {'score':earned,'total':total,'percentage':round(earned/total*100) if total else 0,'breakdown':breakdown}
@app.post('/api/applications')
def apply(payload:ApplicationIn,user=Depends(require('student')),db:Session=Depends(get_db)):
    if not db.get(Internship,payload.internship_id): raise HTTPException(404,'Internship not found')
    if db.scalar(select(Application).where(Application.student_id==user.id,Application.internship_id==payload.internship_id)): raise HTTPException(409,'Already applied')
    item=Application(student_id=user.id,internship_id=payload.internship_id); db.add(item)
    try: db.commit()
    except IntegrityError:
        db.rollback(); raise HTTPException(409,'Already applied')
    db.refresh(item); return row(item)
@app.get('/api/applications')
def my_applications(user=Depends(require('student')),db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(Application).where(Application.student_id==user.id)).all()]
@app.get('/api/portfolio')
def portfolio(user=Depends(require('student')),db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(PortfolioItem).where(PortfolioItem.student_id==user.id)).all()]
@app.post('/api/portfolio')
def add_portfolio(payload:PortfolioIn,user=Depends(require('student')),db:Session=Depends(get_db)):
    item=PortfolioItem(student_id=user.id,title=payload.title,summary=payload.summary,url=payload.url,skills=','.join(payload.skills),featured=payload.featured); db.add(item); db.commit(); db.refresh(item); return row(item)
def store_resume(content:bytes,stored:str,content_type:str):
    if os.getenv('STORAGE_BACKEND','local')=='s3':
        bucket=os.getenv('S3_BUCKET'); region=os.getenv('AWS_REGION')
        if not bucket: raise HTTPException(500,'S3_BUCKET is required for S3 storage')
        import boto3
        boto3.client('s3',region_name=region).put_object(Bucket=bucket,Key=f'resumes/{stored}',Body=content,ContentType=content_type)
        return f's3://{bucket}/resumes/{stored}'
    storage=Path(os.getenv('UPLOAD_DIR','storage/resumes')); storage.mkdir(parents=True,exist_ok=True); (storage/stored).write_bytes(content); return str(storage/stored)
@app.post('/api/resumes')
async def upload_resume(file:UploadFile=File(...),user=Depends(require('student')),db:Session=Depends(get_db)):
    allowed={'application/pdf','application/vnd.openxmlformats-officedocument.wordprocessingml.document'}
    if file.content_type not in allowed: raise HTTPException(415,'Only PDF or DOCX resumes are allowed')
    max_size=5*1024*1024
    content=await file.read(max_size+1)
    if len(content)>max_size: raise HTTPException(413,'Resume must be 5MB or smaller')
    suffix=Path(file.filename or 'resume').suffix.lower(); stored=f'{user.id}_{uuid.uuid4().hex}{suffix}'; store_resume(content,stored,file.content_type)
    item=Resume(student_id=user.id,filename=stored,content_type=file.content_type,size_bytes=len(content)); db.add(item); db.commit(); db.refresh(item); return row(item)
@app.get('/api/notifications')
def notifications(user=Depends(current_user),db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(Notification).where(Notification.user_id==user.id).order_by(Notification.created_at.desc())).all()]
@app.patch('/api/notifications/{notification_id}/read')
def read_notification(notification_id:int,user=Depends(current_user),db:Session=Depends(get_db)):
    item=db.get(Notification,notification_id)
    if not item or item.user_id!=user.id: raise HTTPException(404,'Notification not found')
    item.read=True; db.commit(); return row(item)
@app.post('/api/feedback')
def create_feedback(payload:FeedbackIn,user=Depends(require('student')),db:Session=Depends(get_db)):
    if not db.get(Mentor,payload.mentor_id): raise HTTPException(404,'Mentor not found')
    item=Feedback(from_user_id=user.id,mentor_id=payload.mentor_id,rating=payload.rating,comment=payload.comment); db.add(item); db.commit(); return row(item)
@app.get('/api/mentors/{mentor_id}/feedback')
def mentor_feedback(mentor_id:int,db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(Feedback).where(Feedback.mentor_id==mentor_id)).all()]
@app.post('/api/recruiter/internships')
def create_internship(payload:InternshipIn,user=Depends(require('recruiter','admin')),db:Session=Depends(get_db)):
    if user.role=='recruiter':
        profile=db.scalar(select(RecruiterProfile).where(RecruiterProfile.user_id==user.id))
        if not profile or not profile.company_id or not profile.verified: raise HTTPException(403,'Company verification is required before publishing internships')
    item=Internship(recruiter_id=user.id,company=payload.company,title=payload.title,location=payload.location,skills=','.join(payload.skills),type=payload.type,deadline=payload.deadline); db.add(item); db.commit(); db.refresh(item); return row(item)
@app.get('/api/recruiter/applications')
def recruiter_applications(user=Depends(require('recruiter','admin')),db:Session=Depends(get_db)):
    ids=select(Internship.id).where(Internship.recruiter_id==user.id)
    return [row(x) for x in db.scalars(select(Application).where(Application.internship_id.in_(ids))).all()]
@app.get('/api/recruiter/candidates')
def recruiter_candidates(q:str='',skill:str='',user=Depends(require('recruiter','admin')),db:Session=Depends(get_db)):
    students=db.scalars(select(User).where(User.role=='student',User.is_active==True)).all(); result=[]
    for student in students:
        items=db.scalars(select(PortfolioItem).where(PortfolioItem.student_id==student.id)).all(); text=' '.join([student.name,student.email]+[f'{x.title} {x.summary} {x.skills}' for x in items]).lower()
        if q.lower() in text and (not skill or skill.lower() in text): result.append({'id':student.id,'name':student.name,'email':student.email,'portfolio':[row(x) for x in items]})
    return result
@app.post('/api/recruiter/shortlists/{student_id}')
def shortlist(student_id:int,user=Depends(require('recruiter','admin')),db:Session=Depends(get_db)):
    if not db.scalar(select(User).where(User.id==student_id,User.role=='student')): raise HTTPException(404,'Student not found')
    item=db.scalar(select(Shortlist).where(Shortlist.recruiter_id==user.id,Shortlist.student_id==student_id))
    if not item: item=Shortlist(recruiter_id=user.id,student_id=student_id); db.add(item); db.commit(); db.refresh(item)
    return row(item)
@app.patch('/api/recruiter/applications/{application_id}')
def update_application(application_id:int,payload:dict,user=Depends(require('recruiter','admin')),db:Session=Depends(get_db)):
    item=db.get(Application,application_id)
    if not item: raise HTTPException(404,'Application not found')
    internship=db.get(Internship,item.internship_id)
    if user.role!='admin' and (not internship or internship.recruiter_id!=user.id): raise HTTPException(403,'Not your application')
    if payload.get('status') not in ('submitted','shortlisted','rejected','interview','hired'): raise HTTPException(422,'Invalid application status')
    item.status=payload['status']; db.add(Notification(user_id=item.student_id,title='Application updated',body=f'Your application is now {item.status}.')); db.commit(); return row(item)
@app.get('/api/admin/users')
def admin_users(user=Depends(require('admin')),db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(User).order_by(User.created_at.desc())).all()]
@app.get('/api/admin/skills')
def admin_skills(user=Depends(require('admin')),db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(Skill).order_by(Skill.name)).all()]
@app.post('/api/admin/skills')
def admin_create_skill(payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    name=str(payload.get('name','')).strip()
    if not name: raise HTTPException(422,'Skill name is required')
    if db.scalar(select(Skill).where(Skill.name.ilike(name))): raise HTTPException(409,'Skill already exists')
    item=Skill(name=name); db.add(item); db.add(AuditLog(actor_id=user.id,action='skill.created')); db.commit(); db.refresh(item); return row(item)
@app.get('/api/admin/feedback')
def admin_feedback(user=Depends(require('admin')),db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(Feedback).order_by(Feedback.id.desc()).limit(500)).all()]
@app.post('/api/admin/notifications')
def admin_broadcast(payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    title=str(payload.get('title','')).strip(); body=str(payload.get('body','')).strip(); role=payload.get('role')
    if not title or not body: raise HTTPException(422,'Title and body are required')
    query=select(User).where(User.is_active==True)
    if role in ('student','mentor','recruiter','admin'): query=query.where(User.role==role)
    recipients=db.scalars(query).all(); db.add_all([Notification(user_id=item.id,title=title,body=body) for item in recipients]); db.add(AuditLog(actor_id=user.id,action='notification.broadcast')); db.commit(); return {'sent':len(recipients)}
@app.get('/api/admin/mentors')
def admin_mentors(user=Depends(require('admin')),db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(Mentor).order_by(Mentor.name)).all()]
@app.patch('/api/admin/mentors/{mentor_id}/verified')
def verify_mentor(mentor_id:int,payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    mentor=db.get(Mentor,mentor_id)
    if not mentor: raise HTTPException(404,'Mentor not found')
    mentor.verified=bool(payload.get('verified',True)); db.add(AuditLog(actor_id=user.id,action='mentor.verification.updated')); db.commit(); return row(mentor)
@app.get('/api/admin/companies')
def admin_companies(user=Depends(require('admin')),db:Session=Depends(get_db)):
    return [{'company':row(c),'recruiters':[row(x) for x in db.scalars(select(RecruiterProfile).where(RecruiterProfile.company_id==c.id)).all()]} for c in db.scalars(select(Company).order_by(Company.name)).all()]
@app.patch('/api/admin/companies/{company_id}/verified')
def verify_company(company_id:int,payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    company=db.get(Company,company_id)
    if not company: raise HTTPException(404,'Company not found')
    verified=bool(payload.get('verified',True))
    for profile in db.scalars(select(RecruiterProfile).where(RecruiterProfile.company_id==company.id)).all(): profile.verified=verified
    db.add(AuditLog(actor_id=user.id,action='company.verification.updated')); db.commit(); return {'company_id':company.id,'verified':verified}
@app.get('/api/admin/users.csv')
def export_users_csv(user=Depends(require('admin')),db:Session=Depends(get_db)):
    stream=io.StringIO(); writer=csv.writer(stream); writer.writerow(['id','name','email','role','is_active','created_at'])
    for item in db.scalars(select(User).order_by(User.id)).all(): writer.writerow([item.id,item.name,item.email,item.role,item.is_active,item.created_at.isoformat()])
    return StreamingResponse(iter([stream.getvalue()]),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=launchloop-users.csv'})
@app.get('/api/admin/audit-logs')
def admin_audit_logs(user=Depends(require('admin')),db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(200)).all()]
@app.patch('/api/admin/users/{user_id}/active')
def admin_toggle_user(user_id:int,payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    target=db.get(User,user_id)
    if not target: raise HTTPException(404,'User not found')
    target.is_active=bool(payload.get('is_active',True)); db.add(AuditLog(actor_id=user.id,action='user.status.updated')); db.commit(); return row(target)
@app.get('/api/admin/questions')
def admin_questions(user=Depends(require('admin')),db:Session=Depends(get_db)): return [row(x) for x in db.scalars(select(Question)).all()]
@app.patch('/api/admin/questions/{question_id}')
def update_question(question_id:int,payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    item=db.get(Question,question_id)
    if not item: raise HTTPException(404,'Question not found')
    for key in ('prompt','answer','explanation','difficulty','active'):
        if key in payload: setattr(item,key,payload[key])
    db.add(AuditLog(actor_id=user.id,action='question.updated')); db.commit(); return row(item)
@app.delete('/api/admin/questions/{question_id}')
def delete_question(question_id:int,user=Depends(require('admin')),db:Session=Depends(get_db)):
    item=db.get(Question,question_id)
    if not item: raise HTTPException(404,'Question not found')
    item.active=False; db.add(AuditLog(actor_id=user.id,action='question.archived')); db.commit(); return {'status':'archived','id':question_id}
@app.post('/api/admin/courses')
def admin_create_course(payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    item=Course(title=payload['title'],category=payload.get('category','Core'),level=payload.get('level','Beginner'),duration=payload.get('duration','4 weeks'),description=payload.get('description','')); db.add(item); db.add(AuditLog(actor_id=user.id,action='course.created')); db.commit(); db.refresh(item); return row(item)
@app.patch('/api/admin/courses/{course_id}')
def admin_update_course(course_id:int,payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    item=db.get(Course,course_id)
    if not item: raise HTTPException(404,'Course not found')
    for key in ('title','category','level','duration','description'):
        if key in payload: setattr(item,key,payload[key])
    db.add(AuditLog(actor_id=user.id,action='course.updated')); db.commit(); return row(item)
@app.post('/api/admin/courses/{course_id}/modules')
def admin_create_module(course_id:int,payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    if not db.get(Course,course_id): raise HTTPException(404,'Course not found')
    item=CourseModule(course_id=course_id,title=payload['title'],position=int(payload.get('position',1))); db.add(item); db.add(AuditLog(actor_id=user.id,action='module.created')); db.commit(); db.refresh(item); return row(item)
@app.post('/api/admin/modules/{module_id}/lessons')
def admin_create_lesson(module_id:int,payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    if not db.get(CourseModule,module_id): raise HTTPException(404,'Module not found')
    item=Lesson(module_id=module_id,title=payload['title'],content=payload.get('content',''),position=int(payload.get('position',1))); db.add(item); db.add(AuditLog(actor_id=user.id,action='lesson.created')); db.commit(); db.refresh(item); return row(item)
@app.post('/api/admin/projects')
def admin_create_project(payload:dict,user=Depends(require('admin')),db:Session=Depends(get_db)):
    item=Project(title=payload['title'],difficulty=payload.get('difficulty','Starter'),time=payload.get('time','1–2 weeks'),tag=payload.get('tag','Career-ready'),description=payload.get('description','')); db.add(item); db.add(AuditLog(actor_id=user.id,action='project.created')); db.commit(); db.refresh(item); return row(item)
