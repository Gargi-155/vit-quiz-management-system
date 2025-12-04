const apiBase = '';

document.getElementById('loginForm').addEventListener('submit', async e=>{
  e.preventDefault();
  const email = document.getElementById('email').value.trim();
  const password = document.getElementById('password').value.trim();
  const role = document.getElementById('role').value;

  // Try login first
  let res = await fetch(apiBase + '/api/login', {
    method:'POST', headers:{'Content-Type':'application/json'}, credentials:'include',
    body: JSON.stringify({email,password})
  });
  if (res.ok){
    const data = await res.json();
    if (data.role === 'teacher') window.location = '/teacher_dashboard.html';
    else window.location = '/student.html';
    return;
  }

  // If login failed, register
  res = await fetch(apiBase + '/api/register', {
    method:'POST', headers:{'Content-Type':'application/json'}, credentials:'include',
    body: JSON.stringify({email,password,role, name: email.split('@')[0]})
  });
  if (res.ok){
    alert('Registered. Now login.');
  } else {
    const err = await res.json();
    alert('Error: ' + (err.error || 'unknown'));
  }
});
