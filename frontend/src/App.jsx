import { useEffect, useState } from "react";

import { fetchDashboard, fetchProfiles } from "./api.js";

export function App() {
  const [profiles, setProfiles] = useState([]);
  const [selectedProfile, setSelectedProfile] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [status, setStatus] = useState("loading-profiles");
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;

    fetchProfiles()
      .then((payload) => {
        if (ignore) {
          return;
        }
        setProfiles(payload.users || []);
        setStatus("no-profile-selected");
      })
      .catch(() => {
        if (ignore) {
          return;
        }
        setError("Profiles are unavailable.");
        setStatus("error");
      });

    return () => {
      ignore = true;
    };
  }, []);

  async function selectProfile(profile) {
    setSelectedProfile(profile);
    setDashboard(null);
    setError("");
    setStatus("loading-garmin");

    try {
      const payload = await fetchDashboard(profile.userId);
      setDashboard(payload);
      setStatus("data-loaded");
    } catch (_error) {
      setError("Garmin data is unavailable.");
      setStatus("garmin-data-unavailable");
    }
  }

  function returnToProfiles() {
    setSelectedProfile(null);
    setDashboard(null);
    setError("");
    setStatus("no-profile-selected");
  }

  if (status === "loading-profiles") {
    return <StatusScreen title="Loading profiles" />;
  }

  if (!selectedProfile) {
    return <ProfilePicker profiles={profiles} error={error} onSelect={selectProfile} />;
  }

  return (
    <Dashboard
      profile={selectedProfile}
      dashboard={dashboard}
      status={status}
      error={error}
      onBack={returnToProfiles}
    />
  );
}

function ProfilePicker({ profiles, error, onSelect }) {
  return (
    <main className="profile-screen" data-testid="profile-picker">
      <section className="profile-shell" aria-labelledby="profile-heading">
        <p className="app-mark">Gaston 10K</p>
        <h1 id="profile-heading">Who's training?</h1>
        {error ? <p className="status-text">{error}</p> : null}
        <div className="profile-grid">
          {profiles.map((profile) => (
            <button
              className="profile-tile"
              key={profile.userId}
              type="button"
              onClick={() => onSelect(profile)}
              style={{ "--profile-color": profile.profileColor }}
            >
              <span className="avatar">{profile.avatarInitials}</span>
              <span className="profile-name">{profile.displayName}</span>
            </button>
          ))}
        </div>
      </section>
    </main>
  );
}

function Dashboard({ profile, dashboard, status, error, onBack }) {
  const isLoading = status === "loading-garmin";
  const isError = status === "garmin-data-unavailable";
  const stats = dashboard ? dashboard.stats : null;
  const recommendation = dashboard ? dashboard.recommendation : null;
  const history = dashboard ? dashboard.trainingHistory : null;

  return (
    <main className="dashboard-screen">
      <header className="dashboard-header">
        <div>
          <p className="app-mark">Gaston 10K</p>
          <h1>{profile.displayName}</h1>
        </div>
        <button className="switch-button" type="button" onClick={onBack}>
          Switch profile
        </button>
      </header>

      {isLoading ? <StatusScreen title="Loading Garmin data" embedded /> : null}
      {isError ? <StatusScreen title={error || "Garmin data is unavailable"} embedded /> : null}

      {dashboard ? (
        <section className="dashboard-grid" aria-label="Training dashboard">
          <article className="recommendation-panel">
            <span className="panel-label">Recommendation</span>
            <strong>{recommendation.text}</strong>
            <span className="velocity">
              {formatVelocity(recommendation.targetVelocityKmh)}
            </span>
            <p>{recommendation.reason}</p>
          </article>

          <section className="stats-table" aria-label="Current Garmin stats">
            <StatRow label="Heart rate" value={stats.heartRateBpm ? stats.heartRateBpm + " bpm" : "Not available"} />
            <StatRow label="Zone" value={stats.heartRateZone || "Not available"} />
            <StatRow label="Steps" value={stats.steps ? stats.steps.toLocaleString() : "Not available"} />
            <StatRow label="Recent distance" value={history.totalDistanceKm + " km"} />
          </section>

          <section className="video-placeholder" aria-label="Training video placeholder">
            <span>Training videos coming soon</span>
          </section>

          <footer className="timestamp">
            Updated {formatTimestamp(dashboard.updatedAt)}
          </footer>
        </section>
      ) : null}
    </main>
  );
}

function StatRow({ label, value }) {
  return (
    <div className="stat-row">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function StatusScreen({ title, embedded = false }) {
  const Tag = embedded ? "section" : "main";
  return (
    <Tag className={embedded ? "embedded-status" : "status-screen"}>
      <h1>{title}</h1>
    </Tag>
  );
}

function formatVelocity(value) {
  if (value === null || value === undefined) {
    return "No target velocity";
  }
  return `${Number(value).toLocaleString(undefined, { maximumFractionDigits: 1 })} km/h`;
}

function formatTimestamp(timestamp) {
  if (!timestamp) {
    return "just now";
  }

  return new Intl.DateTimeFormat(undefined, {
    hour: "2-digit",
    minute: "2-digit",
    day: "2-digit",
    month: "short"
  }).format(new Date(timestamp));
}
