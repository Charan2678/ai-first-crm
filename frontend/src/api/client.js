const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function request(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}));
    throw new Error(errorBody.detail || 'Request failed');
  }

  return response.json();
}

export function getInteractions() {
  return request('/interactions');
}

export function logInteraction(payload) {
  return request('/log-interaction', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function editInteraction(payload) {
  return request('/edit-interaction', {
    method: 'PUT',
    body: JSON.stringify(payload),
  });
}

export function agentChat(message) {
  return request('/agent-chat', {
    method: 'POST',
    body: JSON.stringify({ message }),
  });
}
