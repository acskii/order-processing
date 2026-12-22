document.addEventListener('DOMContentLoaded', function () {
    /* ---------- Auto-dismiss flash messages (3.5s) ---------- */
    var flashEls = document.querySelectorAll('.flash-message');
    flashEls.forEach(function (el) {
        // Auto-dismiss after 3.5 seconds
        setTimeout(function () {
            if (el && el.parentNode) {
                el.classList.add('fade-out');
                setTimeout(function () {
                    if (el.parentNode) el.parentNode.removeChild(el);
                }, 300);
            }
        }, 3500);
    });
});
