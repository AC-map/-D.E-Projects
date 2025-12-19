# pandas
# matplotlib
# psycopg2-binary
# python-dotenv

# PG_HOST=localhost
# PG_PORT=5432
# PG_DB=bp_app
# PG_USER=your_username
# PG_PASSWORD=your_password
# DEFAULT_USER_ID=demo_user
# # db.py
# import os
# import psycopg2
# import psycopg2.extras
# from dotenv import load_dotenv

# load_dotenv()

# def get_conn():
#     return psycopg2.connect(
#         host=os.getenv("PG_HOST", "localhost"),
#         port=int(os.getenv("PG_PORT", "5432")),
#         dbname=os.getenv("PG_DB"),
#         user=os.getenv("PG_USER"),
#         password=os.getenv("PG_PASSWORD"),
#     )

# def init_db():
#     ddl = """
#     CREATE TABLE IF NOT EXISTS readings (
#         id SERIAL PRIMARY KEY,
#         user_id VARCHAR(64) NOT NULL,
#         measured_at TIMESTAMP NOT NULL,
#         systolic INTEGER NOT NULL CHECK (systolic BETWEEN 50 AND 300),
#         diastolic INTEGER NOT NULL CHECK (diastolic BETWEEN 30 AND 200),
#         pulse INTEGER CHECK (pulse BETWEEN 20 AND 240),
#         notes TEXT
#     );
#     CREATE INDEX IF NOT EXISTS idx_readings_user_time
#     ON readings (user_id, measured_at);
#     """
#     with get_conn() as conn:
#         with conn.cursor() as cur:
#             cur.execute(ddl)
#         conn.commit()

# def insert_reading(user_id, measured_at, systolic, diastolic, pulse=None, notes=None):
#     sql = """
#     INSERT INTO readings (user_id, measured_at, systolic, diastolic, pulse, notes)
#     VALUES (%s, %s, %s, %s, %s, %s)
#     RETURNING id;
#     """
#     with get_conn() as conn:
#         with conn.cursor() as cur:
#             cur.execute(sql, (user_id, measured_at, systolic, diastolic, pulse, notes))
#             new_id = cur.fetchone()[0]
#         conn.commit()
#     return new_id

# def fetch_readings(user_id, start=None, end=None):
#     base = "SELECT id, user_id, measured_at, systolic, diastolic, pulse, notes FROM readings WHERE user_id=%s"
#     params = [user_id]
#     if start:
#         base += " AND measured_at >= %s"
#         params.append(start)
#     if end:
#         base += " AND measured_at <= %s"
#         params.append(end)
#     base += " ORDER BY measured_at ASC"
#     with get_conn() as conn:
#         with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
#             cur.execute(base, params)
#             return cur.fetchall()
# # analysis.py
# import pandas as pd
# import numpy as np

# def to_dataframe(rows):
#     df = pd.DataFrame(rows, columns=["id","user_id","measured_at","systolic","diastolic","pulse","notes"])
#     df["measured_at"] = pd.to_datetime(df["measured_at"])
#     df = df.sort_values("measured_at").reset_index(drop=True)
#     return df

# def add_features(df, window=7):
#     df = df.copy()
#     df["sys_ma"] = df["systolic"].rolling(window, min_periods=1).mean()
#     df["dia_ma"] = df["diastolic"].rolling(window, min_periods=1).mean()
#     df["sys_std"] = df["systolic"].rolling(window, min_periods=2).std().fillna(0)
#     df["dia_std"] = df["diastolic"].rolling(window, min_periods=2).std().fillna(0)
#     df["sys_z"] = (df["systolic"] - df["sys_ma"]) / df["sys_std"].replace(0, np.nan)
#     df["dia_z"] = (df["diastolic"] - df["dia_ma"]) / df["dia_std"].replace(0, np.nan)
#     df["sys_z"] = df["sys_z"].fillna(0)
#     df["dia_z"] = df["dia_z"].fillna(0)
#     df["sys_anom"] = (df["sys_z"].abs() >= 2).astype(int)
#     df["dia_anom"] = (df["dia_z"].abs() >= 2).astype(int)
#     return df

