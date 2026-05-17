/* ==========================================================================
   Global E-Commerce Helper JavaScript
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Fade out Page Loader Animation
    const loader = document.getElementById('loader');
    if (loader) {
        setTimeout(() => {
            loader.classList.add('fade-out');
        }, 500); // 500ms delay to make it smooth
    }

    // 2. Dark/Light Theme Persistent Toggle
    const themeToggleBtn = document.getElementById('theme-toggle');
    const themeIcon = document.querySelector('.theme-icon');
    
    // Read saved theme or default to dark
    const savedTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-bs-theme', savedTheme);
    updateThemeIcon(savedTheme);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const currentTheme = document.documentElement.getAttribute('data-bs-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            
            document.documentElement.setAttribute('data-bs-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeIcon(newTheme);
            
            // Dispatch dynamic event so Canvas tryon workspace can adapt if needed
            window.dispatchEvent(new Event('themeChanged'));
        });
    }

    function updateThemeIcon(theme) {
        if (!themeIcon) return;
        if (theme === 'dark') {
            themeIcon.className = 'fa-solid fa-sun theme-icon';
            themeIcon.style.color = '#eab308'; // Amber sun icon
        } else {
            themeIcon.className = 'fa-solid fa-moon theme-icon';
            themeIcon.style.color = '#6366f1'; // Indigo moon icon
        }
    }

    // 3. Auto-Dismiss Toast Notifications after delay
    const toasts = document.querySelectorAll('.toast');
    toasts.forEach(toastEl => {
        const bsToast = new bootstrap.Toast(toastEl, { delay: 4000 });
        bsToast.show();
        
        // Clean up toasts from DOM after they hide
        toastEl.addEventListener('hidden.bs.toast', () => {
            toastEl.remove();
        });
    });
});
