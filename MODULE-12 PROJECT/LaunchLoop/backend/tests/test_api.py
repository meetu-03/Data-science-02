import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from fastapi.testclient import TestClient
from app import app, Session, engine, User, password_hash

client = TestClient(app)

def auth(role='student'):
    email=f'test_{uuid.uuid4().hex[:10]}@example.com'
    response=client.post('/api/auth/register',json={'name':'Test Builder','email':email,'password':'securepass123','role':role})
    assert response.status_code == 200
    return {'Authorization':'Bearer '+response.json()['access_token']}

def admin_auth():
    email=f'admin_{uuid.uuid4().hex[:10]}@example.com'
    db=Session(engine); db.add(User(name='Test Admin',email=email,password_hash=password_hash.hash('securepass123'),role='admin')); db.commit(); db.close()
    response=client.post('/api/auth/login',json={'email':email,'password':'securepass123'}); assert response.status_code==200
    return {'Authorization':'Bearer '+response.json()['access_token']}

def test_health_and_catalog():
    health=client.get('/api/health',headers={'X-Request-ID':'test-request'}); assert health.json()['status']=='ok' and health.json()['database']=='ok'; assert health.headers['x-content-type-options']=='nosniff'; assert health.headers['x-request-id']=='test-request'
    assert len(client.get('/api/courses').json()) >= 5
    assert len(client.get('/api/courses',params={'q':'Python','limit':1}).json()) <= 1
    assert client.get('/api/projects',params={'q':'portfolio'}).json()
    assert client.get('/api/internships',params={'q':'Frontend'}).json()
    invalid=client.post('/api/auth/login',json={'email':'not-an-email','password':'short'}); assert invalid.status_code==422 and invalid.json()['error']['code']==422

def test_refresh_token_rotation():
    email=f'refresh_{uuid.uuid4().hex[:10]}@example.com'
    response=client.post('/api/auth/register',json={'name':'Refresh','email':email,'password':'securepass123'})
    body=response.json(); assert body.get('refresh_token')
    rotated=client.post('/api/auth/refresh',json={'refresh_token':body['refresh_token']})
    assert rotated.status_code==200 and rotated.json().get('access_token')
    assert client.post('/api/auth/refresh',json={'refresh_token':body['access_token']}).status_code==401

def test_password_reset_flow():
    email=f'reset_{uuid.uuid4().hex[:10]}@example.com'
    client.post('/api/auth/register',json={'name':'Reset','email':email,'password':'securepass123'})
    request=client.post('/api/auth/forgot-password',json={'email':email}); assert request.status_code==200
    token=request.json().get('dev_token'); assert token
    reset=client.post('/api/auth/reset-password',json={'token':token,'password':'newsecure123'}); assert reset.status_code==200
    assert client.post('/api/auth/login',json={'email':email,'password':'newsecure123'}).status_code==200
    assert client.post('/api/auth/reset-password',json={'token':token,'password':'another123'}).status_code==400

def test_profile_and_password_settings():
    headers=auth(); assert client.patch('/api/me',headers=headers,json={'name':'Renamed Builder'}).json()['name']=='Renamed Builder'
    assert client.post('/api/me/change-password',headers=headers,json={'current_password':'securepass123','new_password':'changed123'}).status_code==200
    analytics=client.get('/api/student/analytics',headers=headers); assert analytics.status_code==200 and analytics.json()['momentum']==0
    profile=client.patch('/api/student/profile',headers=headers,json={'education':'B.Tech CSE','bio':'Builder'}); assert profile.status_code==200
    assert client.get('/api/me',headers=headers).json()['profile']['education']=='B.Tech CSE'
    skill=client.put('/api/student/skills',headers=headers,json={'name':'Python','level':4}); assert skill.status_code==200 and skill.json()['level']==4
    assert client.get('/api/student/skills',headers=headers).json()[0]['name']=='Python'

def test_student_course_and_assessment_flow():
    headers=auth(); assert client.post('/api/courses/1/enroll',headers=headers).status_code==200
    assert client.patch('/api/courses/1/progress',headers=headers,json={'progress':65}).json()['progress']==65
    questions=client.get('/api/assessments/1',headers=headers).json(); assert questions
    assert {'MCQ','True/False','Short answer','Code output','Debugging','Scenario-based','SQL query','Programming problem'}.issubset({q['question_type'] for q in questions})
    result=client.post('/api/assessments/submit',headers=headers,json={'course_id':1,'answers':{}})
    assert result.status_code==200 and result.json()['percentage']==0
    modules=client.get('/api/courses/1/modules',headers=headers).json(); assert len(modules)>=3
    lesson_id=modules[0]['lessons'][0]['id']; assert client.post(f'/api/lessons/{lesson_id}/complete',headers=headers).status_code==409
    assert client.put(f'/api/lessons/{lesson_id}/reflection',headers=headers,json={'content':'I can explain the core idea and when to apply it in a small project.'}).status_code==200
    assert client.post(f'/api/lessons/{lesson_id}/complete',headers=headers).json()['completed'] is True
    attempt=client.post('/api/assessments/1/attempts',headers=headers); assert attempt.status_code==200
    attempt_body=attempt.json(); assert attempt_body['attempt_id'] and attempt_body['time_limit_seconds']==900
    assert client.patch(f"/api/assessments/attempts/{attempt_body['attempt_id']}",headers=headers,json={'answers':{}}).json()['saved'] is True
    submitted=client.post(f"/api/assessments/attempts/{attempt_body['attempt_id']}/submit",headers=headers)
    assert submitted.status_code==200 and 'skill_breakdown' in submitted.json() and submitted.json()['weak_topics']
    results=client.get('/api/assessments/results/1',headers=headers)
    assert results.status_code==200 and results.json()[0]['attempt_id']==attempt_body['attempt_id']

