import { useState } from "react";
import {
  avatar,
  Badge,
  dateText,
  Form,
  Icon,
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

export function Profile({ me, write, request, logout, resume, myStats, removeSelf }) {
  const [saved, setSaved] = useState(false);
  const [leaving, setLeaving] = useState(null);
  const [removalCandidates, setRemovalCandidates] = useState(null);
  const [removalError, setRemovalError] = useState("");
  const [showProfileActions, setShowProfileActions] = useState(false);

  async function loadRemovalCandidates() {
    try { setRemovalCandidates(await request("/resident-removals")); setRemovalError(""); }
    catch (error) { setRemovalError(error.message); }
  }

  return (
    <Page title="My profile" compact>
      <div className="card stack">
        <div className="profile-header-layout">
          <div className="profile-hero">
            <img src={avatar(me.resident_id)} alt="" />
            <div>
              <h2>{me.name}</h2>
              <p>@{me.username}</p>
              <small>Member since {dateText(me.joined_at)}</small>
            </div>
          </div>
          <div className="profile-actions">
            <button className="profile-actions-toggle" aria-label={showProfileActions ? "Close settings" : "Open settings"} title={showProfileActions ? "Close settings" : "Settings"} aria-expanded={showProfileActions} onClick={() => setShowProfileActions(!showProfileActions)}>
              <Icon name="settings" />
            </button>
            {showProfileActions && <div className="profile-actions-list">
              <a className="button" href="#availability"><Icon name="availability" />My availability</a>
              <a className="button" href="#chores"><Icon name="chores" />My chore ratings</a>
              <button onClick={myStats}><Icon name="statistics" />My statistics</button>
              <button onClick={resume}><Icon name="profile" />Resume setup</button>
              <button onClick={() => setLeaving("login")}><Icon name="delegations" />Switch resident</button>
              <button className="danger" onClick={() => setLeaving("welcome")}><Icon name="close" />Log out</button>
            </div>}
          </div>
        </div>
        <details onToggle={(event) => { if (event.currentTarget.open && removalCandidates === null) loadRemovalCandidates(); }}>
          <summary>Request to remove another resident</summary>
          <p>Every other active resident must vote to remove an account. Once all votes are in, their account is deleted and unfinished tasks are redistributed.</p>
          {removalError && <p className="form-error" role="alert">{removalError}</p>}
          {removalCandidates === null ? <button onClick={loadRemovalCandidates}>Load resident list</button> : removalCandidates.map((person) => <label className="day-toggle" key={person.resident_id}>
            <span>{person.name} · {person.votes} of {person.required} votes</span>
            <input type="checkbox" checked={person.voted} onChange={async (event) => {
              try {
                const result = await write("/resident-removals/vote", "POST", { target_resident_id: person.resident_id, remove: event.target.checked });
                if (result.removed) setRemovalCandidates((current) => current?.filter((item) => item.resident_id !== person.resident_id) ?? []);
                else await loadRemovalCandidates();
              } catch (error) { setRemovalError(error.message); }
            }} />
          </label>)}
          {removalCandidates?.length === 0 && <p>No other active residents.</p>}
        </details>
        <details>
          <summary>Remove myself</summary>
          <p>This permanently deletes your account and redistributes your unfinished tasks among the remaining residents.</p>
          <button className="danger" onClick={() => setLeaving("remove-self")}>Permanently remove my account</button>
        </details>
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
      </div>
      {leaving && (
        <Modal
          title={leaving === "login" ? "Switch resident?" : leaving === "remove-self" ? "Permanently remove your account?" : "Log out?"}
          onClose={() => setLeaving(null)}
        >
          <Form label="Confirm" onSave={leaving === "remove-self" ? removeSelf : () => logout(leaving)}>
            <p>{leaving === "remove-self" ? "This permanently deletes your account. Your unfinished chores will be distributed among the remaining residents. This cannot be undone." : "This ends your current session."}</p>
          </Form>
        </Modal>
      )}
    </Page>
  );
}
