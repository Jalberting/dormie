import { useState } from "react";
import { Badge, days, Form, Icon, Modal, Page, points } from "./ui";

const choreIcons = ["cleaning", "dishes", "bathroom", "laundry"];

function Rating({ chore, write }) {
  const [saved, setSaved] = useState(false);
  return (
    <article className="card">
      <div className="row">
        <span className="task-icon">
          <Icon name={choreIcons[(chore.chore_id - 1) % 4]} />
        </span>
        <Badge status={chore.frequency === "daily" ? "Daily" : "Weekly · " + ((chore.weekdays || []).length ? chore.weekdays.map((day) => days[day - 1].slice(0, 3)).join(", ") : "Choose days")} />
      </div>
      <h2>{chore.name}</h2>
      <p className="muted">{chore.description}</p>
      <p>
        Collective intensity{" "}
        <strong>
          {chore.mean == null ? "Unrated" : points(chore.mean) + " pts"}
        </strong>{" "}
        · {chore.rating_count} ratings
      </p>
      <p>Your rating: {chore.my_rating ?? "Unrated"}</p>
      <Form
        label="Save rating"
        onSave={async (data) => {
          await write("/chores/" + chore.chore_id + "/rating", "PUT", {
            intensity_rating: Number(data.get("rating")),
          });
          setSaved(true);
        }}
      >
        <fieldset className="rating-fieldset" onChange={() => setSaved(false)}>
          <legend>Your perceived intensity</legend>
          <div className="rating-options">
            {[1, 2, 3, 4, 5].map((value) => (
              <label key={value}>
                <input
                  type="radio"
                  name="rating"
                  value={value}
                  defaultChecked={chore.my_rating === value}
                  required
                />
                <span>{value}</span>
              </label>
            ))}
          </div>
          <div className="row">
            <small className="rating-hint">1 · Very light</small>
            <small className="rating-hint">5 · Very demanding</small>
          </div>
        </fieldset>
        {saved && <p role="status">Rating saved.</p>}
      </Form>
    </article>
  );
}

export function Chores({ data, write, onboarding, finish }) {
  const [editing, setEditing] = useState(null);
  const active = data.filter((chore) => chore.is_active);

  return (
    <Page
      title={onboarding ? "Rate chores" : "Chores & ratings"}
      description="Rate how demanding each chore feels. Saved ratings affect future assignments."
      extra={
        <button className="primary" onClick={() => setEditing({})}>
          Add chore
        </button>
      }
    >
      {active.length ? (
        <div className="grid">
          {active.map((chore) => (
            <section key={chore.chore_id}>
              <Rating chore={chore} write={write} />
              <button
                className="small"
                onClick={() => setEditing(chore)}
                aria-label={"Edit " + chore.name}
              >
                Edit chore
              </button>
              <button className="small danger" onClick={async () => {
                if (!window.confirm(`Delete ${chore.name}? Chores with assignment history will be retired instead so past records remain intact.`)) return;
                const result = await write("/chores/" + chore.chore_id, "DELETE", {});
                if (result.retired) window.alert("This chore has assignment history, so it was retired from future schedules and kept in the records.");
              }}>Delete chore</button>
            </section>
          ))}
        </div>
      ) : (
        <p className="empty">No active chores to rate.</p>
      )}
      {onboarding && (
        <div className="actions setup-actions">
          <button className="primary" onClick={finish}>
            Finish setup
          </button>
        </div>
      )}
      {editing && (
        <Modal
          title={editing.chore_id ? "Edit shared chore" : "Add a shared chore"}
          onClose={() => setEditing(null)}
        >
          <Form
            label="Save chore"
            onSave={async (fields) => {
              const id = editing.chore_id;
              const frequency = fields.get("frequency");
              const selectedDays = frequency === "daily" ? days.map((_, index) => index + 1) : fields.getAll("weekdays").map(Number);
              if (!selectedDays.length) throw new Error("Choose at least one weekday.");
              const body = {
                name: fields.get("name"),
                description: fields.get("description"),
                frequency,
                weekdays: selectedDays,
                is_active: fields.has("active"),
              };
              if (
                editing.is_active &&
                !body.is_active &&
                !window.confirm("Retire this chore from future generation?")
              )
                return;
              await write(
                id ? "/chores/" + id : "/chores",
                id ? "PUT" : "POST",
                body,
              );
              setEditing(null);
            }}
          >
            <label>
              Chore name
              <input
                name="name"
                defaultValue={editing.name}
                maxLength={100}
                required
              />
            </label>
            <label>
              Description
              <textarea
                name="description"
                maxLength={2000}
                defaultValue={editing.description}
              />
            </label>
            <label>Frequency
              <select name="frequency" defaultValue={editing.frequency || "weekly"} onChange={(event) => { const isDaily = event.currentTarget.value === "daily"; event.currentTarget.form.querySelector(".schedule-weekdays").hidden = isDaily; }}>
                <option value="daily">Daily</option><option value="weekly">Weekly</option>
              </select>
            </label>
            <fieldset className="schedule-weekdays" hidden={editing.frequency === "daily"}>
              <legend>Weekly completion window</legend>
              <div className="schedule-weekday-list">{days.map((day, index) => <label className="day-toggle" key={day}>
                <span>{day}</span><input type="checkbox" name="weekdays" value={index + 1} defaultChecked={(editing.weekdays || []).includes(index + 1)} />
              </label>)}</div>
              <small>Daily chores repeat every day. Weekly chores are due by the last selected day.</small>
            </fieldset>
            <label className="day-toggle">
              Active in future generation
              <input
                type="checkbox"
                name="active"
                defaultChecked={editing.is_active ?? true}
              />
            </label>
          </Form>
        </Modal>
      )}
    </Page>
  );
}

