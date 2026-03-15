import { createAsyncThunk, createSlice } from '@reduxjs/toolkit';

import { agentChat, getInteractions, logInteraction } from '../../api/client';

function getToday() {
  return new Date().toISOString().slice(0, 10);
}

function getCurrentTime() {
  return new Date().toTimeString().slice(0, 5);
}

function createEmptyDraft() {
  return {
    hcp_name: '',
    interaction_type: 'Meeting',
    date: getToday(),
    time: getCurrentTime(),
    attendees: '',
    topics_discussed: '',
    materials_shared: '',
    samples_distributed: 0,
    sentiment: 'Neutral',
    outcomes: '',
    follow_up_actions: '',
    notes: '',
  };
}

function mergeStructuredData(draft, structuredData) {
  if (!structuredData) {
    return draft;
  }

  return {
    ...draft,
    ...structuredData,
    topics_discussed: Array.isArray(structuredData.topics_discussed)
      ? structuredData.topics_discussed.join(', ')
      : structuredData.topics_discussed ?? draft.topics_discussed,
    materials_shared: Array.isArray(structuredData.materials_shared)
      ? structuredData.materials_shared.join(', ')
      : structuredData.materials_shared ?? draft.materials_shared,
    samples_distributed: structuredData.samples_distributed ?? draft.samples_distributed,
    date: structuredData.date ?? draft.date,
    time: structuredData.time ?? draft.time,
  };
}

function upsertInteraction(interactions, nextInteraction) {
  const filtered = interactions.filter((item) => item.id !== nextInteraction.id);
  return [nextInteraction, ...filtered];
}

export const fetchInteractions = createAsyncThunk('interactions/fetchAll', async () => {
  return getInteractions();
});

export const submitInteraction = createAsyncThunk('interactions/submit', async (draft) => {
  const payload = {
    ...draft,
    topics_discussed: draft.topics_discussed,
    materials_shared: draft.materials_shared,
    samples_distributed: Number(draft.samples_distributed || 0),
  };
  return logInteraction(payload);
});

export const sendAgentMessage = createAsyncThunk('interactions/chat', async (message) => {
  return agentChat(message);
});

const interactionSlice = createSlice({
  name: 'interactions',
  initialState: {
    interactions: [],
    formDraft: createEmptyDraft(),
    chatMessages: [],
    loading: false,
    chatLoading: false,
    error: null,
  },
  reducers: {
    updateDraftField(state, action) {
      const { field, value } = action.payload;
      state.formDraft[field] = value;
    },
    resetDraft(state) {
      state.formDraft = createEmptyDraft();
    },
    clearError(state) {
      state.error = null;
    },
    applyExamplePrompt(state, action) {
      state.chatMessages.push({
        role: 'user',
        content: action.payload,
      });
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.loading = false;
        state.interactions = action.payload;
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(submitInteraction.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(submitInteraction.fulfilled, (state, action) => {
        state.loading = false;
        state.interactions = upsertInteraction(state.interactions, action.payload);
        state.formDraft = createEmptyDraft();
      })
      .addCase(submitInteraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(sendAgentMessage.pending, (state, action) => {
        state.chatLoading = true;
        state.error = null;
        state.chatMessages.push({ role: 'user', content: action.meta.arg });
      })
      .addCase(sendAgentMessage.fulfilled, (state, action) => {
        state.chatLoading = false;
        state.chatMessages.push({
          role: 'assistant',
          content: action.payload.reply,
          toolUsed: action.payload.tool_used,
        });
        state.formDraft = mergeStructuredData(state.formDraft, action.payload.structured_data);
        if (action.payload.interaction) {
          state.interactions = upsertInteraction(state.interactions, action.payload.interaction);
        }
      })
      .addCase(sendAgentMessage.rejected, (state, action) => {
        state.chatLoading = false;
        state.error = action.error.message;
        state.chatMessages.push({
          role: 'assistant',
          content: `Agent error: ${action.error.message}`,
        });
      });
  },
});

export const { updateDraftField, resetDraft, clearError } = interactionSlice.actions;
export default interactionSlice.reducer;
