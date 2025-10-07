// static/js/password_checker.js
document.addEventListener('DOMContentLoaded', function() {
    const passwordInput = document.getElementById('password');
    const strengthMessage = document.getElementById('password-strength-message');

    passwordInput.addEventListener('input', function() {
        const password = passwordInput.value;
        let message = "";
        let isStrong = true;

        if (password.length === 0) {
            strengthMessage.style.display = 'none';
            return;
        }

        if (password.length < 8) {
            message = "Password is too weak. Must be at least 8 characters.";
            isStrong = false;
        } else if (password.length > 24) {
            message = "Password is too long. Must be at most 24 characters.";
            isStrong = false;
        } else if (!/[A-Z]/.test(password)) {
            message = "Password must contain at least one uppercase letter.";
            isStrong = false;
        } else if (!/[a-z]/.test(password)) {
            message = "Password must contain at least one lowercase letter.";
            isStrong = false;
        } else if (!/[0-9]/.test(password)) {
            message = "Password must contain at least one digit.";
            isStrong = false;
        } else if (!/[!@#$%^&*(),.?":{}|<>]/.test(password)) {
            message = "Password must contain at least one special character.";
            isStrong = false;
        } else {
            message = "Password is strong!";
            isStrong = true;
        }

        strengthMessage.textContent = message;
        strengthMessage.style.display = 'block';
        if (isStrong) {
            strengthMessage.className = 'strength-message strong';
        } else {
            strengthMessage.className = 'strength-message weak';
        }
    });
});