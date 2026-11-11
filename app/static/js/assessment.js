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

    // 2. Python Code Runner AJAX
    const runCodeBtn = document.getElementById('btn-run-python-code');
    const codeTextarea = document.getElementById('python-code-input');
    const terminalOutput = document.getElementById('python-terminal-output');

    if (runCodeBtn && codeTextarea && terminalOutput) {
        runCodeBtn.addEventListener('click', async () => {
            const code = codeTextarea.value;
            const assessmentId = runCodeBtn.dataset.assessmentId;

            runCodeBtn.disabled = true;
            runCodeBtn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Compiling & Executing...';
            terminalOutput.textContent = 'Running test cases against execution sandbox...';

            try {
                const res = await fetch('/validation/code-runner', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ code: code, assessment_id: assessmentId })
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
            } catch (err) {
                terminalOutput.textContent = `Sandbox Error: ${err.message}`;
            } finally {
                runCodeBtn.disabled = false;
                runCodeBtn.innerHTML = '<i class="bi bi-play-fill"></i> Run Code & Test Cases';
            }
        });
    }

    // 3. SQL Query Runner AJAX
    const runSqlBtn = document.getElementById('btn-run-sql-query');
    const sqlTextarea = document.getElementById('sql-query-input');
    const sqlOutput = document.getElementById('sql-terminal-output');
    const sqlTableContainer = document.getElementById('sql-table-container');

    if (runSqlBtn && sqlTextarea && sqlOutput) {
        runSqlBtn.addEventListener('click', async () => {
            const query = sqlTextarea.value;
            const assessmentId = runSqlBtn.dataset.assessmentId;

            runSqlBtn.disabled = true;
            runSqlBtn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Executing Query...';
            sqlOutput.textContent = 'Executing query on in-memory SQLite schema...';
            if (sqlTableContainer) sqlTableContainer.innerHTML = '';

            try {
                const res = await fetch('/validation/sql-runner', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query: query, assessment_id: assessmentId })
                });
                const data = await res.json();

                sqlOutput.textContent = `[SQL Engine: ${data.passed ? 'PASSED' : 'FAILED'} — Score: ${data.score_percentage}%]\n${data.output}`;
                sqlOutput.className = data.passed ? 'terminal-output border-success' : 'terminal-output border-danger';

                if (sqlTableContainer && data.student_results && data.student_results.length > 0) {
                    let tableHtml = '<table class="table table-dark table-sm table-bordered mt-2"><thead><tr><th>Result Rows</th></tr></thead><tbody>';
                    data.student_results.forEach(row => {
                        tableHtml += `<tr><td>${JSON.stringify(row)}</td></tr>`;
                    });
                    tableHtml += '</tbody></table>';
                    sqlTableContainer.innerHTML = tableHtml;
                }
            } catch (err) {
                sqlOutput.textContent = `SQL Execution Error: ${err.message}`;
            } finally {
                runSqlBtn.disabled = false;
                runSqlBtn.innerHTML = '<i class="bi bi-terminal-fill"></i> Execute SQL Query';
            }
        });
    }
});
