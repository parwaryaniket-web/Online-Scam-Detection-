(function () {
  const params = new URLSearchParams(window.location.search);
  const override = params.get('api');
  const host = window.location.hostname || 'localhost';
  const port = 5000;
  const apiBase = override ? override.replace(/\/+$/, '') : `http://${host}:${port}`;

  // Quick ping to keep the backend awake/available (no-op if it fails)
  fetch(`${apiBase}/api/health`).catch(() => {});
})();