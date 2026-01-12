document.addEventListener('DOMContentLoaded', function() {
const profileForm = document.getElementById('profileForm');
const loading = document.getElementById('loading');
const resultsSection = document.getElementById('resultsSection');
const jobResults = document.getElementById('jobResults');

profileForm.addEventListener('submit', async function(e) {
e.preventDefault();

// Get form values
const skillsInput = document.getElementById('skills').value;
const experience = parseInt(document.getElementById('experience').value);
const location = document.getElementById('location').value;

// Parse skills
const skills = skillsInput.split(',').map(s => s.trim()).filter(s => s.length > 0);

if (skills.length === 0) {
alert('Please enter at least one skill');
return;
}

// Create user profile
const userProfile = {
skills: skills,
experience: experience,
location: location
};

// Show loading
loading.classList.remove('hidden');
resultsSection.classList.add('hidden');
jobResults.innerHTML = '';

try {
// Call the API
const response = await fetch('/api/recommend', {
method: 'POST',
headers: {
'Content-Type': 'application/json'
},
body: JSON.stringify(userProfile)
});

const data = await response.json();

if (data.success) {
displayResults(data.recommendations);
} else {
alert('Error: ' + data.error);
}
} catch (error) {
console.error('Error:', error);
alert('An error occurred while fetching recommendations');
} finally {
loading.classList.add('hidden');
}
});

function displayResults(recommendations) {
jobResults.innerHTML = '';

if (recommendations.length === 0) {
jobResults.innerHTML = '<p class="no-results">No matching jobs found.</p>';
resultsSection.classList.remove('hidden');
return;
}

recommendations.forEach((rec, index) => {
const job = rec.job;
const scores = rec.scores;

const jobCard = createJobCard(job, scores, index + 1);
jobResults.appendChild(jobCard);
});

resultsSection.classList.remove('hidden');

// Smooth scroll to results
resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function createJobCard(job, scores, rank) {
const card = document.createElement('div');
card.className = 'job-card';

// Determine score color based on total score
let scoreClass = '';
if (scores.total_score >= 80) scoreClass = 'high-score';
else if (scores.total_score >= 60) scoreClass = 'medium-score';
else scoreClass = 'low-score';

card.innerHTML = `
<div class="job-rank">#${rank}</div>

<div class="job-header">
<h3 class="job-title">${job.title}</h3>
<p class="job-company">${job.company}</p>
</div>

<div class="job-details">
<div class="detail-item">
<span class="detail-label">Experience Required</span>
<span class="detail-value">${job.experience_required} years</span>
</div>
<div class="detail-item">
<span class="detail-label">Location</span>
<span class="detail-value">${job.location}</span>
</div>
<div class="detail-item">
<span class="detail-label">Salary</span>
<span class="detail-value">$${job.salary.toLocaleString()}</span>
</div>
</div>

<div class="skills-list">
${job.skills.map(skill => `<span class="skill-tag">${skill}</span>`).join('')}
</div>

<p class="job-description">${job.description}</p>

<div class="score-section">
<div class="total-score">
<h4>Match Score</h4>
<div class="score-value ${scoreClass}">${scores.total_score}%</div>
</div>

<div class="score-breakdown">
<div class="score-item">
<div class="score-item-label">Skills</div>
<div class="score-item-value">${scores.skills_score}%</div>
</div>
<div class="score-item">
<div class="score-item-label">Experience</div>
<div class="score-item-value">${scores.experience_score}%</div>
</div>
<div class="score-item">
<div class="score-item-label">Location</div>
<div class="score-item-value">${scores.location_score}%</div>
</div>
<div class="score-item">
<div class="score-item-label">Salary</div>
<div class="score-item-value">${scores.salary_score}%</div>
</div>
</div>
</div>
`;

return card;
}

// Add animation on scroll
const observerOptions = {
threshold: 0.1,
rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver(function(entries) {
entries.forEach(entry => {
if (entry.isIntersecting) {
entry.target.style.opacity = '1';
entry.target.style.transform = 'translateY(0)';
}
});
}, observerOptions);

// Observe job cards as they're added
const observeNewCards = new MutationObserver(function(mutations) {
mutations.forEach(function(mutation) {
mutation.addedNodes.forEach(function(node) {
if (node.classList && node.classList.contains('job-card')) {
node.style.opacity = '0';
node.style.transform = 'translateY(20px)';
node.style.transition = 'all 0.5s ease';
observer.observe(node);
}
});
});
});

observeNewCards.observe(jobResults, { childList: true });
});