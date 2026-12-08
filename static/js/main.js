/**
 * DeepGuard — Dynamic Telemetry, Micro-Animations & Live Event Handlers
 */
document.addEventListener('DOMContentLoaded', () => {
    // 1. Auto-dismiss Flash Alerts
    const flashAlerts = document.querySelectorAll('.flash-alert');
    flashAlerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transition = 'opacity 0.5s ease';
            setTimeout(() => alert.remove(), 500);
        }, 5000);
    });

    // 2. Dynamic Live Console Log Ticker (Landing Page)
    const consoleFooterCode = document.querySelector('.console-footer .code-text');
    if (consoleFooterCode) {
        const liveLogs = [
            "STATUS: ELA byte variance inspection active [Region x:140, y:82]",
            "STATUS: SHA-256 evidence checksum digest verified",
            "STATUS: FFT 2D spectrum noise ratio evaluated (High-Freq Grid Noise)",
            "STATUS: OpenCV facial crop detector scanning keyframes...",
            "STATUS: Acoustic F0 pitch contour & vocoder DSP analyzer online",
            "STATUS: Dynamic Identity Risk Engine ready for incoming payloads"
        ];
        let logIndex = 0;
        setInterval(() => {
            logIndex = (logIndex + 1) % liveLogs.length;
            consoleFooterCode.style.opacity = '0';
            setTimeout(() => {
                consoleFooterCode.textContent = liveLogs[logIndex];
                consoleFooterCode.style.opacity = '1';
                consoleFooterCode.style.transition = 'opacity 0.4s ease';
            }, 200);
        }, 3500);
    }

    // 3. Dynamic Number Counter Animation (Dashboard Cards)
    const metricValues = document.querySelectorAll('.m-card-value');
    metricValues.forEach(el => {
        const targetStr = el.textContent.trim();
        const targetNum = parseInt(targetStr, 10);
        if (!isNaN(targetNum) && targetNum > 0) {
            let start = 0;
            const duration = 1000;
            const stepTime = Math.max(20, Math.floor(duration / targetNum));
            const timer = setInterval(() => {
                start += 1;
                el.textContent = start;
                if (start >= targetNum) {
                    el.textContent = targetNum;
                    clearInterval(timer);
                }
            }, stepTime);
        }
    });

    // 4. Dynamic Instant Table Search Filtering (History Page)
    const searchInput = document.querySelector('.search-input-group input[name="q"]');
    const dataTable = document.querySelector('.data-table tbody');
    if (searchInput && dataTable) {
        searchInput.addEventListener('input', (e) => {
            const term = e.target.value.toLowerCase().trim();
            const rows = dataTable.querySelectorAll('tr');
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                if (text.includes(term)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }
});
