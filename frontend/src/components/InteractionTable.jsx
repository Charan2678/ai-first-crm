function formatDate(timestamp) {
  return new Intl.DateTimeFormat('en-US', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(timestamp));
}

export default function InteractionTable({ interactions }) {
  return (
    <section className="panel table-panel">
      <div className="panel-header compact">
        <div>
          <p className="eyebrow">Recent Activity</p>
          <h2>Latest interaction logs</h2>
        </div>
      </div>

      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>HCP</th>
              <th>Type</th>
              <th>Topics</th>
              <th>Sentiment</th>
              <th>Follow-up</th>
              <th>Timestamp</th>
            </tr>
          </thead>
          <tbody>
            {interactions.map((interaction) => (
              <tr key={interaction.id}>
                <td>{interaction.hcp_name}</td>
                <td>{interaction.interaction_type}</td>
                <td>{interaction.topics_discussed.join(', ')}</td>
                <td>
                  <span className={`sentiment ${interaction.sentiment.toLowerCase()}`}>
                    {interaction.sentiment}
                  </span>
                </td>
                <td>{interaction.follow_up_actions || 'None captured'}</td>
                <td>{formatDate(interaction.timestamp)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
