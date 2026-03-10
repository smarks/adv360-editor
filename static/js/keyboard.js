/* ============================================================
   ADV360 Editor — Keyboard SVG Interaction
   ============================================================ */

document.addEventListener('DOMContentLoaded', function() {
    // Add hover tooltips to keys
    document.querySelectorAll('.key-group').forEach(group => {
        const position = group.dataset.position;
        if (!position) return;

        group.addEventListener('mouseenter', function() {
            this.querySelector('title').textContent = position;
        });
    });
});
