import { useEffect, useState } from "react";
interface Question { category: string; question: string; focus: string; }
export function InterviewPrep() {
  const [questions, setQuestions] = useState<Question[]>([]);
  useEffect(() => { fetch("/api/interview-questions").then((r) => r.json())
    .then((d) => setQuestions(d.questions)).catch(() => setQuestions([])); }, []);
  return (<section aria-label="Interview preparation"><h2>Interview preparation</h2>
    {questions.map((q) => (<article className="card" key={q.question}>
      <small>{q.category}</small><strong>{q.question}</strong><span>{q.focus}</span>
    </article>))}</section>);
}
