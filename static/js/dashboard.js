/**
 * DeepGuard — Security Dashboard Chart.js Integration
 */
document.addEventListener('DOMContentLoaded', () => {
    if (!window.dashboardData) return;

    const { riskDist, mediaDist } = window.dashboardData;

    // 1. Risk Level Distribution Chart (Doughnut)
    const riskCtx = document.getElementById('riskDistChart');
    if (riskCtx) {
        new Chart(riskCtx, {
            type: 'doughnut',
            data: {
                labels: ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'],
                datasets: [{
                    data: [
                        riskDist.LOW || 0,
                        riskDist.MEDIUM || 0,
                        riskDist.HIGH || 0,
                        riskDist.CRITICAL || 0
                    ],
                    backgroundColor: ['#10b981', '#eab308', '#f97316', '#ef4444'],
                    borderColor: '#0b1120',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: { color: '#94a3b8', font: { family: 'Inter', size: 12 } }
                    }
                }
            }
        });
    }

    // 2. Media Category Breakdown Chart (Bar)
    const mediaCtx = document.getElementById('mediaDistChart');
    if (mediaCtx) {
        new Chart(mediaCtx, {
            type: 'bar',
            data: {
                labels: ['Images', 'Videos', 'Audio'],
                datasets: [{
                    label: 'Analyzed Count',
                    data: [
                        mediaDist.image || 0,
                        mediaDist.video || 0,
                        mediaDist.audio || 0
                    ],
                    backgroundColor: '#0066ff',
                    borderRadius: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        ticks: { color: '#94a3b8' },
                        grid: { color: '#1e293b' }
                    },
                    y: {
                        beginAtZero: true,
                        ticks: { color: '#94a3b8', stepSize: 1 },
                        grid: { color: '#1e293b' }
                    }
                }
            }
        });
    }
});
