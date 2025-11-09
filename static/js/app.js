document.getElementById('patientForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const submitBtn = document.getElementById('submitBtn');
    const btnText = submitBtn.querySelector('.btn-text');
    const btnLoading = submitBtn.querySelector('.btn-loading');
    const resultsSection = document.getElementById('resultsSection');
    const errorSection = document.getElementById('errorSection');
    
    submitBtn.disabled = true;
    btnText.style.display = 'none';
    btnLoading.style.display = 'inline-flex';
    resultsSection.style.display = 'none';
    errorSection.style.display = 'none';
    
    const age = document.getElementById('age').value;
    const sex = document.getElementById('sex').value;
    const symptoms = document.getElementById('symptoms').value;
    const query = document.getElementById('query').value;
    
    const requestData = {
        patient_data: {
            age: parseInt(age),
            sex: sex,
            symptoms: symptoms
        },
        query: query
    };
    
    try {
        const response = await fetch('/api/v1/assess', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData)
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        displayResults(data);
        
    } catch (error) {
        console.error('Error:', error);
        errorSection.style.display = 'block';
        document.getElementById('errorMessage').textContent = 
            `Failed to get diagnostic assessment: ${error.message}. Please check your Dobby API credentials and try again.`;
    } finally {
        submitBtn.disabled = false;
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
    }
});

function displayResults(data) {
    const resultsSection = document.getElementById('resultsSection');
    
    const diagnosisSection = document.getElementById('diagnosisSection');
    const testsSection = document.getElementById('testsSection');
    const actionsSection = document.getElementById('actionsSection');
    const reasoningSection = document.getElementById('reasoningSection');
    const rawReportSection = document.getElementById('rawReportSection');
    
    diagnosisSection.style.display = 'none';
    testsSection.style.display = 'none';
    actionsSection.style.display = 'none';
    reasoningSection.style.display = 'none';
    rawReportSection.style.display = 'none';
    
    document.getElementById('diagnosisContent').innerHTML = '';
    document.getElementById('testsContent').innerHTML = '';
    document.getElementById('actionsContent').innerHTML = '';
    document.getElementById('reasoningContent').innerHTML = '';
    document.getElementById('rawReportContent').textContent = '';
    
    resultsSection.style.display = 'block';
    
    document.getElementById('evidenceCount').textContent = data.evidence_count || 0;
    document.getElementById('verifiedCount').textContent = data.verified_count || 0;
    
    if (data.final_report && data.final_report.timestamp) {
        const timestamp = new Date(data.final_report.timestamp);
        document.getElementById('reportTime').textContent = timestamp.toLocaleTimeString();
    } else {
        document.getElementById('reportTime').textContent = new Date().toLocaleTimeString();
    }
    
    const explanation = data.explanation || {};
    
    // Always display as formatted text, never show raw JSON
    rawReportSection.style.display = 'block';
    const rawReportContent = document.getElementById('rawReportContent');
    
    // Check if we have structured data or need to parse raw response
    let displayData = explanation;
    
    if (explanation.raw) {
        // Try to parse raw response
        try {
            const cleaned = explanation.raw.trim();
            let jsonStr = cleaned;
            
            // Strip markdown code blocks
            if (cleaned.includes('```json')) {
                jsonStr = cleaned.split('```json')[1].split('```')[0].trim();
            } else if (cleaned.includes('```')) {
                jsonStr = cleaned.split('```')[1].split('```')[0].trim();
            }
            
            // Remove leading text before first {
            if (jsonStr.includes('{')) {
                jsonStr = jsonStr.substring(jsonStr.indexOf('{'));
            }
            
            displayData = JSON.parse(jsonStr);
        } catch (e) {
            // If parsing fails, use raw text
            displayData = explanation;
        }
    }
    
    // Format and display the data as clean text
    rawReportContent.innerHTML = formatJsonAsText(displayData);
    
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function formatReportText(text) {
    try {
        const jsonData = JSON.parse(text);
        return formatJsonAsText(jsonData);
    } catch (e) {
        return formatPlainText(text);
    }
}

function formatJsonAsText(data) {
    let html = '';
    
    if (data.diagnosis_suggestions && data.diagnosis_suggestions.length > 0) {
        html += '<div class="formatted-section"><h4>🩺 Diagnostic Suggestions</h4>';
        data.diagnosis_suggestions.forEach((diag, index) => {
            html += `
                <div class="formatted-item">
                    <strong>${index + 1}. ${diag.name}</strong>
                    ${diag.confidence_percent ? `<span class="confidence-inline">(${diag.confidence_percent}% confidence)</span>` : ''}
                    <p>${diag.rationale || ''}</p>
                </div>
            `;
        });
        html += '</div>';
    }
    
    if (data.recommended_next_tests && data.recommended_next_tests.length > 0) {
        html += '<div class="formatted-section"><h4>🔬 Recommended Tests</h4><ul>';
        data.recommended_next_tests.forEach(test => {
            html += `<li>${test}</li>`;
        });
        html += '</ul></div>';
    }
    
    if (data.immediate_actions && data.immediate_actions.length > 0) {
        html += '<div class="formatted-section"><h4>⚡ Immediate Actions</h4><ul>';
        data.immediate_actions.forEach(action => {
            html += `<li>${action}</li>`;
        });
        html += '</ul></div>';
    }
    
    if (data.reasoning_trace && data.reasoning_trace.length > 0) {
        html += '<div class="formatted-section"><h4>💭 Clinical Reasoning</h4><ol>';
        data.reasoning_trace.forEach(step => {
            html += `<li>${step}</li>`;
        });
        html += '</ol></div>';
    }
    
    if (data.citations && data.citations.length > 0) {
        html += '<div class="formatted-section"><h4>📚 Evidence Citations</h4><p>';
        html += data.citations.join(', ');
        html += '</p></div>';
    }
    
    return html || '<p>No structured report data available.</p>';
}

function formatPlainText(text) {
    text = text.replace(/\\n/g, '\n');
    
    let html = '<div class="formatted-text">';
    
    const lines = text.split('\n');
    lines.forEach(line => {
        line = line.trim();
        if (!line) {
            html += '<br>';
            return;
        }
        
        if (line.match(/^#{1,3}\s/) || line.match(/^[A-Z\s]{3,}:$/)) {
            html += `<h4>${line.replace(/^#+\s*/, '')}</h4>`;
        } else if (line.match(/^[-*]\s/)) {
            html += `<li>${line.replace(/^[-*]\s/, '')}</li>`;
        } else if (line.match(/^\d+\.\s/)) {
            html += `<li>${line.replace(/^\d+\.\s/, '')}</li>`;
        } else {
            html += `<p>${line}</p>`;
        }
    });
    
    html += '</div>';
    return html;
}
