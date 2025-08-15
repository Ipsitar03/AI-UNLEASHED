// Handle Google login status
function checkAuthStatus() {
    fetch('/auth/status', {
        credentials: 'include'  // Important for cookies
    })
    .then(res => res.json())
    .then(data => {
        if (data.authenticated) {
            console.log('Logged in as:', data.user.name);
            // Update UI - hide login forms, show user info
            document.getElementById('container').classList.add('authenticated');
        }
    })
    .catch(err => console.error('Auth check failed:', err));
}

// Run on page load
document.addEventListener('DOMContentLoaded', checkAuthStatus);

// Toggle between sign-in/sign-up forms
const container = document.getElementById('container');
const registerBtn = document.getElementById('register');
const loginBtn = document.getElementById('login');

registerBtn.addEventListener('click', () => {
    container.classList.add("active");
});

loginBtn.addEventListener('click', () => {
    container.classList.remove("active");
});
