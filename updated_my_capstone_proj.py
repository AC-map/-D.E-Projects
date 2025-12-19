import os
import datetime as dt
import tkinter as tk
from tkinter import ttk, messagebox

import psycopg2
import psycopg2.extras
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt



# -----------------------------
# Modern Tkinter Styling
# -----------------------------

def apply_dashboard_theme(root):
    style = ttk.Style(root)

    # Use "clam" theme for better control of colors
    style.theme_use("clam")

    # Colors
    PRIMARY = "#007acc"
    PRIMARY_LIGHT = "#e6f2ff"
    BG_LIGHT = "#f5f7fa"
    TEXT_DARK = "#1f1f1f"

    # Root background
    root.configure(bg=BG_LIGHT)

    # Frame style
    style.configure("TLabelFrame",
                    background=BG_LIGHT,
                    foreground=TEXT_DARK,
                    borderwidth=2,
                    relief="groove",
                    padding=10)

    # Labels
    style.configure("TLabel",
                    background=BG_LIGHT,
                    foreground=TEXT_DARK,
                    font=("Segoe UI", 10))

    # Entry fields
    style.configure("TEntry",
                    padding=6,
                    font=("Segoe UI", 10))

    # Buttons
    style.configure("TButton",
                    background=PRIMARY,
                    foreground="white",
                    font=("Segoe UI", 10, "bold"),
                    padding=6)

    style.map("TButton",
              background=[("active", PRIMARY_LIGHT)],
              foreground=[("active", TEXT_DARK)])

    # Status bar
    style.configure("DashboardStatus.TLabel",
                    background=PRIMARY,
                    foreground="white",
                    font=("Segoe UI", 11, "bold"))


# -----------------------------
# Database settings (hardcoded)
# -----------------------------
PG_HOST = "localhost"
PG_PORT = 5432
PG_DB = "BpApp"
PG_USER = "postgres"
PG_PASSWORD = "olu8359"
DEFAULT_USER_ID = "demo_user"

# -----------------------------
# Database functions
# -----------------------------
def get_conn():
    return psycopg2.connect(
        host="localhost",
        port=5432,
        dbname="BpApp",
        user="postgres",
        password="olu8359",
    )

def init_db():
    ddl = """
    CREATE TABLE IF NOT EXISTS readings (
        id SERIAL PRIMARY KEY,
        user_id VARCHAR(64) NOT NULL,
        measured_at TIMESTAMP NOT NULL,
        systolic INTEGER NOT NULL CHECK (systolic BETWEEN 50 AND 300),
        diastolic INTEGER NOT NULL CHECK (diastolic BETWEEN 30 AND 200),
        pulse INTEGER CHECK (pulse BETWEEN 20 AND 240),
        notes TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_readings_user_time
    ON readings (user_id, measured_at);
    """
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(ddl)
        conn.commit()

def insert_reading(user_id, measured_at, systolic, diastolic, pulse=None, notes=None):
    sql = """
    INSERT INTO readings (user_id, measured_at, systolic, diastolic, pulse, notes)
    VALUES (%s, %s, %s, %s, %s, %s)
    RETURNING id;
    """
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (user_id, measured_at, systolic, diastolic, pulse, notes))
            new_id = cur.fetchone()[0]
        conn.commit()
    return new_id

def fetch_readings(user_id, start=None, end=None):
    base = "SELECT id, user_id, measured_at, systolic, diastolic, pulse, notes FROM readings WHERE user_id=%s"
    params = [user_id]
    if start:
        base += " AND measured_at >= %s"
        params.append(start)
    if end:
        base += " AND measured_at <= %s"
        params.append(end)
    base += " ORDER BY measured_at ASC"
    with get_conn() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
            cur.execute(base, params)
            return cur.fetchall()