# def risk_trend_score(df):
#     """
#     Non-clinical score scaled 0–100 indicating unusual patterns relative to personal baseline.
#     Higher variability, more anomalies, and recent upward drift raise the score.
#     """
#     if df.empty:
#         return 0.0
#     df_feat = add_features(df)
#     tail = df_feat.tail(14)

#     var_component = (tail["sys_std"].mean() + tail["dia_std"].mean())
#     var_norm = min(var_component / 10.0, 1.0)

#     anom_rate = (tail["sys_anom"].sum() + tail["dia_anom"].sum()) / (2 * len(tail))
#     anom_norm = min(anom_rate * 2.0, 1.0)

#     if len(df_feat) >= 2:
#         last = df_feat.iloc[-1]
#         drift_sys = max(last["systolic"] - last["sys_ma"], 0)
#         drift_dia = max(last["diastolic"] - last["dia_ma"], 0)
#     else:
#         drift_sys = drift_dia = 0
#     drift_norm = min((drift_sys + drift_dia) / 40.0, 1.0)

#     score = (0.4 * var_norm + 0.4 * anom_norm + 0.2 * drift_norm) * 100.0
#     return round(float(score), 1)
# # ui.py
# import os
# import datetime as dt
# import tkinter as tk
# from tkinter import ttk, messagebox

# import matplotlib
# matplotlib.use("TkAgg")
# from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
# import matplotlib.pyplot as plt

# from db import insert_reading, fetch_readings
# from analysis import to_dataframe, add_features, risk_trend_score

# DEFAULT_USER_ID = os.getenv("DEFAULT_USER_ID", "demo_user")

# class BPApp(tk.Tk):
#     def __init__(self):
#         super().__init__()
#         self.title("Blood Pressure Monitor")
#         self.geometry("1000x650")

#         self._build_form()
#         self._build_chart_area()
#         self._build_status()

#         self.refresh_data()

#     def _build_form(self):
#         frm = ttk.LabelFrame(self, text="Add reading")
#         frm.pack(fill="x", padx=10, pady=10)

#         ttk.Label(frm, text="Date/Time (YYYY-MM-DD HH:MM):").grid(row=0, column=0, sticky="w")
#         self.dt_entry = ttk.Entry(frm, width=25)
#         self.dt_entry.insert(0, dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
#         self.dt_entry.grid(row=0, column=1, padx=5)

#         ttk.Label(frm, text="Systolic:").grid(row=1, column=0, sticky="w")
#         self.sys_entry = ttk.Entry(frm, width=10)
#         self.sys_entry.grid(row=1, column=1, padx=5, sticky="w")

#         ttk.Label(frm, text="Diastolic:").grid(row=1, column=2, sticky="w")
#         self.dia_entry = ttk.Entry(frm, width=10)
#         self.dia_entry.grid(row=1, column=3, padx=5, sticky="w")

#         ttk.Label(frm, text="Pulse (optional):").grid(row=1, column=4, sticky="w")
#         self.pulse_entry = ttk.Entry(frm, width=10)
#         self.pulse_entry.grid(row=1, column=5, padx=5, sticky="w")

#         ttk.Label(frm, text="Notes:").grid(row=2, column=0, sticky="w")
#         self.notes_entry = ttk.Entry(frm, width=70)
#         self.notes_entry.grid(row=2, column=1, columnspan=5, padx=5, sticky="we")

#         add_btn = ttk.Button(frm, text="Save reading", command=self.save_reading)
#         add_btn.grid(row=3, column=0, pady=5, sticky="w")

#         refresh_btn = ttk.Button(frm, text="Refresh", command=self.refresh_data)
#         refresh_btn.grid(row=3, column=1, pady=5, sticky="w")

#         # Stretch columns
#         frm.columnconfigure(1, weight=1)
#         frm.columnconfigure(3, weight=1)
#         frm.columnconfigure(5, weight=1)

#     def _build_chart_area(self):
#         frm = ttk.LabelFrame(self, text="Charts")
#         frm.pack(fill="both", expand=True, padx=10, pady=10)
#         self.fig, self.ax = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
#         self.canvas = FigureCanvasTkAgg(self.fig, master=frm)
#         self.canvas.get_tk_widget().pack(fill="both", expand=True)

