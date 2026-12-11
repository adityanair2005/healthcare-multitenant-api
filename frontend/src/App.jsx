
import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity, CalendarDays, Users, Stethoscope, LayoutDashboard, UserRound,
  LogOut, Search, Plus, RefreshCw, Menu, X, Building2, ShieldCheck,
  Clock3, HeartPulse, ChevronRight, AlertCircle, CheckCircle2
} from "lucide-react";

const API = "";
const tokenStore = "careflow_access_token";

async function request(path, token, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (options.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const response = await fetch(`${API}${path}`, { ...options, headers });
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const message =
      data?.error?.message ||
      data?.detail ||
      `Request failed (${response.status})`;

    throw new Error(
      typeof message === "string"
        ? message
        : "Please check the submitted information."
    );
  }

  return data;
}

function unwrap(data) {
  if (Array.isArray(data)) return data;

  const rows = data?.items || data?.data || data?.results;

  if (Array.isArray(rows)) return rows;

  if (
    data &&
    typeof data === "object" &&
    ("id" in data || "name" in data)
  ) {
    return [data];
  }

  return [];
}

function prettyDate(value) {
  if (!value) return "—";
  const d = new Date(value);

  return Number.isNaN(d.getTime())
    ? String(value)
    : d.toLocaleString([], {
        dateStyle: "medium",
        timeStyle: "short"
      });
}

function initials(value = "") {
  return (
    value
      .split(" ")
      .filter(Boolean)
      .slice(0, 2)
      .map(x => x[0])
      .join("")
      .toUpperCase() || "—"
  );
}

function Login({ onLogin }) {
  const [email, setEmail] = useState("admin.a@healthcare.com");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError("");

    try {
      const body = new URLSearchParams({
        username: email,
        password
      });

      const res = await fetch("/auth/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded"
        },
        body
      });

      const data = await res.json().catch(() => ({}));

      if (!res.ok) {
        throw new Error(
          data?.detail || "Login failed. Check your credentials."
        );
      }

      onLogin(data.access_token);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="login-wrap">
      <section className="login-card">
        <div className="brand-mark">
          <HeartPulse size={25} />
        </div>

        <div className="eyebrow">HEALTHCARE MANAGEMENT</div>
        <h1>Welcome back</h1>
        <p className="muted">Sign in to manage your clinic branch.</p>

        <form onSubmit={submit} className="login-form">
          <label>Email address</label>
          <input
            type="email"
            value={email}
            onChange={e => setEmail(e.target.value)}
            required
            placeholder="you@clinic.com"
          />

          <label>Password</label>
          <input
            type="password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            required
            placeholder="Enter your password"
          />

          {error && (
            <div className="alert error">
              <AlertCircle size={16} />
              {error}
            </div>
          )}

          <button className="primary full" disabled={busy}>
            {busy ? "Signing in…" : "Sign in"}
            <ChevronRight size={17} />
          </button>
        </form>

        <div className="login-foot">
          <ShieldCheck size={15} />
          Secured with JWT authentication
        </div>
      </section>

      <div className="login-side">
        <div className="side-orb orb-one" />
        <div className="side-orb orb-two" />

        <div className="side-content">
          <span className="side-kicker">ONE PLATFORM. BETTER CARE.</span>
          <h2>Healthcare operations, made simpler.</h2>
          <p>
            View branch activity, coordinate appointments and keep
            patient information organized in one place.
          </p>

          <div className="side-stat">
            <div>
              <Activity />
              <b>Branch-aware</b>
              <small>Tenant-isolated access</small>
            </div>
            <div>
              <ShieldCheck />
              <b>Protected</b>
              <small>Role-based permissions</small>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}