# -----------------------------
# Analysis functions
# -----------------------------
def to_dataframe(rows):
    df = pd.DataFrame(rows, columns=["id","user_id","measured_at","systolic","diastolic","pulse","notes"])
    df["measured_at"] = pd.to_datetime(df["measured_at"])
    df = df.sort_values("measured_at").reset_index(drop=True)
    return df

def add_features(df, window=7):
    df = df.copy()
    df["sys_ma"] = df["systolic"].rolling(window, min_periods=1).mean()
    df["dia_ma"] = df["diastolic"].rolling(window, min_periods=1).mean()
    df["sys_std"] = df["systolic"].rolling(window, min_periods=2).std().fillna(0)
    df["dia_std"] = df["diastolic"].rolling(window, min_periods=2).std().fillna(0)
    df["sys_z"] = (df["systolic"] - df["sys_ma"]) / df["sys_std"].replace(0, np.nan)
    df["dia_z"] = (df["diastolic"] - df["dia_ma"]) / df["dia_std"].replace(0, np.nan)
    df["sys_z"] = df["sys_z"].fillna(0)
    df["dia_z"] = df["dia_z"].fillna(0)
    df["sys_anom"] = (df["sys_z"].abs() >= 2).astype(int)
    df["dia_anom"] = (df["dia_z"].abs() >= 2).astype(int)
    return df

def risk_trend_score(df):
    if df.empty:
        return 0.0
    df_feat = add_features(df)
    tail = df_feat.tail(14)

    var_component = (tail["sys_std"].mean() + tail["dia_std"].mean())
    var_norm = min(var_component / 10.0, 1.0)

    anom_rate = (tail["sys_anom"].sum() + tail["dia_anom"].sum()) / (2 * len(tail))
    anom_norm = min(anom_rate * 2.0, 1.0)

    if len(df_feat) >= 2:
        last = df_feat.iloc[-1]
        drift_sys = max(last["systolic"] - last["sys_ma"], 0)
        drift_dia = max(last["diastolic"] - last["dia_ma"], 0)
    else:
        drift_sys = drift_dia = 0
    drift_norm = min((drift_sys + drift_dia) / 40.0, 1.0)

    score = (0.4 * var_norm + 0.4 * anom_norm + 0.2 * drift_norm) * 100.0
    return round(float(score), 1)

# -----------------------------
# UI class
# -----------------------------

class BPApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Blood Pressure Monitor")
        self.geometry("1100x700")

        # Apply modern dashboard style
        apply_dashboard_theme(self)


        self._build_form()
        self._build_chart_area()
        self._build_status()

        self.refresh_data()

    def refresh_data(self):
        try:
            # Fetch readings from DB
            rows = fetch_readings(DEFAULT_USER_ID)

            if not rows:
                self.status.config(text="No readings found.")
                for a in self.ax:
                    a.clear()
                self.canvas.draw()
                return

            # Convert to DataFrame
            df = to_dataframe(rows)

            # Add features
            df_feat = add_features(df)

            # Clear existing plots
            for a in self.ax:
                a.clear()

            # Plot systolic & diastolic
            self.ax[0].plot(df_feat["measured_at"], df_feat["systolic"], marker="o")
            self.ax[0].set_title("Systolic")

            self.ax[1].plot(df_feat["measured_at"], df_feat["diastolic"], marker="o", color="orange")
            self.ax[1].set_title("Diastolic")

            # Plot pulse if exists
            if df["pulse"].notna().any():
                self.ax[2].plot(df["measured_at"], df["pulse"], marker="o", color="green")
            self.ax[2].set_title("Pulse")

            self.fig.tight_layout()
            self.canvas.draw()

            # Update status
            score = risk_trend_score(df)
            self.status.config(text=f"Risk Score: {score}")

        except Exception as e:
            self.status.config(text=f"Error refreshing: {e}")

    def _build_form(self):
        frm = ttk.LabelFrame(self, text="Add reading")
        frm.pack(fill="x", padx=10, pady=10)

        ttk.Label(frm, text="Date/Time (YYYY-MM-DD HH:MM):").grid(row=0, column=0, sticky="w")
        self.dt_entry = ttk.Entry(frm, width=25)
        self.dt_entry.insert(0, dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
        self.dt_entry.grid(row=0, column=1, padx=5)

        ttk.Label(frm, text="Systolic:").grid(row=1, column=0, sticky="w")
        self.sys_entry = ttk.Entry(frm, width=10)
        self.sys_entry.grid(row=1, column=1, padx=5, sticky="w")

        ttk.Label(frm, text="Diastolic:").grid(row=1, column=2, sticky="w")
        self.dia_entry = ttk.Entry(frm, width=10)
        self.dia_entry.grid(row=1, column=3, padx=5, sticky="w")

        ttk.Label(frm, text="Pulse (optional):").grid(row=1, column=4, sticky="w")
        self.pulse_entry = ttk.Entry(frm, width=10)
        self.pulse_entry.grid(row=1, column=5, padx=5, sticky="w")

        ttk.Label(frm, text="Notes:").grid(row=2, column=0, sticky="w")
        self.notes_entry = ttk.Entry(frm, width=70)
        self.notes_entry.grid(row=2, column=1, columnspan=5, padx=5, sticky="we")

        add_btn = ttk.Button(frm, text="Save reading", command=self.save_reading)
        add_btn.grid(row=3, column=0, pady=5, sticky="w")

        refresh_btn = ttk.Button(frm, text="Refresh", command=self.refresh_data)
        refresh_btn.grid(row=3, column=1, pady=5, sticky="w")

    def _build_chart_area(self):
        frm = ttk.LabelFrame(self, text="Charts")
        frm.pack(fill="both", expand=True, padx=10, pady=10)
        self.fig, self.ax = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frm)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def _build_status(self):
        self.status = ttk.Label(self,
                        text="Ready",
                        style="DashboardStatus.TLabel",
                        anchor="center")
        self.status.pack(fill="x", padx=10, pady=(0, 10))

        # self.status = ttk.Label(self, text="Ready", background="#007acc", foreground="white", anchor="center", font=("Segoe UI", 10, "bold"))
        # self.status.pack(fill="x", padx=10, pady=(0,10))

   
    def save_reading(self):
        try:
            # Parse date/time
            dt_str = self.dt_entry.get().strip()
            measured_at = dt.datetime.strptime(dt_str, "%Y-%m-%d %H:%M")

            # Required fields
            systolic = int(self.sys_entry.get().strip())
            diastolic = int(self.dia_entry.get().strip())

            # Range validation
            if not (50 <= systolic <= 300):
                raise ValueError("Systolic must be between 50 and 300 mmHg.")
            if not (30 <= diastolic <= 200):
                raise ValueError("Diastolic must be between 30 and 200 mmHg.")

            # Optional pulse
            pulse_text = self.pulse_entry.get().strip()
            pulse = int(pulse_text) if pulse_text else None
            if pulse is not None and not (20 <= pulse <= 240):
                raise ValueError("Pulse must be between 20 and 240 bpm.")

            # Notes
            notes = self.notes_entry.get().strip() or None

            # Save to database
            insert_reading(DEFAULT_USER_ID, measured_at, systolic, diastolic, pulse, notes)

            # Success message
            messagebox.showinfo("Saved", "Reading saved successfully.")

            # Refresh charts and status
            self.refresh_data()

            # Clear input fields (keep date/time for convenience)
            self.sys_entry.delete(0, tk.END)
            self.dia_entry.delete(0, tk.END)
            self.pulse_entry.delete(0, tk.END)
            self.notes_entry.delete(0, tk.END)

        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
        except Exception as e:
            messagebox.showerror("Database Error", f"Could not save reading: {e}")
def main():
    init_db()
    app = BPApp()
    app.mainloop()

if __name__ == "__main__":
    main()