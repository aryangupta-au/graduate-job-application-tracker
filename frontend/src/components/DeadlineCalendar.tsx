export function DeadlineCalendar({ byDate }: { byDate: Record<string, { application_id: number; company: string; title: string; days_remaining: number }[]> }) {
  const days = Object.keys(byDate).sort();
  return (<section aria-label="Deadlines"><h2>Upcoming deadlines</h2>
    {days.length === 0 ? <p>No deadlines in the horizon.</p> : days.map((day) => (
      <div key={day}><h3>{day}</h3><ul>{byDate[day].map((item) => (
        <li key={item.application_id}>{item.company} — {item.title} ({item.days_remaining} days)</li>))}
      </ul></div>))}</section>);
}