function App() {
  const [token, setToken] = useState(
    () => sessionStorage.getItem(tokenStore) || ""
  );
  const [page, setPage] = useState("Overview");
  const [data, setData] = useState({
    patients: [],
    doctors: [],
    appointments: [],
    branches: []
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [showAdd, setShowAdd] = useState(false);
  const [mobileNav, setMobileNav] = useState(false);
  const [toast, setToast] = useState("");

  const logout = () => {
    sessionStorage.removeItem(tokenStore);
    setToken("");
    setData({
      patients: [],
      doctors: [],
      appointments: [],
      branches: []
    });
  };

  const login = value => {
    sessionStorage.setItem(tokenStore, value);
    setToken(value);
  };

  const load = useCallback(async () => {
    if (!token) return;

    setLoading(true);
    setError("");

    const paths = [
      ["/patients/?page=1&page_size=100", "patients"],
      ["/doctors/?page=1&page_size=100", "doctors"],
      ["/appointments/?page=1&page_size=100", "appointments"],
      ["/branches/", "branches"]
    ];

    const results = await Promise.allSettled(
      paths.map(([path]) => request(path, token))
    );

    const next = {};

    results.forEach((result, i) => {
      const key = paths[i][1];

      if (result.status === "fulfilled") {
        next[key] = unwrap(result.value);
      } else {
        next[key] = [];
        if (i === 0) setError(result.reason.message);
      }
    });

    setData(prev => ({ ...prev, ...next }));
    setLoading(false);
  }, [token]);

  useEffect(() => {
    load();
  }, [load]);

  useEffect(() => {
    if (!toast) return;

    const id = setTimeout(() => setToast(""), 2800);
    return () => clearTimeout(id);
  }, [toast]);

  const branch = data.branches[0];

  const nav = [
    { name: "Overview", icon: LayoutDashboard },
    { name: "Patients", icon: Users },
    { name: "Doctors", icon: Stethoscope },
    { name: "Appointments", icon: CalendarDays },
    { name: "Branch", icon: Building2 }
  ];

  const filtered = useMemo(() => {
    const key = page.toLowerCase();
    const rows = data[key] || [];
    const q = query.trim().toLowerCase();

    if (!q) return rows;

    return rows.filter(row =>
      Object.values(row).some(v =>
        String(v ?? "").toLowerCase().includes(q)
      )
    );
  }, [data, page, query]);

  async function addPatient(form) {
    try {
      await request("/patients/", token, {
        method: "POST",
        body: JSON.stringify({
          name: form.name,
          age: Number(form.age),
          gender: form.gender,
          phone: form.phone
        })
      });

      setShowAdd(false);
      setToast("Patient registered successfully.");
      await load();
    } catch (err) {
      setToast(err.message);
    }
  }

  if (!token) return <Login onLogin={login} />;

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileNav ? "open" : ""}`}>
        <div className="side-brand">
          <div className="brand-mark small">
            <HeartPulse size={20} />
          </div>

          <div>
            <b>CareFlow</b>
            <small>CLINIC PORTAL</small>
          </div>

          <button
            className="icon-btn mobile-close"
            onClick={() => setMobileNav(false)}
          >
            <X />
          </button>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav>
          {nav.map(item => (
            <button
              key={item.name}
              className={`nav-item ${
                page === item.name ? "active" : ""
              }`}
              onClick={() => {
                setPage(item.name);
                setQuery("");
                setMobileNav(false);
              }}
            >
              <item.icon size={18} />
              {item.name}
              {page === item.name && <span className="nav-dot" />}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="secure-note">
            <ShieldCheck size={17} />
            <span>
              <b>Secure workspace</b>
              <small>Branch-scoped access</small>
            </span>
          </div>

          <button className="nav-item logout" onClick={logout}>
            <LogOut size={18} />
            Sign out
          </button>
        </div>
      </aside>

      {mobileNav && (
        <div
          className="scrim"
          onClick={() => setMobileNav(false)}
        />
      )}

      <main className="main-area">
        <header className="topbar">
          <div className="top-left">
            <button
              className="icon-btn mobile-menu"
              onClick={() => setMobileNav(true)}
            >
              <Menu />
            </button>

            <div>
              <div className="crumb">
                Workspace <span>/</span> {page}
              </div>
              <h1>{page}</h1>
            </div>
          </div>

          <div className="top-actions">
            <div className="branch-chip">
              <span className="online-dot" />
              {branch?.name || "Your branch"}
            </div>

            <button
              className="icon-btn"
              title="Refresh data"
              onClick={load}
            >
              <RefreshCw
                size={18}
                className={loading ? "spin" : ""}
              />
            </button>

            <div className="avatar">
              {initials(branch?.name || "Clinic Admin")}
            </div>
          </div>
        </header>

        <div className="content">
          {error && (
            <div className="alert error">
              <AlertCircle size={17} />
              {error}
              <button onClick={load}>Retry</button>
            </div>
          )}

          {page === "Overview" && (
            <Overview
              data={data}
              branch={branch}
              loading={loading}
              setPage={setPage}
            />
          )}

          {page === "Patients" && (
            <DataSection
              title="Patient directory"
              subtitle="Manage patient records for your branch."
              rows={filtered}
              type="patients"
              query={query}
              setQuery={setQuery}
              onAdd={() => setShowAdd(true)}
              loading={loading}
            />
          )}

          {page === "Doctors" && (
            <DataSection
              title="Medical team"
              subtitle="Doctors registered under your branch."
              rows={filtered}
              type="doctors"
              query={query}
              setQuery={setQuery}
              loading={loading}
            />
          )}

          {page === "Appointments" && (
            <DataSection
              title="Appointment schedule"
              subtitle="Review appointments assigned to your branch."
              rows={filtered}
              type="appointments"
              query={query}
              setQuery={setQuery}
              loading={loading}
            />
          )}

          {page === "Branch" && (
            <BranchPanel branch={branch} data={data} />
          )}
        </div>

        <footer className="footer">
          <span>CareFlow Healthcare Management</span>
          <span>
            <span className="online-dot" />
            API connection · localhost:8010
          </span>
        </footer>
      </main>

      {showAdd && (
        <PatientModal
          onClose={() => setShowAdd(false)}
          onSubmit={addPatient}
        />
      )}

      {toast && (
        <div className="toast">
          <CheckCircle2 size={17} />
          {toast}
        </div>
      )}
    </div>
  );
}

function Overview({ data, branch, loading, setPage }) {
  const cards = [
    {
      label: "Total patients",
      value: data.patients.length,
      icon: Users,
      tone: "blue",
      link: "Patients"
    },
    {
      label: "Doctors",
      value: data.doctors.length,
      icon: Stethoscope,
      tone: "purple",
      link: "Doctors"
    },
    {
      label: "Appointments",
      value: data.appointments.length,
      icon: CalendarDays,
      tone: "green",
      link: "Appointments"
    },
    {
      label: "Clinic branches",
      value: data.branches.length,
      icon: Building2,
      tone: "orange",
      link: "Branch"
    }
  ];

  const recent = [...data.appointments]
    .sort(
      (a, b) =>
        new Date(b.appointment_date) -
        new Date(a.appointment_date)
    )
    .slice(0, 5);

  return (
    <>
      <div className="welcome-row">
        <div>
          <div className="eyebrow">CLINIC OVERVIEW</div>
          <h2>
            Good day, Admin <span>✦</span>
          </h2>
          <p>
            Here’s what’s happening at{" "}
            {branch?.name || "your branch"} today.
          </p>
        </div>

        <div className="date-pill">
          <CalendarDays size={16} />
          {new Date().toLocaleDateString([], {
            weekday: "short",
            month: "short",
            day: "numeric",
            year: "numeric"
          })}
        </div>
      </div>

      <div className="stats-grid">
        {cards.map(c => (
          <button
            className="stat-card"
            key={c.label}
            onClick={() => setPage(c.link)}
          >
            <div className="stat-top">
              <span>{c.label}</span>
              <span className={`stat-icon ${c.tone}`}>
                <c.icon size={19} />
              </span>
            </div>

            <div className="stat-value">
              {loading ? "—" : c.value}
            </div>

            <div className="stat-bottom">
              View details <ChevronRight size={14} />
            </div>
          </button>
        ))}
      </div>

      <div className="dashboard-grid">
        <section className="panel recent-panel">
          <div className="panel-head">
            <div>
              <h3>Recent appointments</h3>
              <p>Latest appointments in your branch</p>
            </div>

            <button
              className="text-button"
              onClick={() => setPage("Appointments")}
            >
              View all <ChevronRight size={15} />
            </button>
          </div>

          {recent.length ? (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Patient ID</th>
                    <th>Doctor ID</th>
                    <th>Date & time</th>
                    <th>Status</th>
                  </tr>
                </thead>

                <tbody>
                  {recent.map((a, i) => (
                    <tr key={a.id ?? i}>
                      <td className="strong">
                        #{a.patient_id ?? "—"}
                      </td>
                      <td>Dr. #{a.doctor_id ?? "—"}</td>
                      <td>{prettyDate(a.appointment_date)}</td>
                      <td>
                        <span
                          className={`status ${String(
                            a.status || "scheduled"
                          ).toLowerCase()}`}
                        >
                          {a.status || "scheduled"}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <Empty message="No appointments available yet." />
          )}
        </section>

        <section className="panel branch-panel">
          <div className="panel-head">
            <div>
              <h3>Branch information</h3>
              <p>Your active clinic location</p>
            </div>
            <Building2 size={19} className="muted-icon" />
          </div>

          <div className="branch-illustration">
            <div className="building-icon">
              <Building2 size={30} />
            </div>
            <div>
              <b>{branch?.name || "Branch details"}</b>
              <span>{branch?.city || "Healthcare network"}</span>
            </div>
          </div>

          <div className="detail-line">
            <span>Address</span>
            <b>{branch?.address || "Not available"}</b>
          </div>

          <div className="detail-line">
            <span>Branch ID</span>
            <b>#{branch?.id ?? "—"}</b>
          </div>

          <div className="isolation-note">
            <ShieldCheck size={17} />
            <span>
              Data is restricted to your authenticated branch.
            </span>
          </div>
        </section>
      </div>

      <div className="quick-row">
        <div>
          <h3>Quick actions</h3>
          <p>Common tasks for your clinic</p>
        </div>

        <button
          className="quick-action"
          onClick={() => setPage("Patients")}
        >
          <Users />
          <span>
            <b>Patient directory</b>
            <small>Review patient records</small>
          </span>
          <ChevronRight />
        </button>

        <button
          className="quick-action"
          onClick={() => setPage("Appointments")}
        >
          <CalendarDays />
          <span>
            <b>Appointments</b>
            <small>Check the schedule</small>
          </span>
          <ChevronRight />
        </button>
      </div>
    </>
  );
}

function DataSection({
  title,
  subtitle,
  rows,
  type,
  query,
  setQuery,
  onAdd,
  loading
}) {
  const columns =
    type === "patients"
      ? [
          ["id", "Patient ID"],
          ["name", "Patient name"],
          ["age", "Age"],
          ["gender", "Gender"],
          ["phone", "Phone"]
        ]
      : type === "doctors"
      ? [
          ["id", "Doctor ID"],
          ["name", "Doctor name"],
          ["specialization", "Specialization"],
          ["phone", "Phone"]
        ]
      : [
          ["id", "Appointment ID"],
          ["patient_id", "Patient ID"],
          ["doctor_id", "Doctor ID"],
          ["appointment_date", "Date & time"],
          ["status", "Status"]
        ];

  return (
    <section className="panel data-panel">
      <div className="section-heading">
        <div>
          <div className="eyebrow">MANAGEMENT</div>
          <h2>{title}</h2>
          <p>{subtitle}</p>
        </div>

        {onAdd && (
          <button className="primary" onClick={onAdd}>
            <Plus size={17} />
            Add patient
          </button>
        )}
      </div>

      <div className="toolbar">
        <div className="searchbox">
          <Search size={17} />
          <input
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder={`Search ${type}…`}
          />
        </div>

        <div className="record-count">{rows.length} records</div>
      </div>

      {loading ? (
        <Empty message="Loading records…" />
      ) : rows.length ? (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                {columns.map(c => (
                  <th key={c[0]}>{c[1]}</th>
                ))}
              </tr>
            </thead>

            <tbody>
              {rows.map((row, i) => (
                <tr key={row.id ?? i}>
                  {columns.map(c => (
                    <td key={c[0]}>
                      {c[0] === "name" ? (
                        <span className="person-cell">
                          <span className="mini-avatar">
                            {initials(row[c[0]])}
                          </span>
                          <b>{row[c[0]] ?? "—"}</b>
                        </span>
                      ) : c[0] === "appointment_date" ? (
                        prettyDate(row[c[0]])
                      ) : c[0] === "status" ? (
                        <span
                          className={`status ${String(
                            row[c[0]] || "scheduled"
                          ).toLowerCase()}`}
                        >
                          {row[c[0]] || "scheduled"}
                        </span>
                      ) : (
                        row[c[0]] ?? "—"
                      )}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <Empty message={`No ${type} records found.`} />
      )}
    </section>
  );
}

function BranchPanel({ branch, data }) {
  return (
    <section className="panel branch-page">
      <div className="eyebrow">CLINIC NETWORK</div>
      <h2>Branch information</h2>
      <p className="muted">
        Details of the branch associated with your account.
      </p>

      <div className="branch-hero">
        <div className="building-icon large">
          <Building2 size={34} />
        </div>

        <div>
          <span className="eyebrow">ACTIVE BRANCH</span>
          <h3>{branch?.name || "Branch not available"}</h3>
          <p>{branch?.city || "—"}</p>
        </div>

        <span className="active-tag">
          <span className="online-dot" />
          Active
        </span>
      </div>

      <div className="branch-details">
        <div>
          <small>Branch ID</small>
          <b>{branch?.id ?? "—"}</b>
        </div>
        <div>
          <small>City</small>
          <b>{branch?.city ?? "—"}</b>
        </div>
        <div className="wide">
          <small>Address</small>
          <b>{branch?.address ?? "—"}</b>
        </div>
        <div>
          <small>Patients loaded</small>
          <b>{data.patients.length}</b>
        </div>
        <div>
          <small>Doctors loaded</small>
          <b>{data.doctors.length}</b>
        </div>
      </div>

      <div className="isolation-note">
        <ShieldCheck size={18} />
        <span>
          Tenant isolation is enforced by the backend. This dashboard
          only displays records accessible to your authenticated branch.
        </span>
      </div>
    </section>
  );
}

function Empty({ message }) {
  return (
    <div className="empty">
      <div className="empty-icon">
        <Clock3 size={20} />
      </div>
      <span>{message}</span>
    </div>
  );
}

function PatientModal({ onClose, onSubmit }) {
  const [form, setForm] = useState({
    name: "",
    age: "",
    gender: "",
    phone: ""
  });

  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    await onSubmit(form);
    setBusy(false);
  }

  return (
    <div
      className="modal-backdrop"
      onMouseDown={e => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <form className="modal" onSubmit={submit}>
        <div className="modal-head">
          <div>
            <div className="eyebrow">PATIENT RECORD</div>
            <h3>Register a patient</h3>
          </div>

          <button
            type="button"
            className="icon-btn"
            onClick={onClose}
          >
            <X />
          </button>
        </div>

        <label>Full name</label>
        <input
          value={form.name}
          onChange={e =>
            setForm({ ...form, name: e.target.value })
          }
          required
          maxLength="150"
          placeholder="Patient full name"
        />

        <div className="form-row">
          <div>
            <label>Age</label>
            <input
              type="number"
              min="0"
              max="120"
              value={form.age}
              onChange={e =>
                setForm({ ...form, age: e.target.value })
              }
              required
              placeholder="Age"
            />
          </div>

          <div>
            <label>Gender</label>
            <select
              value={form.gender}
              onChange={e =>
                setForm({ ...form, gender: e.target.value })
              }
              required
            >
              <option value="">Select</option>
              <option>Male</option>
              <option>Female</option>
              <option>Other</option>
            </select>
          </div>
        </div>

        <label>Phone number</label>
        <input
          value={form.phone}
          onChange={e =>
            setForm({ ...form, phone: e.target.value })
          }
          required
          maxLength="20"
          placeholder="Phone number"
        />

        <div className="modal-actions">
          <button
            type="button"
            className="secondary"
            onClick={onClose}
          >
            Cancel
          </button>

          <button className="primary" disabled={busy}>
            {busy ? "Saving…" : "Register patient"}
          </button>
        </div>
      </form>
    </div>
  );
}

export default App;