def test_project_milestone_flow():
    headers=auth(); detail=client.get('/api/projects/1'); assert detail.status_code==200 and len(detail.json()['milestones'])>=4
    started=client.post('/api/projects/1/start',headers=headers); assert started.status_code==200
    updated=client.patch('/api/student/projects/1',headers=headers,json={'progress':100}); assert updated.status_code==200 and updated.json()['status']=='completed'

def test_every_course_has_an_assessment():
    headers=auth(); courses=client.get('/api/courses').json(); assert len(courses)>=27
    for course in courses:
        questions=client.get(f"/api/assessments/{course['id']}",headers=headers).json(); assert questions, course['title']
        assert {'MCQ','True/False','Short answer','Code output','Debugging','Scenario-based','SQL query','Programming problem'}.issubset({q['question_type'] for q in questions}), course['title']
        modules_response=client.get(f"/api/courses/{course['id']}/modules"); assert modules_response.status_code==200
        modules=modules_response.json(); assert modules and all(module['lessons'] for module in modules), course['title']

def test_admin_management_controls():
    headers=admin_auth(); created=client.post('/api/admin/skills',headers=headers,json={'name':f'Distributed Systems {uuid.uuid4().hex[:6]}'}); assert created.status_code==200
    assert client.get('/api/admin/skills',headers=headers).status_code==200
    broadcast=client.post('/api/admin/notifications',headers=headers,json={'title':'Maintenance','body':'Scheduled maintenance','role':'student'}); assert broadcast.status_code==200
    assert client.get('/api/admin/feedback',headers=headers).status_code==200

def test_role_permissions_and_portfolio():
    student=auth(); recruiter=auth('recruiter')
    assert client.get('/api/admin/users',headers=student).status_code==403
    assert client.get('/api/recruiter/applications',headers=recruiter).status_code==200
    company=client.put('/api/recruiter/company',headers=recruiter,json={'name':'Builder Labs','website':'https://builder.example','description':'A software team'})
    assert company.status_code==200 and company.json()['name']=='Builder Labs'
    assert client.get('/api/recruiter/company',headers=recruiter).json()['website']=='https://builder.example'
    assert client.put('/api/recruiter/company',headers=student,json={'name':'Nope'}).status_code==403
    assert client.post('/api/recruiter/internships',headers=recruiter,json={'company':'Builder Labs','title':'Backend Intern','location':'Remote','skills':['Python']}).status_code==403
    item=client.post('/api/portfolio',headers=student,json={'title':'Test project','summary':'A useful project','skills':['Python']})
    assert item.status_code==200 and client.get('/api/portfolio',headers=student).json()
    assert client.get('/api/recruiter/candidates?q=useful',headers=recruiter).status_code==200

def test_upload_validation_and_duplicate_application():
    headers=auth()
    assert client.post('/api/resumes',headers=headers,files={'file':('resume.txt',b'nope','text/plain')}).status_code==415
    assert client.post('/api/resumes',headers=headers,files={'file':('large.pdf',b'x'*(5*1024*1024+1),'application/pdf')}).status_code==413
    uploaded=client.post('/api/resumes',headers=headers,files={'file':('resume.pdf',b'%PDF-1.4 test','application/pdf')})
    assert uploaded.status_code==200 and Path('storage/resumes',uploaded.json()['filename']).exists()
    assert client.post('/api/applications',headers=headers,json={'internship_id':1}).status_code==200
    assert client.post('/api/applications',headers=headers,json={'internship_id':1}).status_code==409

def test_mentor_feedback_and_session_notes():
    student=auth(); mentor_email=f'mentor_{uuid.uuid4().hex[:10]}@example.com'; mentor_name='Custom Mentor '+uuid.uuid4().hex[:5]; mentor=client.post('/api/auth/register',json={'name':mentor_name,'email':mentor_email,'password':'securepass123','role':'mentor'}); mh={'Authorization':'Bearer '+mentor.json()['access_token']}; profile=client.patch('/api/mentor/profile',headers=mh,json={'role':'Staff Engineer','bio':'I help builders ship reliable systems.','expertise':'Python, APIs','experience_years':8}); assert profile.status_code==200 and profile.json()['experience_years']==8; start=datetime.now(timezone.utc)+timedelta(days=30,seconds=int(uuid.uuid4().hex[:6],16)); end=start+timedelta(hours=1); slot=client.post('/api/mentor/availability',headers=mh,json={'starts_at':start.isoformat(),'ends_at':end.isoformat()}).json(); assert slot.get('id') and slot['mentor_id']>3
    appointment=client.post('/api/appointments',headers=student,json={'mentor_id':slot['mentor_id'],'availability_id':slot['id'],'starts_at':slot['starts_at'],'ends_at':slot['ends_at']}).json()
    assert client.patch(f"/api/appointments/{appointment['id']}/notes",headers=student,json={'notes':'Student goals and next steps'}).status_code==200
    assert client.patch(f"/api/appointments/{appointment['id']}/cancel",headers=student).status_code==200
    assert client.patch(f"/api/appointments/{appointment['id']}/cancel",headers=student).status_code==409
    assert client.post('/api/feedback',headers=student,json={'mentor_id':1,'rating':5,'comment':'Clear and useful'}).status_code==200
