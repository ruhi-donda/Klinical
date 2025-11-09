const form = document.getElementById('form');
const results = document.getElementById('results');
const queryInput = document.getElementById('query');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const query = queryInput.value.trim();
  if (!query) {
    results.innerHTML = 'Please describe your situation.';
    return;
  }

  results.innerHTML = 'Searching...';

  try {
    const res = await fetch('http://127.0.0.1:8000/match', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query })
    });

    const data = await res.json();
    const trials = data.trials || [];

    if (!trials.length) {
      // Show message from LLM if available, otherwise default message
      const message = data.message || 'No matching trials found. Try rephrasing or broadening your details.';
      results.innerHTML = `<div class="result"><p>${message}</p></div>`;
      return;
    }

    results.innerHTML = '';
    trials.forEach(t => {
      const div = document.createElement('div');
      div.className = 'result';
      div.innerHTML = `
        <h3>${t.title || 'Untitled trial'}</h3>
        <p><strong>Location:</strong> ${t.location || 'Not specified'}</p>
        <p><strong>Phase:</strong> ${t.phase || 'N/A'} &nbsp; <strong>Status:</strong> ${t.status || 'N/A'}</p>
        <p>${t.summary || ''}</p>
        <p><strong>Eligibility:</strong> ${t.eligibility || 'See official listing for complete criteria.'}</p>
        <p><strong>Cost / coverage:</strong> ${t.cost_info || 'See official listing or contact study team.'}</p>
        ${t.link ? `<a href="${t.link}" target="_blank">View official trial page</a>` : ''}
      `;
      results.appendChild(div);
    });

  } catch (err) {
    console.error(err);
    results.innerHTML = 'Something went wrong while searching. Please try again.';
  }
});
