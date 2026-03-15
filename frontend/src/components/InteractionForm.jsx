const interactionTypes = [
  'Meeting',
  'In-Person Visit',
  'Virtual Meeting',
  'Phone Call',
  'Email Follow-Up',
  'Congress Discussion',
];

const sentiments = ['Positive', 'Neutral', 'Negative'];

function Field({ label, children }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
    </label>
  );
}

export default function InteractionForm({ draft, onFieldChange, onSubmit, isSubmitting }) {
  return (
    <form className="panel form-panel" onSubmit={onSubmit}>
      <div className="form-title-block">
        <div>
          <h1 className="form-title">Log HCP Interaction</h1>
          <p className="form-subtitle">Interaction Details</p>
        </div>
      </div>

      <div className="form-grid">
        <Field label="HCP Name">
          <input
            value={draft.hcp_name}
            onChange={(event) => onFieldChange('hcp_name', event.target.value)}
            placeholder="Search or select HCP..."
            required
          />
        </Field>

        <Field label="Interaction Type">
          <select
            value={draft.interaction_type}
            onChange={(event) => onFieldChange('interaction_type', event.target.value)}
          >
            {interactionTypes.map((type) => (
              <option key={type} value={type}>
                {type}
              </option>
            ))}
          </select>
        </Field>

        <Field label="Date">
          <input type="date" value={draft.date} onChange={(event) => onFieldChange('date', event.target.value)} required />
        </Field>

        <Field label="Time">
          <input type="time" value={draft.time} onChange={(event) => onFieldChange('time', event.target.value)} required />
        </Field>

        <Field label="Attendees">
          <input
            value={draft.attendees}
            onChange={(event) => onFieldChange('attendees', event.target.value)}
            placeholder="Enter names or search..."
          />
        </Field>

        <Field label="Topics Discussed">
          <textarea
            rows="3"
            value={draft.topics_discussed}
            onChange={(event) => onFieldChange('topics_discussed', event.target.value)}
            placeholder="Enter key discussion points..."
          />
        </Field>

        <button type="button" className="voice-note-link">
          Summarize from Voice Note (Requires Consent)
        </button>

        <div className="section-heading">Materials Shared / Samples Distributed</div>

        <Field label="Materials Shared">
          <div className="inline-action-row">
            <textarea
              rows="2"
              value={draft.materials_shared}
              onChange={(event) => onFieldChange('materials_shared', event.target.value)}
              placeholder="Brochures, visual aids, papers"
            />
            <button type="button" className="secondary-button">
              Search/Add
            </button>
          </div>
        </Field>

        <Field label="Samples Distributed">
          <div className="inline-action-row compact-row">
            <input
              type="number"
              min="0"
              value={draft.samples_distributed}
              onChange={(event) => onFieldChange('samples_distributed', event.target.value)}
            />
            <button type="button" className="secondary-button">
              Add Sample
            </button>
          </div>
        </Field>

        <fieldset className="sentiment-fieldset">
          <legend>Observed/Inferred HCP Sentiment</legend>
          <div className="sentiment-options">
            {sentiments.map((sentiment) => (
              <label key={sentiment} className="sentiment-option">
                <input
                  type="radio"
                  name="sentiment"
                  value={sentiment}
                  checked={draft.sentiment === sentiment}
                  onChange={(event) => onFieldChange('sentiment', event.target.value)}
                />
                <span>{sentiment}</span>
              </label>
            ))}
          </div>
        </fieldset>

        <Field label="Outcomes">
          <textarea
            rows="3"
            value={draft.outcomes}
            onChange={(event) => onFieldChange('outcomes', event.target.value)}
            placeholder="Key outcomes or agreements..."
          />
        </Field>

        <Field label="Follow-up Actions">
          <textarea
            rows="3"
            value={draft.follow_up_actions}
            onChange={(event) => onFieldChange('follow_up_actions', event.target.value)}
            placeholder="Schedule follow-up meeting, send materials, connect MSL"
          />
        </Field>

        <Field label="Notes">
          <textarea rows="4" value={draft.notes} onChange={(event) => onFieldChange('notes', event.target.value)} />
        </Field>
      </div>

      <button className="primary-button form-submit" type="submit" disabled={isSubmitting}>
        {isSubmitting ? 'Saving...' : 'Log Interaction'}
      </button>
    </form>
  );
}
