// Client-side form validation
document.addEventListener('DOMContentLoaded', function() {
    // Password match validation for registration form
    const registrationForm = document.querySelector('form[action="{{ url_for('register') }}"]');
    if (registrationForm) {
        registrationForm.addEventListener('submit', function(e) {
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirm_password').value;
            
            if (password !== confirmPassword) {
                e.preventDefault();
                alert('Passwords do not match!');
            }
        });
    }
    
    // Health data validation for dashboard form
    const dashboardForm = document.querySelector('form[action="{{ url_for('dashboard') }}"]');
    if (dashboardForm) {
        dashboardForm.addEventListener('submit', function(e) {
            const age = document.getElementById('age').value;
            const weight = document.getElementById('weight').value;
            const height = document.getElementById('height').value;
            
            if (age <= 0 || weight <= 0 || height <= 0) {
                e.preventDefault();
                alert('Please enter valid values for age, weight, and height (must be greater than 0).');
            }
        });
    }
});