import { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';

import ChatAssistant from '../components/ChatAssistant';
import InteractionForm from '../components/InteractionForm';
import InteractionTable from '../components/InteractionTable';
import {
  fetchInteractions,
  sendAgentMessage,
  submitInteraction,
  updateDraftField,
} from '../features/interactions/interactionSlice';

export default function LogInteractionScreen() {
  const dispatch = useDispatch();
  const { interactions, formDraft, chatMessages, loading, chatLoading, error } = useSelector(
    (state) => state.interactions,
  );

  useEffect(() => {
    dispatch(fetchInteractions());
  }, [dispatch]);

  function handleFieldChange(field, value) {
    dispatch(updateDraftField({ field, value }));
  }

  function handleSubmit(event) {
    event.preventDefault();
    dispatch(submitInteraction(formDraft));
  }

  function handleSend(message) {
    dispatch(sendAgentMessage(message));
  }

  return (
    <main className="screen-shell">
      {error ? <div className="error-banner">{error}</div> : null}

      <section className="workspace-grid">
        <InteractionForm
          draft={formDraft}
          onFieldChange={handleFieldChange}
          onSubmit={handleSubmit}
          isSubmitting={loading}
        />
        <ChatAssistant messages={chatMessages} onSend={handleSend} isLoading={chatLoading} />
      </section>

      <InteractionTable interactions={interactions} />
    </main>
  );
}
