window.onload = function () {
    const data = JSON.parse(sessionStorage.getItem('slids_results'));
    if (!data) {
        window.location.href = '/';
        return;
    }
    renderResults(data);
}

function renderResults(data) {
    const container = document.getElementById('resultsContainer');
    const { score_data, conflicts, missing, clauses, simplified } = data;

    let html = '';

    // Score card
    html += `
    <div class="score-card">
        <div class="score-number score-${score_data.color}">${score_data.score}/100</div>
        <div class="score-message">${score_data.status} — ${score_data.message}</div>
        <div class="score-grid">
            <div class="score-metric">
                <div class="metric-value">${score_data.total}</div>
                <div class="metric-label">Total Clauses</div>
            </div>
            <div class="score-metric">
                <div class="metric-value" style="color:#ef4444">${score_data.conflict_count}</div>
                <div class="metric-label">Conflicts</div>
            </div>
            <div class="score-metric">
                <div class="metric-value" style="color:#ef4444">${score_data.critical_missing_count}</div>
                <div class="metric-label">Critical Missing</div>
            </div>
            <div class="score-metric">
                <div class="metric-value" style="color:#f59e0b">${score_data.optional_missing_count}</div>
                <div class="metric-label">Optional Missing</div>
            </div>
            <div class="score-metric">
                <div class="metric-value" style="color:#10b981">${score_data.clean_count}</div>
                <div class="metric-label">Clean</div>
            </div>
        </div>
        <div style="text-align:center; margin-top:24px;">
            <button id="downloadBtn" onclick="downloadReport()" style="
                background: linear-gradient(135deg, #7c3aed, #3b82f6);
                color: white;
                border: none;
                padding: 14px 32px;
                border-radius: 12px;
                font-size: 15px;
                font-weight: 600;
                cursor: pointer;
                font-family: Inter, sans-serif;
                letter-spacing: 0.3px;
                transition: all 0.2s;
            ">📄 Download PDF Report</button>
        </div>
    </div>`;

    // OCR info box
    if (data.upload_type === 'handwritten' && data.extracted_text_preview) {
        const confidence = data.ocr_confidence || 0;
        const confidenceColor = confidence > 70 ? '#10b981' :
                               confidence > 40 ? '#f59e0b' : '#ef4444';
        const confidenceLabel = confidence > 70 ? 'Good' :
                               confidence > 40 ? 'Fair' : 'Poor';

        html += `
        <div style="
            background: rgba(6, 182, 212, 0.08);
            border: 1px solid rgba(6, 182, 212, 0.25);
            border-left: 4px solid #06b6d4;
            border-radius: 14px;
            padding: 20px;
            margin-bottom: 24px;
        ">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
                <div style="font-size:15px; font-weight:600; color:#06b6d4;">
                    ✍️ Handwritten Document — OCR Result
                </div>
                <div style="
                    border: 1px solid ${confidenceColor};
                    color: ${confidenceColor};
                    padding: 4px 12px;
                    border-radius: 20px;
                    font-size: 12px;
                    font-weight: 600;
                ">
                    OCR Confidence — ${confidence}% (${confidenceLabel})
                </div>
            </div>
            <div style="font-size:12px; color:#9ca3af; margin-bottom:8px;">
                Text extracted from your handwritten document —
            </div>
            <div style="
                background: #0f1117;
                border: 1px solid #1f2937;
                border-radius: 8px;
                padding: 12px;
                font-size:12px;
                color:#d1d5db;
                line-height:1.7;
                max-height: 150px;
                overflow-y: auto;
                font-family: monospace;
            ">
                ${data.extracted_text_preview}
            </div>
            <div style="font-size:11px; color:#6b7280; margin-top:8px;">
                ⚠️ If the extracted text looks incorrect — try uploading a clearer image with better lighting
            </div>
        </div>`;
    }

    // Conflicts
    if (conflicts.length > 0) {
        html += `<div class="section-header">🔴 Conflicts Found (${conflicts.length})</div>`;
        conflicts.forEach(c => {
            html += `
            <div class="conflict-card">
                <div class="conflict-title">
                    ⚠️ ${c.clause_a} vs ${c.clause_b} — ${c.confidence}% confidence
                </div>
                <div class="clause-pair">
                    <div class="clause-box">
                        <div class="clause-box-label">${c.clause_a}</div>
                        ${c.text_a}
                    </div>
                    <div class="clause-box">
                        <div class="clause-box-label">${c.clause_b}</div>
                        ${c.text_b}
                    </div>
                </div>
                <div class="fix-box">
                    ✏️ <strong>Suggested Fix:</strong> ${c.fix}
                </div>
            </div>`;
        });
    } else {
        html += `
        <div class="section-header">🟢 No Conflicts Found</div>
        <div class="empty-state green">
            <div class="empty-icon">✅</div>
            <div class="empty-title">Great News!</div>
            <div class="empty-desc">No contradicting clauses were detected in this document</div>
        </div>`;
    }

    // Missing clauses
    if (missing.length > 0) {
        const critical = missing.filter(m => m.severity === 'critical');
        const optional = missing.filter(m => m.severity === 'optional');

        html += `<div class="section-header">⚠️ Missing Clauses (${missing.length})</div>`;

        if (critical.length > 0) {
            html += `<p style="font-size:13px; color:#ef4444; margin-bottom:10px; font-weight:600;">
                🔴 Critical — Must have in every legal document
            </p>`;
            critical.forEach(m => {
                html += `<div class="missing-card" style="border-left-color:#ef4444; color:#fca5a5;">
                    🔴 ${m.message}
                </div>`;
            });
        }

        if (optional.length > 0) {
            html += `<p style="font-size:13px; color:#f59e0b; margin-bottom:10px; margin-top:16px; font-weight:600;">
                🟡 Optional — Recommended but not mandatory
            </p>`;
            optional.forEach(m => {
                html += `<div class="missing-card">
                    🟡 ${m.message}
                </div>`;
            });
        }
    } else {
        html += `
        <div class="section-header">✅ No Missing Clauses</div>
        <div class="empty-state green">
            <div class="empty-icon">🎉</div>
            <div class="empty-title">All Good!</div>
            <div class="empty-desc">All important clauses are present in this document</div>
        </div>`;
    }

    // Clause by clause
    html += `<div class="section-header">📄 Clause by Clause Analysis</div>`;

    if (clauses.length === 0) {
        html += `
        <div class="empty-state">
            <div class="empty-icon">📭</div>
            <div class="empty-title">No Clauses Found</div>
            <div class="empty-desc">Could not extract any clauses from this document. Try uploading a clearer version.</div>
        </div>`;
    } else {
        clauses.forEach((clause, i) => {
            html += `
            <div class="clause-item">
                <div class="clause-header" onclick="toggleClause(${i})">
                    <span>📌 Clause ${i + 1}</span>
                    <span id="arrow-${i}">▼</span>
                </div>
                <div class="clause-body" id="clause-${i}">
                    <div class="clause-col-grid">
                        <div class="clause-col">
                            <h4>Original</h4>
                            <p>${clause}</p>
                        </div>
                        <div class="clause-col">
    <h4>Simplified</h4>
    <p>${simplified[i] === clauses[i]
        ? '<span style="color:#6b7280; font-style:italic;">No simplification needed</span>'
        : simplified[i]
    }</p>
</div>
                    </div>
                </div>
            </div>`;
        });
    }

    container.innerHTML = html;
}

function toggleClause(index) {
    const body = document.getElementById(`clause-${index}`);
    const arrow = document.getElementById(`arrow-${index}`);
    body.classList.toggle('open');
    arrow.textContent = body.classList.contains('open') ? '▲' : '▼';
}

async function downloadReport() {
    const data = JSON.parse(sessionStorage.getItem('slids_results'));
    if (!data) return;

    const btn = document.getElementById('downloadBtn');
    btn.textContent = '⏳ Generating PDF...';
    btn.disabled = true;

    try {
        const response = await fetch('/download', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            throw new Error('PDF generation failed');
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'SLIDS_Report.pdf';
        a.click();
        window.URL.revokeObjectURL(url);

        btn.textContent = '✅ Downloaded!';
        setTimeout(() => {
            btn.textContent = '📄 Download PDF Report';
            btn.disabled = false;
        }, 3000);

    } catch (err) {
        btn.textContent = '❌ Failed — Try Again';
        btn.style.background = 'linear-gradient(135deg, #ef4444, #dc2626)';
        setTimeout(() => {
            btn.textContent = '📄 Download PDF Report';
            btn.style.background = 'linear-gradient(135deg, #7c3aed, #3b82f6)';
            btn.disabled = false;
        }, 3000);
    }
}