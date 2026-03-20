const API_URL = 'https://3havlobjjb.execute-api.us-east-1.amazonaws.com/prod';
let resumeBase64 = '';

function handleFile(input) {
  const file = input.files[0];
  if (!file) return;

  document.getElementById('fileName').textContent = file.name;
  document.getElementById('fileSize').textContent = `PDF · ${(file.size / 1024).toFixed(0)} KB`;
  document.getElementById('fileInfo').style.display = 'flex';

  const reader = new FileReader();
  reader.onload = function(e) {
    resumeBase64 = e.target.result.split(',')[1];
  };
  reader.readAsDataURL(file);
}

async function screenResume() {
  const jobDesc = document.getElementById('jobDesc').value.trim();

  if (!resumeBase64) {
    alert('Please upload your resume first!');
    return;
  }

  if (!jobDesc) {
    alert('Please paste the job description!');
    return;
  }

  document.getElementById('loading').style.display = 'block';
  document.getElementById('results').style.display = 'none';

  try {
    const response = await fetch(API_URL + '/screen', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        resume: resumeBase64,
        job_description: jobDesc
      })
    });

    const data = await response.json();

    document.getElementById('loading').style.display = 'none';
    document.getElementById('results').style.display = 'block';

    const score = data.score;
    document.getElementById('scoreNum').textContent = score + '%';

    const ring = document.querySelector('.score-ring');
    ring.style.background = `conic-gradient(#a78bfa 0% ${score}%, rgba(255,255,255,0.1) ${score}% 100%)`;

    if (score >= 80) {
      document.getElementById('scoreTitle').textContent = 'Strong match — apply with confidence!';
    } else if (score >= 60) {
      document.getElementById('scoreTitle').textContent = 'Good match — worth applying!';
    } else if (score >= 40) {
      document.getElementById('scoreTitle').textContent = 'Partial match — some gaps to address';
    } else {
      document.getElementById('scoreTitle').textContent = 'Low match — significant gaps found';
    }

    document.getElementById('scoreDesc').textContent = data.summary;
    document.getElementById('recommendation').textContent = data.recommendation;

    const matchingDiv = document.getElementById('matchingSkills');
    matchingDiv.innerHTML = '';
    data.matching_skills.forEach(skill => {
      matchingDiv.innerHTML += `<div class="pill pill-green">${skill}</div>`;
    });

    const missingDiv = document.getElementById('missingSkills');
    missingDiv.innerHTML = '';
    data.missing_skills.forEach(skill => {
      missingDiv.innerHTML += `<div class="pill pill-red">${skill}</div>`;
    });

  } catch (error) {
    document.getElementById('loading').style.display = 'none';
    alert('Something went wrong. Please try again!');
    console.error(error);
  }
}