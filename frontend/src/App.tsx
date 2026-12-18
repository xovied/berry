import { FormEvent, useCallback, useEffect, useState } from "react";
import { createRequest, listRequests, RequestStatus, SupportRequest } from "./api";

const statuses: Array<RequestStatus | "all"> = ["all", "queued", "processing", "done", "failed"];

function App() {
  const [items, setItems] = useState<SupportRequest[]>([]);
  const [filter, setFilter] = useState<RequestStatus | "all">("all");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setError(null);
      const data = await listRequests(filter);
      setItems(data.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось загрузить обращения");
    } finally {
      setLoading(false);
    }
  }, [filter]);

  useEffect(() => {
    void load();
    const timer = window.setInterval(() => void load(), 2000);
    return () => window.clearInterval(timer);
  }, [load]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!title.trim() || !description.trim()) return;
    try {
      setSaving(true);
      setError(null);
      await createRequest(title.trim(), description.trim());
      setTitle("");
      setDescription("");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось создать обращение");
    } finally {
      setSaving(false);
    }
  }

  return (
    <main className="container">
      <header>
        <p className="eyebrow">SUPPORT QUEUE</p>
        <h1>Очередь обращений</h1>
        <p className="subtitle">Создайте обращение и наблюдайте, как оно проходит обработку.</p>
      </header>

      <section className="card">
        <h2>Новое обращение</h2>
        <form onSubmit={submit}>
          <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Заголовок" maxLength={255} />
          <textarea value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Описание проблемы" rows={4} />
          <button disabled={saving}>{saving ? "Создание..." : "Создать обращение"}</button>
        </form>
      </section>

      <section className="card">
        <div className="toolbar">
          <h2>Обращения</h2>
          <select value={filter} onChange={(e) => setFilter(e.target.value as RequestStatus | "all")}>
            {statuses.map((status) => <option key={status} value={status}>{status === "all" ? "Все статусы" : status}</option>)}
          </select>
        </div>
        {error && <p className="error">{error}</p>}
        {loading ? <p className="muted">Загрузка...</p> : items.length === 0 ? <p className="muted">Обращений пока нет.</p> : (
          <div className="list">
            {items.map((item) => (
              <article className="request" key={item.id}>
                <div><h3>{item.title}</h3><p>{item.description}</p></div>
                <span className={`status ${item.status}`}>{item.status}</span>
                {item.error_reason && <p className="error">Причина: {item.error_reason}</p>}
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}

export default App;
