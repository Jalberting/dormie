import { useEffect, useState } from "react";
import { api } from "./api";
import { Brand, Form, Page, days } from "./ui";

export function Welcome({ me, navigate }) {
  function start() {
    if (me) return navigate("home");
    navigate(localStorage.getItem("dormieReturning") ? "login" : "start");
  }

  return (
    <main id="main" className="welcome">
      <picture className="welcome-environment">
        <source
          media="(max-width: 700px), (orientation: portrait)"
          srcSet="/static/assets/welcome-portrait.svg"
        />
        <img
          src="/static/assets/welcome-landscape.svg"
          alt="An illustrated shared dorm room opens onto a leafy courtyard"
        />
      </picture>
      <div className="welcome-shade" aria-hidden="true" />
      <button
        className="welcome-account"
        aria-label={me ? "My profile" : "Resident sign in or registration"}
        onClick={() => navigate(me ? "profile" : "login")}
      >
        <img src="/static/assets/resident-access.svg" alt="" />
      </button>
      <div className="welcome-content">
        <h1 className="welcome-logo">
          <img src="/static/assets/house.svg" alt="" />
          <span>
            dormie<em>.</em>
          </span>
        </h1>
        <p className="tagline">
          A little teamwork.
          <br />
          <strong>A happier place to call home.</strong>
        </p>
        <button className="welcome-start" onClick={start}>
          START
        </button>
      </div>
    </main>
  );
}

export function Account({ page, onAuthenticated }) {
  const signup = page === "signup";
  const choosing = page === "start";
  const [residents, setResidents] = useState([]);
  useEffect(() => {
    if (page !== "login") return;
    const controller = new AbortController();
    api("/auth/residents", { signal: controller.signal })
      .then(setResidents)
      .catch(() => {
        // The username field remains available when the directory cannot load.
      });
    return () => controller.abort();
  }, [page]);

  async function save(data) {
    const password = data.get("password");
    if (signup && password !== data.get("confirmation")) {
      throw new Error("Passwords do not match.");
    }
    const body = { username: data.get("username").trim(), password };
    if (signup) body.name = data.get("name");
    await api("/auth/" + page, { method: "POST", body });
    await onAuthenticated(signup);
  }

  return (
    <main id="main" className="auth">
      <section className="auth-art">
        <img src="/static/assets/welcome-room.svg" alt="Pixel-art dormitory" />
        <h2>
          Good roommates.
          <br />
          Better routines.
        </h2>
      </section>
      <section className="auth-form">
        <a href="#welcome" aria-label="Dormie welcome">
          <Brand />
        </a>
        <h1>
          {choosing
            ? "Returning resident?"
            : signup
              ? "Create an account"
              : "Resident login"}
        </h1>
        {choosing ? (
          <div className="actions">
            <a className="button primary" href="#login">
              Yes, log in
            </a>
            <a className="button" href="#signup">
              Create an account
            </a>
          </div>
        ) : (
          <>
            <Form
              onSave={save}
              label={signup ? "Create account" : "Log in"}
              onError={(form) => {
                for (const input of form.querySelectorAll(
                  "input[type=password]",
                ))
                  input.value = "";
              }}
            >
              {signup && (
                <label>
                  Full name
                  <input
                    name="name"
                    required
                    maxLength={100}
                    autoComplete="name"
                  />
                </label>
              )}
              <label>
                Username
                <input
                  name="username"
                  required
                  pattern="[a-zA-Z0-9_]{3,40}"
                  autoComplete="username"
                  list={
                    !signup && residents.length
                      ? "resident-usernames"
                      : undefined
                  }
                />
              </label>
              {!signup && residents.length > 0 && (
                <datalist id="resident-usernames">
                  {residents.map((resident) => (
                    <option
                      key={resident.resident_id}
                      value={resident.username}
                    >
                      {resident.name}
                    </option>
                  ))}
                </datalist>
              )}
              <label>
                Password
                <input
                  type="password"
                  name="password"
                  required
                  minLength={8}
                  maxLength={128}
                  autoComplete={signup ? "new-password" : "current-password"}
                />
              </label>
              {signup && (
                <label>
                  Confirm password
                  <input
                    type="password"
                    name="confirmation"
                    required
                    minLength={8}
                    maxLength={128}
                    autoComplete="new-password"
                  />
                </label>
              )}
            </Form>
            <p>
              <a href={signup ? "#login" : "#signup"}>
                {signup
                  ? "Already have an account? Log in"
                  : "New resident? Create an account"}
              </a>
            </p>
          </>
        )}
        <a href="#welcome">Back to welcome</a>
      </section>
    </main>
  );
}

export function Availability({ data, write, onboarding, navigate }) {
  const [selected, setSelected] = useState(data.days);
  const [saved, setSaved] = useState(false);

  return (
    <Page
      title="Recurring weekly availability"
      compact
      description="Select the days you can do chores. These selections repeat every week."
    >
      <section className="card availability-card">
        <Form
          label={onboarding ? "Save and continue" : "Save availability"}
          onSave={async () => {
            if (selected.filter(Boolean).length < 3) {
              throw new Error("Select at least 3 days to continue.");
            }
            await write("/availability", "PUT", { days: selected });
            setSaved(true);
            if (onboarding) navigate("chores");
          }}
        >
          {days.map((day, index) => (
            <label className="day-toggle" key={day}>
              <span>{day}</span>
              <input
                type="checkbox"
                aria-label={day + " available"}
                checked={selected[index]}
                onChange={(event) => {
                  setSelected(
                    selected.map((value, i) =>
                      i === index ? event.target.checked : value,
                    ),
                  );
                  setSaved(false);
                }}
              />
            </label>
          ))}
          <p className="notice">
            {selected.filter(Boolean).length} of 7 days selected.
          </p>
          {selected.filter(Boolean).length < 3 && (
            <p className="form-error" role="status">Toggle at least 3 days to save your availability.</p>
          )}
          {saved && <p role="status">Availability saved.</p>}
        </Form>
      </section>
      <section className="card availability-calendar-card" aria-label="Dorm availability calendar">
        <h2>Everyone’s weekly availability</h2>
        <p className="muted">Available residents and their assigned task count for each weekday this week.</p>
        <div className="availability-calendar">
          <div className="availability-calendar-grid">
            {days.map((day, index) => {
              const available = (data.residents || []).filter((resident) => resident.days[index]);
              return <section className="availability-day-column" key={day}>
                <h3>{day}</h3>
                {available.length ? available.map((resident) => <div className="availability-person" key={resident.resident_id}>
                  <strong>{resident.name}</strong>
                  <small>{resident.task_counts[index]} {resident.task_counts[index] === 1 ? "task" : "tasks"}</small>
                </div>) : <p className="availability-none">No residents available</p>}
              </section>;
            })}
          </div>
        </div>
      </section>
    </Page>
  );
}
