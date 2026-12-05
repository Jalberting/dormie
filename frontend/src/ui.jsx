import { useEffect, useRef, useState } from "react";

export const days = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
];
export const avatar = (id) =>
  "/static/assets/resident-" + ((id - 1) % 4) + ".svg";
export const accountAvatar = (id) =>
  "/static/assets/resident-head-" + ((id - 1) % 4) + ".svg";
export const points = (value) =>
  value == null ? "—" : Number(value).toFixed(2);
export const dateText = (value) =>
  new Intl.DateTimeFormat("en-PH", {
    dateStyle: "medium",
    timeZone: "Asia/Manila",
  }).format(new Date(value.length === 10 ? value + "T00:00:00+08:00" : value));
export const timeText = (value) =>
  new Intl.DateTimeFormat("en-PH", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "Asia/Manila",
  }).format(new Date(value));
export const metrics = {
  original: "Originally assigned",
  actual: "Actual responsibility",
  completed: "Completed workload",
};
export const periods = {
  weekly: "Selected week",
  four_week: "Previous 4 completed weeks",
  cumulative: "All-time cumulative",
  average: "Per-eligible-week average",
};

export function Icon({ name, className = "" }) {
  return (
    <svg
      className={"ui-icon " + className}
      viewBox="0 0 24 24"
      fill="none"
      aria-hidden="true"
    >
      <use href={"/static/assets/ui-icons.svg?v=2#" + name} />
    </svg>
  );
}

export function Brand() {
  return (
    <span className="brand">
      <img src="/static/assets/house.svg" alt="" />
      <span>
        dormie<em>.</em>
      </span>
    </span>
  );
}

export function Page({ title, description, children, extra, compact = false }) {
  return (
    <main id="main" className={"page" + (compact ? " compact" : "")}>
      <div className="page-head">
        <div>
          <h1>{title}</h1>
          {description && <p>{description}</p>}
        </div>
        {extra}
      </div>
      {children}
    </main>
  );
}

export function Badge({ status }) {
  return (
    <span className={"badge " + status.toLowerCase()}>
      {status[0].toUpperCase() + status.slice(1)}
    </span>
  );
}

export function Metrics({ values }) {
  return Object.entries(metrics).map(([key, label]) => (
    <div className="metric" key={key}>
      <span>{label}</span>
      <strong>{points(values[key])} pts</strong>
    </div>
  ));
}

export function Form({ onSave, children, label, actions, onError }) {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const lock = useRef(false);

  async function submit(event) {
    event.preventDefault();
    if (lock.current) return;
    const form = event.currentTarget;
    const data = new FormData(form);
    lock.current = true;
    setPending(true);
    setError("");
    try {
      await onSave(data);
    } catch (failure) {
      setError(failure.message);
      onError?.(form);
    } finally {
      lock.current = false;
      setPending(false);
    }
  }

  return (
    <form onSubmit={submit}>
      {children}
      {error && (
        <p className="form-error" role="alert">
          {error}
        </p>
      )}
      <div className="actions">
        <button className="primary" disabled={pending}>
          {pending ? "Saving…" : label}
        </button>
        {actions}
      </div>
    </form>
  );
}

export function Modal({ title, children, onClose }) {
  const dialog = useRef(null);
  useEffect(() => {
    dialog.current.showModal();
  }, []);
  return (
    <dialog ref={dialog} aria-labelledby="dialog-title" onClose={onClose}>
      <div className="dialog-head">
        <h2 id="dialog-title">{title}</h2>
        <button
          type="button"
          onClick={() => dialog.current.close()}
          aria-label="Close dialog"
        >
          <Icon name="close" />
        </button>
      </div>
      {children}
    </dialog>
  );
}

export function WeekPicker({ week, onWeek, selectedDay = null, onSelectDay = null }) {
  const [error, setError] = useState("");
  const start = new Date(week + "T12:00:00Z");
  const weekDays = Array.from({ length: 7 }, (_, index) => {
    const date = new Date(start);
    date.setUTCDate(date.getUTCDate() + index);
    return {
      label: new Intl.DateTimeFormat("en", {
        weekday: "short",
        timeZone: "UTC",
      }).format(date),
      date: date.getUTCDate(),
      fullDate: date.toISOString().slice(0, 10),
    };
  });

  return (
    <div className="week-control week-strip-control">
      <div className="week-days" aria-label="Days in selected week">
        {weekDays.map((day, index) => (
          <button
            type="button"
            className={"week-day" + (index === 0 ? " week-start" : "") + (selectedDay === day.fullDate ? " active" : "")}
            key={day.fullDate}
            aria-pressed={selectedDay === day.fullDate}
            onClick={() => onSelectDay?.(selectedDay === day.fullDate ? null : day.fullDate)}
          >
            <span>{day.label}</span>
            <strong>{day.date}</strong>
          </button>
        ))}
      </div>
      <label className="week-change">
        Change week
        <input
          aria-label="Week beginning Monday"
          type="date"
          value={week}
          onChange={(event) => {
            const value = event.target.value;
            const valid = new Date(value + "T12:00:00Z").getUTCDay() === 1;
            setError(valid ? "" : "Choose a Monday.");
            if (valid) onWeek(value);
          }}
        />
      </label>
      {error && (
        <small className="form-error" role="alert">
          {error}
        </small>
      )}
    </div>
  );
}
