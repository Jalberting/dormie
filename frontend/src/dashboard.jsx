import { useRef, useState } from "react";
import { Task } from "./assignments";
import {
  avatar,
  dateText,
  Icon,
  Metrics,
  periods,
  points,
  WeekPicker,
} from "./ui";

export function Dashboard({
  me,
  residents,
  viewed,
  setViewed,
  status,
  allAssignments = null,
  week,
  onWeek,
  open,
  pending,
}) {
  const [expanded, setExpanded] = useState(false);
  const [selectedDay, setSelectedDay] = useState(null);
  const touch = useRef(null);
  const swipeHandled = useRef(false);
  const index = residents.findIndex(
    (resident) => resident.resident_id === viewed,
  );
  if (index < 0)
    return (
      <main className="loading" id="main">
        Resident unavailable.
      </main>
    );
  const selected = residents[index];
  const own = viewed === me.resident_id;

  function step(delta) {
    setViewed((current) => {
      const position = residents.findIndex(
        (resident) => resident.resident_id === current,
      );
      return residents[(position + delta + residents.length) % residents.length]
        .resident_id;
    });
  }

  function endSwipe(event) {
    if (!touch.current) return;
    const { clientX, clientY } = event.changedTouches[0];
    const dx = clientX - touch.current.clientX;
    const dy = clientY - touch.current.clientY;
    touch.current = null;
    if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.2) {
      swipeHandled.current = true;
      step(dx < 0 ? 1 : -1);
    }
  }

  const summary = status && (
    <>
      <div className="panel-profile">
        <img src={avatar(viewed)} className="avatar-thumb" alt="" />
        <div>
          <h2>{selected.name}</h2>
          <small>Member since {dateText(status.joined_at)}</small>
        </div>
      </div>
      <h3>Workload summary</h3>
      {Object.entries(periods).map(([key, label]) => (
        <div className="metric" key={key}>
          <span>{label}</span>
          <strong>{points(status[key].actual)} pts</strong>
        </div>
      ))}
      <p>
        {status.completed_count} of {status.count} responsible chores completed
      </p>
      {status.count > 0 && (
        <progress
          max={status.count}
          value={status.completed_count}
          aria-label="Completed responsible chores"
        />
      )}
    </>
  );

  const tasks = status && (
    <>
      <h3>Weekly chores</h3>
      {status.assignments.length ? (
        status.assignments.map((task) => (
          <Task
            key={task.assignment_id}
            task={task}
            me={me}
            open={open}
            readOnly={!own}
          />
        ))
      ) : (
        <p className="empty">No chores assigned this week.</p>
      )}
      <h3>Weekly workload</h3>
      <Metrics values={status.weekly} />
      {own && (
        <>
          <p>
            <a href="#delegations">{pending} pending requests involving you</a>
          </p>
          {(!me.availability_saved || me.rated_count < me.chore_count) && (
            <p className="notice">
              Finish settling in from <a href="#profile">your profile</a>.
            </p>
          )}
        </>
      )}
      <a href="#assignments">All assignments</a> ·{" "}
      <a href="#statistics">Statistics</a>
    </>
  );

  const today =
    status?.assignments.filter(
      (task) => task.responsible_id === viewed && task.due_date === me.today,
    ) ?? [];
  const nextChore =
    status?.assignments
      .filter(
        (task) => task.responsible_id === viewed && task.status !== "completed",
      )
      .sort((a, b) => a.due_date.localeCompare(b.due_date))[0] ?? null;
  const mobileChore = today.length
    ? `Today: ${today.map((task) => task.name).join(", ")}`
    : nextChore
      ? `Next up: ${nextChore.name}`
      : "No chores assigned this week.";

  return (
    <main id="main" className={"dashboard" + (expanded ? " details-open" : "")}>
      <div className="dashboard-top">
        <div className="week-pill">
          <WeekPicker week={week} onWeek={(value) => { setSelectedDay(null); onWeek(value); }} selectedDay={selectedDay} onSelectDay={setSelectedDay} />
        </div>
        {selectedDay && (
          <section className="dashboard-day-assignments" aria-label="Assignments for selected day">
            <h2>{dateText(selectedDay)} assignments</h2>
            {allAssignments === null ? <p>Loading assignments…</p> : allAssignments.filter((task) => task.due_date === selectedDay).length ? [...allAssignments.filter((task) => task.due_date === selectedDay)].sort((a, b) => Number(b.responsible_id === me.resident_id) - Number(a.responsible_id === me.resident_id)).map((task) => {
              const mine = task.responsible_id === me.resident_id;
              return <button key={task.assignment_id} className={"dashboard-day-task" + (mine ? " mine" : " others")} onClick={() => open(task, "details", !mine)}>
                <strong>{task.responsible_name} - {task.name} - {task.status === "completed" ? "Done" : "Pending"}</strong>
              </button>;
            }) : <p className="empty">No assignments for this day.</p>}
          </section>
        )}
        <div className="stage-caption">
          <button
            className="close-status"
            aria-expanded={expanded}
            onClick={() => setExpanded(!expanded)}
          >
            {expanded ? "Close details" : "View resident details"}
          </button>
        </div>
      </div>
      <section
        className="stage"
        tabIndex={0}
        aria-label="Resident carousel. Use left and right arrow keys."
        onKeyDown={(event) => {
          if (event.target.closest(".panel-shell")) return;
          if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
            event.preventDefault();
            step(event.key === "ArrowLeft" ? -1 : 1);
          }
          if (event.key === "Escape") setExpanded(false);
        }}
        onTouchStart={(event) => {
          swipeHandled.current = false;
          touch.current = event.touches[0];
        }}
        onTouchEnd={endSwipe}
        onTouchCancel={() => {
          touch.current = null;
        }}
      >
        <div className="characters">
          {residents.map((resident, position) => {
            const offset =
              (position - index + residents.length) % residents.length;
            const layout =
              offset === 0
                ? "selected"
                : offset === 1
                  ? "neighbor-right"
                  : offset === residents.length - 1
                    ? "neighbor-left"
                    : offset === 2
                      ? "far"
                      : "hidden-character";
            return (
              <button
                key={resident.resident_id}
                className={"character " + layout}
                tabIndex={layout === "hidden-character" ? -1 : undefined}
                aria-label={"View " + resident.name + " status"}
                aria-expanded={offset === 0 && expanded}
                onClick={(event) => {
                  if (swipeHandled.current && event.detail !== 0) return;
                  setViewed(resident.resident_id);
                  setExpanded(offset === 0 ? !expanded : true);
                }}
              >
                <img src={avatar(resident.resident_id)} alt="" />
                <span className="nameplate">{resident.name}</span>
              </button>
            );
          })}
        </div>
        <button
          className="carousel-arrow prev"
          onClick={() => step(-1)}
          disabled={residents.length < 2}
          aria-label="Previous resident"
        >
          <Icon name="chevron-left" />
        </button>
        <button
          className="carousel-arrow next"
          onClick={() => step(1)}
          disabled={residents.length < 2}
          aria-label="Next resident"
        >
          <Icon name="chevron-right" />
        </button>
        <div className="stage-bottom">
          <span className="identity" aria-live="polite">
            {own
              ? "You · " + selected.name
              : "Viewing " + selected.name + " · signed in as " + me.name}
          </span>
          <div className="dots">
            {residents.map((resident) => (
              <button
                key={resident.resident_id}
                aria-current={viewed === resident.resident_id}
                aria-label={"Browse " + resident.name}
                onClick={() => setViewed(resident.resident_id)}
              />
            ))}
          </div>
          {!own && (
            <button className="small" onClick={() => setViewed(me.resident_id)}>
              Return to my status
            </button>
          )}
        </div>
        {expanded && (
          <div className="panel-shell">
            <aside
              className="status-left"
              aria-label="Resident information"
              tabIndex={0}
            >
              <div className="panel-title">Resident info</div>
              <div className="panel-body">{summary || "Loading resident…"}</div>
            </aside>
            <aside
              className="status-right"
              aria-label="Current status"
              tabIndex={0}
            >
              <div className="panel-title">Current status</div>
              <div className="panel-body">{tasks || "Loading status…"}</div>
            </aside>
          </div>
        )}
      </section>
      <section
        className="mobile-sheet"
        aria-label="Resident status"
        onTouchStart={(event) => {
          touch.current = event.target.closest(".sheet-header,.sheet-handle")
            ? event.touches[0]
            : null;
        }}
        onTouchEnd={(event) => {
          if (!touch.current) return;
          const dy = event.changedTouches[0].clientY - touch.current.clientY;
          touch.current = null;
          if (Math.abs(dy) > 35) setExpanded(dy < 0);
        }}
        onTouchCancel={() => {
          touch.current = null;
        }}
      >
        <button
          className="sheet-handle"
          aria-label={expanded ? "Hide dashboard" : "Show dashboard"}
          aria-expanded={expanded}
          onClick={() => setExpanded(!expanded)}
        >
          <span aria-hidden="true" />
          <span className="sheet-handle-label">
            {expanded
              ? "Drag down to hide dashboard"
              : "Drag up to show dashboard"}
          </span>
        </button>
        <div className="sheet-header">
          <div className="sheet-person">
            <img src={avatar(viewed)} className="sheet-avatar" alt="" />
            <div>
              <h2>{selected.name}</h2>
              <small>
                {own ? "Your status" : "Viewing resident · read-only"}
              </small>
            </div>
          </div>
          <div className="sheet-actions">
            {!own && (
              <button
                className="small"
                onClick={() => setViewed(me.resident_id)}
              >
                My status
              </button>
            )}
            <button
              aria-expanded={expanded}
              onClick={() => setExpanded(!expanded)}
            >
              {expanded ? "Hide" : "Show"}
            </button>
          </div>
        </div>
        <div className="sheet-scroll" tabIndex={0}>
          {status ? (
            <>
              <div className="sheet-summary">
                <div>
                  <span>Responsibility</span>
                  <strong>{points(status.weekly.actual)} pts</strong>
                </div>
                <div>
                  <span>Completed</span>
                  <strong>{points(status.weekly.completed)} pts</strong>
                </div>
                <div>
                  <span>Chores done</span>
                  <strong>
                    {status.completed_count} / {status.count}
                  </strong>
                </div>
              </div>
              <div className="sheet-progress">
                <div>
                  <span>Weekly chore progress</span>
                  <strong>
                    {status.completed_count} / {status.count}
                  </strong>
                </div>
                <progress
                  max={Math.max(status.count, 1)}
                  value={status.completed_count}
                  aria-label="Weekly chore progress"
                />
              </div>
              <div className="sheet-summary sheet-today">
                <span>{mobileChore}</span>
                <a href="#assignments">View week</a>
              </div>
              {expanded && (
                <div className="sheet-details">
                  {summary}
                  <div className="rule" />
                  {tasks}
                </div>
              )}
            </>
          ) : (
            <p role="status">Loading resident status…</p>
          )}
        </div>
      </section>
    </main>
  );
}
