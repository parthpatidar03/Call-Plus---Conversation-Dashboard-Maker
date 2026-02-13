// Configuration
const API_URL = 'http://localhost:8000';

// State
let currentJobId = null;
let pollingInterval = null;

// Simple interactivity and backend integration
document.addEventListener('DOMContentLoaded', () => {
    // Tab switching
    const tabs = document.querySelectorAll('.tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
        });
    });

    // Upload button - open file picker
    const uploadButton = document.querySelector('.upload-button');
    const uploadArea = document.querySelector('.upload-area');

    // Create hidden file input
    const fileInput = document.createElement('input');
    fileInput.type = 'file';
    fileInput.accept = 'audio/*,.mp3,.wav,.m4a';
    fileInput.style.display = 'none';
    document.body.appendChild(fileInput);

    uploadButton.addEventListener('click', () => {
        fileInput.click();
    });

    // Handle file selection
    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            uploadFile(file);
        }
    });

    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--primary-indigo)';
        uploadArea.style.background = 'linear-gradient(135deg, rgba(224, 242, 254, 0.9), rgba(221, 214, 254, 0.9))';
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = 'rgba(99, 102, 241, 0.3)';
        uploadArea.style.background = 'linear-gradient(135deg, rgba(224, 242, 254, 0.5), rgba(221, 214, 254, 0.5))';
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'rgba(99, 102, 241, 0.3)';
        uploadArea.style.background = 'linear-gradient(135deg, rgba(224, 242, 254, 0.5), rgba(221, 214, 254, 0.5))';

        const file = e.dataTransfer.files[0];
        if (file) {
            uploadFile(file);
        }
    });

    // Smooth scroll
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

    // CTA button
    const ctaButton = document.querySelector('.cta-button');
    ctaButton.addEventListener('click', () => {
        document.querySelector('#demo').scrollIntoView({ behavior: 'smooth' });
    });

    // Check backend status on load
    checkBackendStatus();
});

// =============================================
// BACKEND INTEGRATION
// =============================================

async function checkBackendStatus() {
    try {
        const response = await fetch(`${API_URL}/`);
        const data = await response.json();
        console.log('✅ Backend is online:', data);
    } catch (error) {
        console.error('❌ Backend is offline. Please start the server!');
        showNotification('Backend is offline. Run: cd backend && python main.py', 'error');
    }
}

