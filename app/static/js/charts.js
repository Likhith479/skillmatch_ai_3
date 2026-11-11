// SkillMatch AI 3.0 — Chart.js Visualizations

document.addEventListener('DOMContentLoaded', () => {
    const radarCtx = document.getElementById('skillRadarChart');
    const barCtx = document.getElementById('roleComparisonBarChart');
    const doughnutCtx = document.getElementById('skillStatusDoughnutChart');

    if (!radarCtx && !barCtx && !doughnutCtx) return;

    fetch('/dashboard/api/chart-data')
        .then(res => res.json())
        .then(data => {
            // 1. Radar Chart: Required vs Current Proficiency
            if (radarCtx && data.radar) {
                new Chart(radarCtx, {
                    type: 'radar',
                    data: {
                        labels: data.radar.labels,
                        datasets: [
                            {
                                label: 'Required Proficiency (1-5)',
                                data: data.radar.required,
                                fill: true,
                                backgroundColor: 'rgba(239, 68, 68, 0.15)',
                                borderColor: 'rgba(239, 68, 68, 0.8)',
                                pointBackgroundColor: '#ef4444',
                                pointBorderColor: '#fff',
                                pointHoverBackgroundColor: '#fff',
                                pointHoverBorderColor: '#ef4444'
                            },
                            {
                                label: 'Your Current Proficiency',
                                data: data.radar.current,
                                fill: true,
                                backgroundColor: 'rgba(79, 70, 229, 0.25)',
                                borderColor: 'rgba(79, 70, 229, 1)',
                                pointBackgroundColor: '#4f46e5',
                                pointBorderColor: '#fff',
                                pointHoverBackgroundColor: '#fff',
                                pointHoverBorderColor: '#4f46e5'
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: {
                            r: {
                                angleLines: { color: '#e2e8f0' },
                                grid: { color: '#e2e8f0' },
                                min: 0,
                                max: 5,
                                ticks: { stepSize: 1, backdropColor: 'transparent' }
                            }
                        },
                        plugins: {
                            legend: { position: 'bottom' }
                        }
                    }
                });
            }

            // 2. Bar Chart: Career Match Percentage across 10 Roles
            if (barCtx && data.bar) {
                new Chart(barCtx, {
                    type: 'bar',
                    data: {
                        labels: data.bar.labels,
                        datasets: [{
                            label: 'Match Score (%)',
                            data: data.bar.scores,
                            backgroundColor: data.bar.scores.map(s => s >= 75 ? '#10b981' : (s >= 55 ? '#4f46e5' : '#f59e0b')),
                            borderRadius: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: {
                            y: {
                                min: 0,
                                max: 100,
                                ticks: { callback: v => v + '%' }
                            },
                            x: {
                                ticks: {
                                    maxRotation: 45,
                                    minRotation: 30
                                }
                            }
                        },
                        plugins: {
                            legend: { display: false }
                        }
                    }
                });
            }

            // 3. Doughnut Chart: Skill Verification Breakdown
            if (doughnutCtx && data.doughnut) {
                new Chart(doughnutCtx, {
                    type: 'doughnut',
                    data: {
                        labels: data.doughnut.labels,
                        datasets: [{
                            data: data.doughnut.counts,
                            backgroundColor: ['#10b981', '#4f46e5', '#cbd5e1'],
                            hoverOffset: 4
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { position: 'bottom' }
                        }
                    }
                });
            }
        })
        .catch(err => console.error('Error loading chart data:', err));
});
