from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

# Sample job database with skills, experience requirements, location, and salary
jobs_database = [
    {
        "id": 1,
        "title": "Senior Full Stack Developer",
        "company": "TechCorp Inc.",
        "skills": ["Python", "JavaScript", "React", "Node.js", "SQL"],
        "experience_required": 5,
        "location": "San Francisco",
        "salary": 150000,
        "description": "Leading development of scalable web applications"
    },
    {
        "id": 2,
        "title": "Data Scientist",
        "company": "DataMinds AI",
        "skills": ["Python", "Machine Learning", "TensorFlow", "SQL", "Statistics"],
        "experience_required": 3,
        "location": "New York",
        "salary": 130000,
        "description": "Analyzing complex datasets and building ML models"
    },
    {
        "id": 3,
        "title": "Frontend Developer",
        "company": "WebDesign Pro",
        "skills": ["JavaScript", "React", "CSS", "HTML", "TypeScript"],
        "experience_required": 2,
        "location": "Austin",
        "salary": 95000,
        "description": "Creating beautiful and responsive user interfaces"
    },
    {
        "id": 4,
        "title": "DevOps Engineer",
        "company": "CloudTech Solutions",
        "skills": ["AWS", "Docker", "Kubernetes", "Python", "Linux"],
        "experience_required": 4,
        "location": "Seattle",
        "salary": 140000,
        "description": "Managing cloud infrastructure and CI/CD pipelines"
    },
    {
        "id": 5,
        "title": "Backend Developer",
        "company": "ServerSide Inc.",
        "skills": ["Java", "Spring Boot", "SQL", "Redis", "Microservices"],
        "experience_required": 3,
        "location": "Boston",
        "salary": 120000,
        "description": "Building robust backend systems and APIs"
    },
    {
        "id": 6,
        "title": "Mobile App Developer",
        "company": "AppMakers Studio",
        "skills": ["React Native", "JavaScript", "iOS", "Android", "Firebase"],
        "experience_required": 2,
        "location": "Los Angeles",
        "salary": 110000,
        "description": "Developing cross-platform mobile applications"
    },
    {
        "id": 7,
        "title": "Machine Learning Engineer",
        "company": "AI Innovations",
        "skills": ["Python", "PyTorch", "Deep Learning", "NLP", "Computer Vision"],
        "experience_required": 4,
        "location": "San Francisco",
        "salary": 160000,
        "description": "Implementing advanced ML algorithms and models"
    },
    {
        "id": 8,
        "title": "Junior Software Engineer",
        "company": "StartupTech",
        "skills": ["JavaScript", "Python", "Git", "SQL"],
        "experience_required": 1,
        "location": "Remote",
        "salary": 75000,
        "description": "Learning and contributing to various projects"
    },
    {
        "id": 9,
        "title": "Cloud Architect",
        "company": "Enterprise Solutions",
        "skills": ["AWS", "Azure", "System Design", "Security", "Networking"],
        "experience_required": 7,
        "location": "Chicago",
        "salary": 180000,
        "description": "Designing enterprise-scale cloud solutions"
    },
    {
        "id": 10,
        "title": "UI/UX Designer",
        "company": "Creative Digital",
        "skills": ["Figma", "Adobe XD", "User Research", "Prototyping", "CSS"],
        "experience_required": 3,
        "location": "Portland",
        "salary": 100000,
        "description": "Creating intuitive and beautiful user experiences"
    }
]

def calculate_heuristic_score(user_profile, job):
    """
    Calculate heuristic score: 4*skills + 3*experience + 2*location + salary
    """
    # Skills matching (0-100 scale)
    user_skills_set = set([s.lower().strip() for s in user_profile['skills']])
    job_skills_set = set([s.lower().strip() for s in job['skills']])
    
    if len(job_skills_set) > 0:
        skills_match = (len(user_skills_set.intersection(job_skills_set)) / len(job_skills_set)) * 100
    else:
        skills_match = 0
    
    # Experience matching (0-100 scale)
    exp_diff = abs(user_profile['experience'] - job['experience_required'])
    if user_profile['experience'] >= job['experience_required']:
        experience_score = 100 - (exp_diff * 10)  # Slight penalty for overqualification
    else:
        experience_score = 100 - (exp_diff * 20)  # Larger penalty for underqualification
    experience_score = max(0, min(100, experience_score))
    
    # Location matching (0-100 scale)
    location_match = 100 if user_profile['location'].lower() == job['location'].lower() or job['location'].lower() == 'remote' else 50
    
    # Salary normalized (0-100 scale) - assuming max salary of 200k
    salary_normalized = min(100, (job['salary'] / 200000) * 100)
    
    # Calculate weighted score
    total_score = (4 * skills_match + 3 * experience_score + 2 * location_match + salary_normalized) / 10
    
    return {
        'total_score': round(total_score, 2),
        'skills_score': round(skills_match, 2),
        'experience_score': round(experience_score, 2),
        'location_score': round(location_match, 2),
        'salary_score': round(salary_normalized, 2)
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/recommend', methods=['POST'])
def recommend_jobs():
    try:
        user_profile = request.json
        
        # Calculate scores for all jobs
        job_recommendations = []
        for job in jobs_database:
            scores = calculate_heuristic_score(user_profile, job)
            job_recommendations.append({
                'job': job,
                'scores': scores
            })
        
        # Sort by total score descending
        job_recommendations.sort(key=lambda x: x['scores']['total_score'], reverse=True)
        
        return jsonify({
            'success': True,
            'recommendations': job_recommendations
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@app.route('/api/jobs', methods=['GET'])
def get_all_jobs():
    return jsonify({
        'success': True,
        'jobs': jobs_database
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)