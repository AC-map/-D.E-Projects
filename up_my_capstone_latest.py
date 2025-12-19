import os
import datetime as dt
import threading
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
import matplotlib.dates as mdates

# -----------------------------
# Modern Tkinter Styling (unchanged)
# -----------------------------
def apply_dashboard_theme(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except:
        pass

    PRIMARY = "#007acc"
    PRIMARY_LIGHT = "#e6f2ff"
    BG_LIGHT = "#f5f7fa"
    TEXT_DARK = "#1f1f1f"
    root.configure(bg=BG_LIGHT)
    style.configure("TLabelFrame", background=BG_LIGHT, foreground=TEXT_DARK, borderwidth=2, relief="groove", padding=10)
    style.configure("TLabel", background=BG_LIGHT, foreground=TEXT_DARK, font=("Segoe UI", 10))
    style.configure("TEntry", padding=6, font=("Segoe UI", 10))
    style.configure("TButton", background=PRIMARY, foreground="white", font=("Segoe UI", 10, "bold"), padding=6)
    style.map("TButton", background=[("active", PRIMARY_LIGHT)], foreground=[("active", TEXT_DARK)])
    style.configure("DashboardStatus.TLabel", background=PRIMARY, foreground="white", font=("Segoe UI", 11, "bold"))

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
# Database helpers (unchanged functions)
# -----------------------------
def get_conn():
    return psycopg2.connect(
        host=PG_HOST,
        port=PG_PORT,
        dbname=PG_DB,
        user=PG_USER,
        password=PG_PASSWORD,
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

# -----------------------------
# Analysis functions (unchanged)
# -----------------------------
def to_dataframe(rows):
    df = pd.DataFrame(rows, columns=["id","user_id","measured_at","systolic","diastolic","pulse","notes"])
    df["measured_at"] = pd.to_datetime(df["measured_at"])
    df = df.sort_values("measured_at").reset_index(drop=True)
    return df

def add_features(df, window=7):
    # keep same behavior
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
# UI class (optimized)
# -----------------------------
class BPApp(tk.Tk):
    # maximum number of rows to keep for plotting/analysis (tunable)
    MAX_ROWS = 500

    def __init__(self):
        super().__init__()
        self.title("Blood Pressure Monitor (Optimized)")
        self.geometry("1100x700")

        # Apply theme safely AFTER root exists
        apply_dashboard_theme(self)

        # Create and keep a persistent DB connection
        # NOTE: if your DB may disconnect you can add reconnect logic
        self.conn = get_conn()
        self.conn.autocommit = False  # we'll commit manually where needed

        # UI build
        self._build_form()
        self._build_chart_area()
        self._build_status()

        # Prepare empty line objects for very fast updates
        self._init_plot_lines()

        # fetch data once in background
        self.refresh_data()

        # ensure connection closed on exit
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------------------
    # Non-blocking DB fetch
    # ---------------------
    def refresh_data(self):
        """Fetch rows in a background thread and update UI when ready."""
        threading.Thread(target=self._bg_fetch_rows, daemon=True).start()

    def _bg_fetch_rows(self):
        """Background thread: fetch rows then schedule UI update."""
        try:
            with self.conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
                # limit to last MAX_ROWS for speed
                sql = """
                    SELECT id, user_id, measured_at, systolic, diastolic, pulse, notes
                    FROM readings
                    WHERE user_id = %s
                    ORDER BY measured_at DESC
                    LIMIT %s
                """
                cur.execute(sql, (DEFAULT_USER_ID, self.MAX_ROWS))
                rows = cur.fetchall()
            # rows are in descending measured_at; reverse to ascending for plotting
            rows = list(reversed(rows))
            # schedule the UI update on the main thread
            self.after(0, lambda: self.update_from_rows(rows))
        except Exception as e:
            # schedule status update on main thread
            self.after(0, lambda: self.status.config(text=f"Error fetching: {e}"))

    # ---------------------
    # Update UI from rows
    # ---------------------
    def update_from_rows(self, rows):
        """Convert rows to DataFrame, compute features, update lines and status."""
        try:
            if not rows:
                self.status.config(text="No readings found.")
                # clear plots
                self._clear_plot_data()
                return

            df = to_dataframe(rows)

            # compute features, but use only recent N rows for heavy calcs
            df_for_calc = df.tail(self.MAX_ROWS).reset_index(drop=True)
            df_feat = add_features(df_for_calc)

            # x-values (datetime)
            x = mdates.date2num(df_feat["measured_at"].to_list())

            # Update line data (fast)
            self.line_sys.set_xdata(x)
            self.line_sys.set_ydata(df_feat["systolic"].to_list())

            self.line_dia.set_xdata(x)
            self.line_dia.set_ydata(df_feat["diastolic"].to_list())

            # pulse may have NaNs; plot only rows where pulse present
            if "pulse" in df_feat.columns and df_feat["pulse"].notna().any():
                x_p = mdates.date2num(df_feat.loc[df_feat["pulse"].notna(), "measured_at"].to_list())
                y_p = df_feat.loc[df_feat["pulse"].notna(), "pulse"].to_list()
                self.line_pulse.set_xdata(x_p)
                self.line_pulse.set_ydata(y_p)
                self.line_pulse.set_visible(True)
            else:
                self.line_pulse.set_xdata([])
                self.line_pulse.set_ydata([])
                self.line_pulse.set_visible(False)

            # adjust axes limits and formatting
            if len(x) > 0:
                self.ax[0].relim()
                self.ax[0].autoscale_view()
                self.ax[1].relim()
                self.ax[1].autoscale_view()
                self.ax[2].relim()
                self.ax[2].autoscale_view()

                # x-axis formatting (shared x)
                self.ax[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d\n%H:%M"))
                self.fig.autofmt_xdate(rotation=25)

            # draw (non-blocking hint)
            self.canvas.draw_idle()

            # update status/risk score
            score = risk_trend_score(df_for_calc)
            self.status.config(text=f"Risk Score: {score}")

        except Exception as e:
            self.status.config(text=f"Update error: {e}")

    # ---------------------
    # Initialize fast-updating Line2D objects
    # ---------------------
    def _init_plot_lines(self):
        # create three subplots if not already
        # (self.fig, self.ax are set in _build_chart_area)
        for a in self.ax:
            a.clear()

        # Create empty lines; store references for fast updates
        (self.line_sys,) = self.ax[0].plot([], [], marker="o", linestyle="-", label="Systolic")
        self.ax[0].set_title("Systolic")

        (self.line_dia,) = self.ax[1].plot([], [], marker="o", linestyle="-", label="Diastolic")
        self.ax[1].set_title("Diastolic")

        (self.line_pulse,) = self.ax[2].plot([], [], marker="o", linestyle="-", label="Pulse")
        self.ax[2].set_title("Pulse")

        # tight layout and initial draw
        self.fig.tight_layout()
        self.canvas.draw_idle()

    def _clear_plot_data(self):
        self.line_sys.set_xdata([])
        self.line_sys.set_ydata([])
        self.line_dia.set_xdata([])
        self.line_dia.set_ydata([])
        self.line_pulse.set_xdata([])
        self.line_pulse.set_ydata([])
        self.canvas.draw_idle()

    # ---------------------
    # UI building
    # ---------------------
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
        # use a slightly wider figsize for clarity
        self.fig, self.ax = plt.subplots(3, 1, figsize=(10, 6), sharex=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frm)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def _build_status(self):
        self.status = ttk.Label(self, text="Ready", style="DashboardStatus.TLabel", anchor="center")
        self.status.pack(fill="x", padx=10, pady=(0, 10))

    # ---------------------
    # Non-blocking insert
    # ---------------------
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

            # Insert in background thread
            threading.Thread(target=self._bg_insert_reading, args=(measured_at, systolic, diastolic, pulse, notes), daemon=True).start()

            # Clear input fields (keep date/time for convenience)
            self.sys_entry.delete(0, tk.END)
            self.dia_entry.delete(0, tk.END)
            self.pulse_entry.delete(0, tk.END)
            self.notes_entry.delete(0, tk.END)

            messagebox.showinfo("Saving", "Saving reading in background...")

        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Could not save reading: {e}")

    def _bg_insert_reading(self, measured_at, systolic, diastolic, pulse, notes):
        """Insert reading using existing connection and then refresh UI."""
        try:
            with self.conn.cursor() as cur:
                sql = """
                INSERT INTO readings (user_id, measured_at, systolic, diastolic, pulse, notes)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id;
                """
                cur.execute(sql, (DEFAULT_USER_ID, measured_at, systolic, diastolic, pulse, notes))
                new_id = cur.fetchone()[0]
                self.conn.commit()
            # schedule a UI refresh after insert
            self.after(100, self.refresh_data)
            # schedule success msg in main thread
            self.after(0, lambda: messagebox.showinfo("Saved", "Reading saved successfully."))
        except Exception as e:
            # rollback if error and inform user
            try:
                self.conn.rollback()
            except:
                pass
            self.after(0, lambda: messagebox.showerror("Database Error", f"Could not save reading: {e}"))

    # ---------------------
    # Graceful shutdown
    # ---------------------
    def on_close(self):
        try:
            if hasattr(self, "conn") and self.conn:
                try:
                    self.conn.close()
                except:
                    pass
        finally:
            self.destroy()

# -----------------------------
# main
# -----------------------------
def main():
    init_db()
    app = BPApp()
    app.mainloop()

if __name__ == "__main__":
    main()
