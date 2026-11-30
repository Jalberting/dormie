import { useState } from "react";
import {
  avatar,
  Badge,
  dateText,
  Form,
  Modal,
  Page,
  metrics,
  periods,
  points,
  timeText,
  WeekPicker,
} from "./ui";

const resolutionLabels = {
  accepted: "Accept",
  rejected: "Reject",
  cancelled: "Cancel request",
};

export function Delegations({ data, me, write }) {
  const [confirmation, setConfirmation] = useState(null);
  const groups = [
    [
      "Incoming",
      (item) =>
        item.status === "pending" &&
        item.substitute_resident_id === me.resident_id,
    ],
    [
      "Outgoing",
      (item) =>
        item.status === "pending" && item.resident_id === me.resident_id,
    ],
    ["History", (item) => item.status !== "pending"],
  ];

  return (
    <Page
      title="Delegations"
      description="Only the residents involved can see a request and its reason."
    >
      <div className="stack">
        {groups.map(([title, filter]) => {
          const requests = data.filter(filter);
          return (
            <section className="card" key={title}>
              <h2>{title}</h2>
              {requests.length ? (
                requests.map((item) => {
                  const actions =
                    title === "Incoming"
                      ? ["accepted", "rejected"]
                      : title === "Outgoing"
                        ? ["cancelled"]
                        : [];
                  return (
                    <article className="task" key={item.delegation_id}>
                      <div className="row">
                        <h3>{item.name}</h3>
                        <Badge status={item.status} />
                      </div>
                      <p>
                        {item.original_name} requested {item.substitute_name}
                        <br />
                        {dateText(item.due_date)} ·{" "}
                        {points(item.workload_points)} pts
                      </p>
                      <p>{item.reason}</p>
                      <small>
                        Requested {timeText(item.delegated_at)} · Manila
                      </small>
                      <div className="actions">
                        {actions.map((status) => (
                          <button
                            key={status}
                            onClick={() => setConfirmation({ item, status })}
                          >
                            {resolutionLabels[status]}
                          </button>
                        ))}
                      </div>
                    </article>
                  );
                })
              ) : (
                <p className="empty">No requests here.</p>
              )}
            </section>
          );
        })}
      </div>
      {confirmation && (
        <Modal
          title={
            resolutionLabels[confirmation.status] +
            " · " +
            confirmation.item.name
          }
          onClose={() => setConfirmation(null)}
        >
          <Form
            label="Confirm"
            onSave={async () => {
              await write(
                "/delegations/" + confirmation.item.delegation_id,
                "PATCH",
                { status: confirmation.status },
              );
              setConfirmation(null);
            }}
          >
            <p>
              {confirmation.status === "accepted"
                ? "You will become responsible for completing this chore."
                : "The original assignee will remain responsible."}
            </p>
          </Form>
        </Modal>
      )}
    </Page>
  );
}

export function Statistics({ data, me, week, onWeek, ownStats }) {
  const [period, setPeriod] = useState("weekly");
  const [metric, setMetric] = useState("actual");
  const [resident, setResident] = useState(
    ownStats ? String(me.resident_id) : "all",
  );
  const rows = data.filter(
    (row) => resident === "all" || String(row.resident_id) === resident,
  );
  const max = Math.max(1, ...rows.map((row) => row[period][metric] || 0));

  return (
    <Page
      title="Workload statistics"
      description="Points measure chore intensity."
      extra={<WeekPicker week={week} onWeek={onWeek} />}
    >
      <section className="card stack">
        <div className="grid">
          <label>
            Period
            <select
              value={period}
              onChange={(event) => setPeriod(event.target.value)}
            >
              {Object.entries(periods).map(([key, name]) => (
                <option key={key} value={key}>
                  {name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Resident
            <select
              value={resident}
              onChange={(event) => setResident(event.target.value)}
            >
              <option value="all">Everyone</option>
              {data.map((row) => (
                <option key={row.resident_id} value={row.resident_id}>
                  {row.name}
                  {row.resident_id === me.resident_id ? " (you)" : ""}
                </option>
              ))}
            </select>
          </label>
          <label>
            Chart metric
            <select
              value={metric}
              onChange={(event) => setMetric(event.target.value)}
            >
              {Object.entries(metrics).map(([key, name]) => (
                <option key={key} value={key}>
                  {name}
                </option>
              ))}
            </select>
          </label>
        </div>
        <div className="bars" aria-label="Workload comparison">
          {rows.map((row) => (
            <div className="bar" key={row.resident_id}>
              <strong>{row.name}</strong>
              <div className="bar-track" aria-hidden="true">
                <span
                  style={{
                    width: (100 * (row[period][metric] || 0)) / max + "%",
                  }}
                />
              </div>
              <span>{points(row[period][metric])}</span>
            </div>
          ))}
        </div>
        <div className="table-wrap">
          <table>
            <caption>{periods[period]} · workload points</caption>
            <thead>
              <tr>
                <th>Resident</th>
                {Object.values(metrics).map((name) => (
                  <th key={name}>{name}</th>
                ))}
                <th>Eligible weeks</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.resident_id}>
                  <th scope="row">{row.name}</th>
                  {Object.keys(metrics).map((key) => (
                    <td key={key}>{points(row[period][key])}</td>
                  ))}
                  <td>{row.eligible_weeks}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </Page>
  );
}

const ruleTopics = [
  "Cleanliness & chores",
  "Shared spaces",
  "Waste management",
  "Quiet hours",
  "Guests & visitors",
  "Safety & security",
  "Respect & conduct",
  "Violations & penalties",
];

export function Rules() {
  return (
    <Page title="Dorm rules" compact>
      <section className="card">
        <p className="notice">Rules are pending approval.</p>
        {ruleTopics.map((topic) => (
          <details key={topic}>
            <summary>{topic}</summary>
            <p>Policy pending approval.</p>
          </details>
        ))}
      </section>
    </Page>
  );
}

export function Profile({ me, write, logout, resume, myStats }) {
  const [saved, setSaved] = useState(false);
  const [leaving, setLeaving] = useState(null);

  return (
    <Page title="My profile" compact>
      <div className="card stack">
        <div className="profile-hero">
          <img src={avatar(me.resident_id)} alt="" />
          <div>
            <h2>{me.name}</h2>
            <p>@{me.username}</p>
            <small>Member since {dateText(me.joined_at)}</small>
          </div>
        </div>
        <Form
          label="Save name"
          onSave={async (fields) => {
            await write("/me", "PATCH", { name: fields.get("name") });
            setSaved(true);
          }}
        >
          <label>
            Display name
            <input
              name="name"
              required
              maxLength={100}
              defaultValue={me.name}
              onChange={() => setSaved(false)}
            />
          </label>
          {saved && <p role="status">Display name saved.</p>}
        </Form>
        <div className="actions">
          <a className="button" href="#availability">
            My availability
          </a>
          <a className="button" href="#chores">
            My chore ratings
          </a>
          <button onClick={myStats}>My statistics</button>
          <button onClick={resume}>Resume setup</button>
          <button onClick={() => setLeaving("login")}>Switch resident</button>
          <button className="danger" onClick={() => setLeaving("welcome")}>
            Log out
          </button>
        </div>
      </div>
      {leaving && (
        <Modal
          title={leaving === "login" ? "Switch resident?" : "Log out?"}
          onClose={() => setLeaving(null)}
        >
          <Form label="Confirm" onSave={() => logout(leaving)}>
            <p>This ends your current session.</p>
          </Form>
        </Modal>
      )}
    </Page>
  );
}
