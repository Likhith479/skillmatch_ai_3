// SkillMatch AI 3.0 — Assessment, Code & SQL Runner Engine

document.addEventListener('DOMContentLoaded', () => {
    // 1. Assessment Countdown Timer
    const timerDisplay = document.getElementById('assessment-timer');
    const assessmentForm = document.getElementById('assessment-form');

    if (timerDisplay) {
        let totalSeconds = parseInt(timerDisplay.dataset.durationMinutes || '15', 10) * 60;
        const timeInput = document.getElementById('time_taken_input');
        let elapsedSeconds = 0;

        const interval = setInterval(() => {
            totalSeconds--;
            elapsedSeconds++;
            if (timeInput) timeInput.value = elapsedSeconds;

            if (totalSeconds <= 0) {
                clearInterval(interval);
                alert('Time has expired! Submitting your assessment answers now.');
                if (assessmentForm) assessmentForm.submit();
            } else {
                const mins = Math.floor(totalSeconds / 60);
                const secs = totalSeconds % 60;
                timerDisplay.textContent = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
                if (totalSeconds < 180) {
                    timerDisplay.classList.add('text-danger', 'fw-bold');
                }
            }
        }, 1000);
    }

    // Helper: show certificate & upgrade banner upon submission pass
    function renderCertBanner(containerId, data) {
        const banner = document.getElementById(containerId);
        if (!banner || !data.submitted) return;
        banner.classList.remove('d-none');

        if (data.passed) {
            banner.className = 'alert alert-success mt-3 shadow-sm border-success';
            banner.innerHTML = `
                <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
                    <div>
                        <strong class="d-block"><i class="bi bi-patch-check-fill me-1"></i> Assessment Passed &amp; Skill Validated!</strong>
                        <span class="small">Proficiency upgraded: Level ${data.old_proficiency} &rarr; <strong>Level ${data.new_proficiency}/5</strong> &bull; New Career Readiness: <strong>${data.new_readiness_score}%</strong></span>
                    </div>
                    ${data.certificate_url ? `<a href="${data.certificate_url}" class="btn btn-sm btn-success fw-semibold"><i class="bi bi-award-fill me-1"></i> View QR Certificate (${data.cert_id})</a>` : ''}
                </div>
            `;
        } else {
            banner.className = 'alert alert-warning mt-3 shadow-sm border-warning';
            banner.innerHTML = `<strong><i class="bi bi-exclamation-triangle-fill me-1"></i> Not Passed:</strong> Score ${data.score_percentage}% did not meet the required threshold. Skill rating was not upgraded.`;
        }
    }

    // 2. Python Code Runner AJAX (Test & Submit)
    const runCodeBtn = document.getElementById('btn-run-python-code');
    const submitCodeBtn = document.getElementById('btn-submit-python-code');
    const codeTextarea = document.getElementById('python-code-input');
    const terminalOutput = document.getElementById('python-terminal-output');

    async function executePythonRunner(submitFlag) {
        if (!codeTextarea || !terminalOutput) return;
        const code = codeTextarea.value;
        const activeBtn = submitFlag ? submitCodeBtn : runCodeBtn;
        const assessmentId = activeBtn ? activeBtn.dataset.assessmentId : '';

        if (runCodeBtn) runCodeBtn.disabled = true;
        if (submitCodeBtn) submitCodeBtn.disabled = true;
        if (activeBtn) activeBtn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Evaluating...';
        terminalOutput.textContent = 'Running test cases against execution sandbox...';

        try {
            const res = await fetch('/validation/code-runner', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code: code, assessment_id: assessmentId, submit: submitFlag })
            });
            const data = await res.json();

            let outStr = `[Execution Result: ${data.passed ? 'PASSED' : 'FAILED'} — Score: ${data.score_percentage}%]\n`;
            outStr += `${data.output}\n\n`;

            if (data.details && data.details.length > 0) {
                outStr += '--- Test Case Assertions ---\n';
                data.details.forEach(tc => {
                    outStr += `Test #${tc.test_num || 1} [${tc.status}]: Input: ${tc.input || ''} | Expected: ${tc.expected || ''} | Actual: ${tc.actual || tc.error || ''}\n`;
                });
            }

            terminalOutput.textContent = outStr;
            terminalOutput.className = data.passed ? 'terminal-output border-success' : 'terminal-output border-danger';

            if (submitFlag) {
                renderCertBanner('python-cert-banner', data);
            }
        } catch (err) {
            terminalOutput.textContent = `Sandbox Error: ${err.message}`;
        } finally {
            if (runCodeBtn) {
                runCodeBtn.disabled = false;
                runCodeBtn.innerHTML = '<i class="bi bi-play-fill"></i> Run Code & Test Cases';
            }
            if (submitCodeBtn) {
                submitCodeBtn.disabled = false;
                submitCodeBtn.innerHTML = '<i class="bi bi-award-fill"></i> Submit &amp; Claim Certificate';
            }
        }
    }

    if (runCodeBtn) runCodeBtn.addEventListener('click', () => executePythonRunner(false));
    if (submitCodeBtn) submitCodeBtn.addEventListener('click', () => executePythonRunner(true));

    // 3. SQL Query Runner AJAX (Test & Submit)
    const runSqlBtn = document.getElementById('btn-run-sql-query');
    const submitSqlBtn = document.getElementById('btn-submit-sql-query');
    const sqlTextarea = document.getElementById('sql-query-input');
    const sqlOutput = document.getElementById('sql-terminal-output');
    const sqlTableContainer = document.getElementById('sql-table-container');

    async function executeSqlRunner(submitFlag) {
        if (!sqlTextarea || !sqlOutput) return;
        const query = sqlTextarea.value;
        const activeBtn = submitFlag ? submitSqlBtn : runSqlBtn;
        const assessmentId = activeBtn ? activeBtn.dataset.assessmentId : '';

        if (runSqlBtn) runSqlBtn.disabled = true;
        if (submitSqlBtn) submitSqlBtn.disabled = true;
        if (activeBtn) activeBtn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Executing...';
        sqlOutput.textContent = 'Executing query on in-memory SQLite schema...';
        if (sqlTableContainer) sqlTableContainer.innerHTML = '';

        try {
            const res = await fetch('/validation/sql-runner', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: query, assessment_id: assessmentId, submit: submitFlag })
            });
            const data = await res.json();

            sqlOutput.textContent = `[SQL Engine: ${data.passed ? 'PASSED' : 'FAILED'} — Score: ${data.score_percentage}%]\n${data.output}`;
            sqlOutput.className = data.passed ? 'terminal-output border-success' : 'terminal-output border-danger';

            if (sqlTableContainer && data.student_results && data.student_results.length > 0) {
                const cols = data.columns && data.columns.length > 0 ? data.columns : ['Result'];
                let tableHtml = '<table class="table table-dark table-sm table-bordered mt-2"><thead><tr>';
                cols.forEach(c => { tableHtml += `<th>${c}</th>`; });
                tableHtml += '</tr></thead><tbody>';
                data.student_results.forEach(row => {
                    tableHtml += '<tr>';
                    if (Array.isArray(row)) {
                        row.forEach(cell => { tableHtml += `<td>${cell}</td>`; });
                    } else {
                        tableHtml += `<td>${JSON.stringify(row)}</td>`;
                    }
                    tableHtml += '</tr>';
                });
                tableHtml += '</tbody></table>';
                sqlTableContainer.innerHTML = tableHtml;
            }

            if (submitFlag) {
                renderCertBanner('sql-cert-banner', data);
            }
        } catch (err) {
            sqlOutput.textContent = `SQL Execution Error: ${err.message}`;
        } finally {
            if (runSqlBtn) {
                runSqlBtn.disabled = false;
                runSqlBtn.innerHTML = '<i class="bi bi-play-fill"></i> Execute SQL Query';
            }
            if (submitSqlBtn) {
                submitSqlBtn.disabled = false;
                submitSqlBtn.innerHTML = '<i class="bi bi-award-fill"></i> Submit &amp; Claim Certificate';
            }
        }
    }

    if (runSqlBtn) runSqlBtn.addEventListener('click', () => executeSqlRunner(false));
    if (submitSqlBtn) submitSqlBtn.addEventListener('click', () => executeSqlRunner(true));
});
