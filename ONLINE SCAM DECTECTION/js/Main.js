document.addEventListener('DOMContentLoaded', function () {
  const form = document.querySelector('.main-form');
  if (!form) return;

  // Determine the backend base URL.
  // - You can override this via `?api=<url>` in the query string (useful when accessing the UI from another device).
  // - Otherwise, we assume the backend runs on the same host on port 5000.
  const apiBaseUrl = (function () {
    const params = new URLSearchParams(window.location.search);
    const override = params.get('api');
    if (override) return override.replace(/\/+$/, '');

    const host = window.location.hostname || 'localhost';
    const port = 5000;
    return `http://${host}:${port}`;
  })();

  // perform a quick health check for backend
  const statusEl = document.getElementById('backend-status');
  if (statusEl) {
    fetch(`${apiBaseUrl}/api/health`)
      .then(r => r.json())
      .then(j => {
        if (j && j.status === 'ok' && j.model_loaded) {
          statusEl.textContent = 'Backend: online';
          statusEl.style.color = '#a8f0b1';
        } else if (j && j.status === 'ok') {
          statusEl.textContent = 'Backend: online (model missing)';
          statusEl.style.color = '#f0c36a';
        } else {
          statusEl.textContent = 'Backend: offline';
          statusEl.style.color = '#f08a8a';
        }
      })
      .catch(() => {
        statusEl.textContent = 'Backend: unreachable';
        statusEl.style.color = '#f08a8a';
      });
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    const text = (document.querySelector('#rawdata') || {}).value || '';
    const algoInput = document.querySelector('input[name="algo"]:checked');
    const algo = algoInput ? algoInput.value : '';

    if (!text.trim()) {
      alert('Please enter some text');
      return;
    }
    if (!algo) {
      alert('Please select an algorithm');
      return;
    }

    // Show loading state
    const submitBtn = form.querySelector('button[type="submit"]');
    const origLabel = submitBtn ? submitBtn.textContent : null;
    if (submitBtn) { submitBtn.textContent = 'Checking...'; submitBtn.disabled = true; }

    // Send to backend for prediction
    fetch(`${apiBaseUrl}/api/predict`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: text, algorithm: algo })
    })
      .then(res => res.json())
      .then(data => {
        if (submitBtn) { submitBtn.textContent = origLabel; submitBtn.disabled = false; }
        // Build shareable URL with query parameters
        const params = new URLSearchParams({
          text: text,
          algorithm: algo,
          prediction: data.prediction || 'unknown',
          confidence: data.confidence || 'N/A'
        });
        const outputUrl = `./output/output.html?${params.toString()}`;
        
        // Navigate to output page with parameters (public/shareable)
        window.location.href = outputUrl;
      })
      .catch(err => {
        console.error('Error:', err);
        if (submitBtn) { submitBtn.textContent = origLabel; submitBtn.disabled = false; }
        alert('Backend error: ' + (err.message || err) + '\nMake sure the Flask server is running on ' + apiBaseUrl);
      });
  });
});