#     def _build_status(self):
#         self.status = ttk.Label(self, text="Ready")
#         self.status.pack(fill="x", padx=10, pady=(0,10))

#     def save_reading(self):
#         try:
#             dt_str = self.dt_entry.get().strip()
#             measured_at = dt.datetime.strptime(dt_str, "%Y-%m-%d %H:%M")

#             sys_text = self.sys_entry.get().strip()
#             dia_text = self.dia_entry.get().strip()
#             if not sys_text or not dia_text:
#                 raise ValueError("Systolic and Diastolic are required.")
#             systolic = int(sys_text)
#             diastolic = int(dia_text)

#             pulse_text = self.pulse_entry.get().strip()
#             pulse = int(pulse_text) if pulse_text else None

#             notes = self.notes_entry.get().strip() or None

#             insert_reading(DEFAULT_USER_ID, measured_at, systolic, diastolic, pulse, notes)
#             messagebox.showinfo("Saved", "Reading saved.")
#             self.refresh_data()
#             # Clear entries except date/time for faster repeat input
#             self.sys_entry.delete(0, tk.END)
#             self.dia_entry.delete(0, tk.END)
#             self.pulse_entry.delete(0, tk.END)
#             self.notes_entry.delete(0, tk.END)
#         except ValueError as e:
#             messagebox.showerror("Error", f"Invalid input: {e}")
#         except Exception as e:
#             messagebox.showerror("Error", f"Could not save reading: {e}")

#     def refresh_data(self):
#         rows = fetch_readings(DEFAULT_USER_ID)
#         df = to_dataframe(rows)
#         df_feat = add_features(df)
#         self.draw_charts(df, df_feat)
#         score = risk_trend_score(df)
#         self.status.config(text=f"Entries: {len(df)}   Risk trend score (0–100): {score}")

#     def draw_charts(self, df, df_feat):
#         for a in self.ax:
#             a.clear()

#         if df.empty:
#             self.ax[0].text(0.5, 0.5, "No data yet.\nAdd a reading and click Refresh.", ha="center", va="center")
#             self.canvas.draw()
#             return

#         # Chart 1: Systolic & Diastolic with moving averages
#         self.ax[0].plot(df["measured_at"], df["systolic"], label="Systolic", color="#d62728")
#         self.ax[0].plot(df["measured_at"], df["diastolic"], label="Diastolic", color="#1f77b4")
#         self.ax[0].plot(df_feat["measured_at"], df_feat["sys_ma"], label="Sys MA(7)", color="#ff9896", linestyle="--")
#         self.ax[0].plot(df_feat["measured_at"], df_feat["dia_ma"], label="Dia MA(7)", color="#98c6ff", linestyle="--")
#         self.ax[0].set_ylabel("mmHg")
#         self.ax[0].legend(loc="upper left")
#         self.ax[0].grid(True, alpha=0.3)

#         # Chart 2: Pulse (if available)
#         if "pulse" in df.columns and df["pulse"].notna().any():
#             self.ax[1].plot(df["measured_at"], df["pulse"], label="Pulse", color="#2ca02c")
#             self.ax[1].set_ylabel("Pulse")
#             self.ax[1].legend(loc="upper left")
#         else:
#             self.ax[1].text(0.5, 0.5, "No pulse data", ha="center", va="center")
#         self.ax[1].grid(True, alpha=0.3)

#         # Chart 3: Anomaly markers relative to personal baseline
#         anom_mask = (df_feat["sys_anom"] == 1) | (df_feat["dia_anom"] == 1)
#         anom_times = df_feat.loc[anom_mask, "measured_at"]
#         self.ax[2].scatter(anom_times, [1]*len(anom_times), label="Relative anomaly", color="orange", marker="x")
#         self.ax[2].set_yticks([])
#         self.ax[2].set_ylabel("Markers")
#         self.ax[2].set_xlabel("Date")
#         self.ax[2].legend(loc="upper left")
#         self.ax[2].grid(True, alpha=0.3)

#         self.fig.tight_layout()
#         self.fig.autofmt_xdate()
#         self.canvas.draw()