async function uploadFile(file) {
    // Validate file size (100MB limit)
    const maxSize = 100 * 1024 * 1024; // 100MB
    if (file.size > maxSize) {
        showNotification('File is too large. Maximum size is 100MB.', 'error');
        return;
    }

    // Validate file type
    if (!file.name.match(/\.(mp3|wav|m4a)$/i)) {
        showNotification('Invalid file type. Please upload MP3, WAV, or M4A.', 'error');
        return;
    }

    // Show uploading state
    updateUploadUI('uploading', file.name);

    try {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_URL}/upload`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error('Upload failed');
        }

        const data = await response.json();
        currentJobId = data.job_id;

        showNotification(`Upload successful! Job ID: ${currentJobId}`, 'success');

        // Start polling for status
        startPolling(currentJobId);

    } catch (error) {
        console.error('Upload error:', error);
        showNotification('Upload failed. Please try again.', 'error');
        updateUploadUI('ready');
    }
}

function startPolling(jobId) {
    // Clear any existing polling
    if (pollingInterval) {
        clearInterval(pollingInterval);
    }

    // Poll every 3 seconds
    pollingInterval = setInterval(async () => {
        try {
            const response = await fetch(`${API_URL}/status/${jobId}`);
            const data = await response.json();

            updateProgressUI(data);

            if (data.status === 'completed') {
                clearInterval(pollingInterval);
                showResults(jobId);
            } else if (data.status === 'failed') {
                clearInterval(pollingInterval);
                showNotification(`Processing failed: ${data.error}`, 'error');
                updateUploadUI('ready');
            }

        } catch (error) {
            console.error('Polling error:', error);
        }
    }, 3000);
}

async function showResults(jobId) {
    try {
        const response = await fetch(`${API_URL}/results/${jobId}`);
        const data = await response.json();

        // Show results in a modal or new section
        displayResults(data);
        updateUploadUI('ready');

    } catch (error) {
        console.error('Error fetching results:', error);
        showNotification('Error loading results', 'error');
    }
}

function updateUploadUI(state, fileName = '') {
    const uploadArea = document.querySelector('.upload-area');
    const uploadIcon = uploadArea.querySelector('.upload-icon');
    const uploadText = uploadArea.querySelectorAll('p')[0];
    const uploadButton = uploadArea.querySelector('.upload-button');

    switch (state) {
        case 'uploading':
            uploadIcon.textContent = '⏳';
            uploadText.textContent = `Uploading ${fileName}...`;
            uploadButton.disabled = true;
            uploadButton.style.opacity = '0.5';
            break;
        case 'processing':
            uploadIcon.textContent = '🔄';
            uploadButton.disabled = true;
            break;
        case 'ready':
        default:
            uploadIcon.textContent = '📁';
            uploadText.textContent = 'Drag & drop your audio file here';
            uploadButton.disabled = false;
            uploadButton.style.opacity = '1';
            break;
    }
}

function updateProgressUI(jobData) {
    const uploadArea = document.querySelector('.upload-area');
    const uploadText = uploadArea.querySelectorAll('p')[0];
    const uploadIcon = uploadArea.querySelector('.upload-icon');

    uploadIcon.textContent = '🔄';
    uploadText.textContent = `${jobData.message} (${jobData.progress}%)`;
}

function displayResults(data) {
    // Create results modal
    const modal = document.createElement('div');
    modal.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.8);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10000;
        padding: 2rem;
    `;

    const modalContent = document.createElement('div');
    modalContent.style.cssText = `
        background: white;
        border-radius: 24px;
        padding: 3rem;
        max-width: 800px;
        max-height: 80vh;
        overflow-y: auto;
        position: relative;
    `;

    modalContent.innerHTML = `
        <button onclick="this.closest('div[style*=fixed]').remove()" 
                style="position: absolute; top: 1rem; right: 1rem; background: none; border: none; font-size: 2rem; cursor: pointer;">×</button>
        <h2 style="margin-bottom: 2rem; color: var(--text-dark);">📊 Analysis Results</h2>
        
        <div style="margin-bottom: 2rem;">
            <h3 style="color: var(--primary-indigo); margin-bottom: 1rem;">🎙️ Transcript</h3>
            <div style="background: #f8fafc; padding: 1.5rem; border-radius: 12px; white-space: pre-wrap; font-family: monospace; max-height: 200px; overflow-y: auto;">
${data.transcript}
            </div>
        </div>
        
        <div style="margin-bottom: 2rem;">
            <h3 style="color: var(--primary-indigo); margin-bottom: 1rem;">⏱️ Speaker Times</h3>
            <div style="background: #f8fafc; padding: 1.5rem; border-radius: 12px;">
${Object.entries(data.speaker_times || {}).map(([speaker, time]) =>
        `<div style="margin-bottom: 0.5rem;"><strong>${speaker}:</strong> ${time.toFixed(1)} seconds</div>`
    ).join('')}
            </div>
        </div>
        
        <div style="margin-bottom: 2rem;">
            <h3 style="color: var(--primary-indigo); margin-bottom: 1rem;">🤖 AI Analysis</h3>
            <div style="background: #f8fafc; padding: 1.5rem; border-radius: 12px; line-height: 1.8; white-space: pre-wrap;">
${data.analysis}
            </div>
        </div>
        
        <div style="text-align: center;">
            <button onclick="this.closest('div[style*=fixed]').remove()" 
                    style="background: var(--primary-indigo); color: white; border: none; padding: 1rem 2rem; border-radius: 50px; font-weight: 600; cursor: pointer;">
                Close
            </button>
        </div>
    `;

    modal.appendChild(modalContent);
    document.body.appendChild(modal);

    showNotification('Analysis complete! 🎉', 'success');
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 2rem;
        right: 2rem;
        background: ${type === 'error' ? '#ef4444' : type === 'success' ? '#22c55e' : '#6366f1'};
        color: white;
        padding: 1rem 2rem;
        border-radius: 50px;
        z-index: 10001;
        font-weight: 600;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        animation: slideIn 0.3s ease;
    `;
    notification.textContent = message;
    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 5000);
}

// Add animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(400px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(400px); opacity: 0; }
    }
`;
document.head.appendChild(style);
