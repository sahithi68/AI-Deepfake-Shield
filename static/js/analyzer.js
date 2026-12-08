/**
 * DeepGuard — Forensic Upload & Lightning Fast Pipeline Controller
 */
document.addEventListener('DOMContentLoaded', () => {
    const dropzone = document.getElementById('mediaDropzone');
    const fileInput = document.getElementById('fileInput');
    const dropzoneContent = document.getElementById('dropzoneContent');
    const previewCard = document.getElementById('filePreviewCard');
    const previewFilename = document.getElementById('previewFilename');
    const previewSize = document.getElementById('previewSize');
    const previewType = document.getElementById('previewType');
    const previewIcon = document.getElementById('previewIcon');
    const removeFileBtn = document.getElementById('removeFileBtn');
    const startBtn = document.getElementById('startAnalysisBtn');
    const uploadForm = document.getElementById('forensicUploadForm');

    const pipelinePanel = document.getElementById('pipelinePanel');
    const progressBar = document.getElementById('pipelineProgressBar');
    const statusText = document.getElementById('pipelineStatusText');

    let selectedFile = null;

    if (!dropzone || !fileInput) return;

    dropzone.addEventListener('click', (e) => {
        if (e.target.closest('#removeFileBtn') || e.target === fileInput) return;
        fileInput.click();
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.add('drag-over');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.remove('drag-over');
        }, false);
    });

    dropzone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        if (dt.files && dt.files.length > 0) {
            handleFileSelection(dt.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files && e.target.files.length > 0) {
            handleFileSelection(e.target.files[0]);
        }
    });

    removeFileBtn.addEventListener('click', () => {
        resetFileSelection();
    });

    // Run Sample Demo Scan Button Handler
    const runSampleBtn = document.getElementById('runSampleBtn');
    if (runSampleBtn) {
        runSampleBtn.addEventListener('click', () => {
            // Generate a fast synthetic sample canvas image
            const canvas = document.createElement('canvas');
            canvas.width = 300;
            canvas.height = 300;
            const ctx = canvas.getContext('2d');

            ctx.fillStyle = '#0b1120';
            ctx.fillRect(0, 0, 300, 300);

            ctx.fillStyle = '#dcb898';
            ctx.fillRect(75, 60, 150, 180);

            ctx.fillStyle = '#222';
            ctx.fillRect(105, 110, 25, 15);
            ctx.fillRect(170, 110, 25, 15);

            ctx.fillStyle = '#a44';
            ctx.fillRect(125, 180, 50, 12);

            ctx.strokeStyle = '#00f0ff';
            ctx.lineWidth = 2;
            ctx.strokeRect(65, 50, 170, 200);

            canvas.toBlob((blob) => {
                const file = new File([blob], "sample_deepfake_inspection.jpg", { type: "image/jpeg" });
                
                const targetInput = document.getElementById('targetIdentityInput');
                if (targetInput && !targetInput.value.trim()) {
                    targetInput.value = "Executive Demo Target";
                }

                handleFileSelection(file);
                uploadForm.dispatchEvent(new Event('submit'));
            }, 'image/jpeg', 0.85);
        });
    }

    function handleFileSelection(file) {
        selectedFile = file;
        const ext = file.name.split('.').pop().toLowerCase();
        
        let mediaCat = 'UNKNOWN';
        let icon = '📁';
        if (['jpg', 'jpeg', 'png', 'webp'].includes(ext)) {
            mediaCat = 'IMAGE';
            icon = '🖼️';
        } else if (['mp4', 'mov', 'avi', 'mkv'].includes(ext)) {
            mediaCat = 'VIDEO';
            icon = '🎬';
        } else if (['wav', 'mp3', 'm4a'].includes(ext)) {
            mediaCat = 'AUDIO';
            icon = '🎙️';
        }

        previewFilename.textContent = file.name;
        previewSize.textContent = formatBytes(file.size);
        previewType.textContent = mediaCat;
        previewIcon.textContent = icon;

        dropzoneContent.classList.add('hidden');
        previewCard.classList.remove('hidden');
        startBtn.disabled = false;
    }

    function resetFileSelection() {
        selectedFile = null;
        fileInput.value = '';
        dropzoneContent.classList.remove('hidden');
        previewCard.classList.add('hidden');
        startBtn.disabled = true;
    }

    function formatBytes(bytes) {
        if (bytes < 1024) return bytes + ' B';
        else if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB';
        else return (bytes / 1048576).toFixed(2) + ' MB';
    }

    // Fast Form Submission Controller
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!selectedFile) return;

        pipelinePanel.classList.remove('hidden');
        
        const steps = ['Upload', 'Preprocess', 'Feature', 'AI', 'Risk', 'Evidence'];

        function updateStepUI(index, percent, message) {
            steps.forEach((step, i) => {
                const item = document.getElementById(`step${step}`);
                if (item) {
                    if (i < index) {
                        item.classList.remove('active');
                        item.classList.add('done');
                    } else if (i === index) {
                        item.classList.add('active');
                        item.classList.remove('done');
                    } else {
                        item.classList.remove('active', 'done');
                    }
                }
            });

            progressBar.style.width = `${percent}%`;
            statusText.textContent = message;
        }

        // Fast progress updates
        updateStepUI(1, 30, 'Analyzing payload & extracting forensic features...');

        const formData = new FormData(uploadForm);
        
        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok && data.success) {
                updateStepUI(5, 100, 'Forensic report generated! Loading result...');
                window.location.href = data.redirect_url;
            } else {
                pipelinePanel.classList.add('hidden');
                alert(data.error || 'Forensic analysis failed. Please check file format.');
            }
        } catch (err) {
            pipelinePanel.classList.add('hidden');
            alert('Server error occurred during forensic execution: ' + err.message);
        }
    });
});
