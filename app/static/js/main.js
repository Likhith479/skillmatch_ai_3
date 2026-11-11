// SkillMatch AI 3.0 — Main JavaScript Engine

document.addEventListener('DOMContentLoaded', () => {
    // 1. Initialize Bootstrap Tooltips if available
    if (typeof bootstrap !== 'undefined' && bootstrap.Tooltip) {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(el => new bootstrap.Tooltip(el));
    }

    // 2. Auto-dismiss alerts after 6 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert && alert.parentNode) {
                alert.classList.remove('show');
                setTimeout(() => alert.remove(), 250);
            }
        }, 6000);
    });

    // 3. Link Re-verification AJAX triggers
    const verifyButtons = document.querySelectorAll('.btn-verify-link');
    verifyButtons.forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.preventDefault();
            const linkId = btn.dataset.linkId;
            const statusBadge = document.getElementById(`link-status-${linkId}`);
            const dateSpan = document.getElementById(`link-date-${linkId}`);

            btn.disabled = true;
            btn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Checking...';

            try {
                const response = await fetch(`/companies/links/${linkId}/verify`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' }
                });
                const data = await response.json();

                if (statusBadge) {
                    statusBadge.className = `status-pill ${data.status.toLowerCase().replace(' ', '-')}`;
                    statusBadge.textContent = data.status;
                }
                if (dateSpan) {
                    dateSpan.textContent = data.verified_at;
                }
                btn.innerHTML = '<i class="bi bi-check2"></i> Verified';
            } catch (err) {
                console.error('Link verification error:', err);
                btn.innerHTML = '<i class="bi bi-exclamation-triangle"></i> Retry';
            } finally {
                setTimeout(() => {
                    btn.disabled = false;
                    btn.innerHTML = '<i class="bi bi-arrow-clockwise"></i> Re-verify';
                }, 2000);
            }
        });
    });

    // 4. Roadmap status toggle AJAX
    const roadmapCheckboxes = document.querySelectorAll('.roadmap-status-toggle');
    roadmapCheckboxes.forEach(chk => {
        chk.addEventListener('change', async () => {
            const progressId = chk.dataset.progressId;
            const newStatus = chk.checked ? 'completed' : 'in_progress';
            const badge = document.getElementById(`status-badge-${progressId}`);
            const pctDisplay = document.getElementById('overall-roadmap-pct');
            const pbar = document.getElementById('roadmap-progress-bar');

            try {
                const response = await fetch('/roadmap/progress/update', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ progress_id: progressId, status: newStatus })
                });
                const data = await response.json();
                if (data.success) {
                    if (badge) {
                        badge.className = `badge ${newStatus === 'completed' ? 'bg-success' : 'bg-primary'}`;
                        badge.textContent = newStatus === 'completed' ? 'Learning Completed' : 'In Progress';
                    }
                    if (pctDisplay) pctDisplay.textContent = `${data.roadmap_percentage}%`;
                    if (pbar) pbar.style.width = `${data.roadmap_percentage}%`;
                }
            } catch (err) {
                console.error('Roadmap update error:', err);
                chk.checked = !chk.checked; // revert
            }
        });
    });
});
