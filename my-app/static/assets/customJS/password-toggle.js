// my-app/static/assets/customJS/password-toggle.js
document.addEventListener('DOMContentLoaded', function() {
    // Función para alternar visibilidad de contraseña
    function togglePassword(inputId, iconId) {
        const passwordInput = document.getElementById(inputId);
        const eyeIcon = document.getElementById(iconId);
        
        if (passwordInput && eyeIcon) {
            eyeIcon.addEventListener('click', function() {
                if (passwordInput.type === 'password') {
                    passwordInput.type = 'text';
                    eyeIcon.classList.remove('bx-hide');
                    eyeIcon.classList.add('bx-show');
                } else {
                    passwordInput.type = 'password';
                    eyeIcon.classList.remove('bx-show');
                    eyeIcon.classList.add('bx-hide');
                }
            });
        }
    }
    
    // Aplicar a todos los campos de contraseña
    togglePassword('pass_user', 'togglePassUser');
    togglePassword('password', 'togglePassword');
    togglePassword('new_pass_user', 'toggleNewPass');
    togglePassword('repetir_pass_user', 'toggleRepeatPass');
    togglePassword('pass_actual', 'toggleCurrentPass');
    togglePassword('contrasena', 'toggleContrasena');
    togglePassword('nueva_contrasena', 'toggleNuevaContrasena');
});
