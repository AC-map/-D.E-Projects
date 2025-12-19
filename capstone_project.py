import sqlite3
import os
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter

# -----------------------------
# Config
# -----------------------------
DB_PATH = "bp_monitor.db"

# -----------------------------
# Database layer (SQLite)
# -----------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bp_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            systolic INTEGER NOT NULL,
            diastolic INTEGER NOT NULL,
            heart_rate INTEGER
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER,
            gender TEXT
        )
    """)
    conn.commit()
    conn.close()

def insert_reading(date_str, systolic, diastolic, heart_rate):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO bp_readings (date, systolic, diastolic, heart_rate)
        VALUES (?, ?, ?, ?)
    """, (date_str, systolic, diastolic, heart_rate))
    conn.commit()
    conn.close()

def fetch_readings(start_date=None, end_date=None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    query = "SELECT date, systolic, diastolic, heart_rate FROM bp_readings"
    params = []
    if start_date and end_date:
        query += " WHERE date BETWEEN ? AND ?"
        params = [start_date, end_date]
    query += " ORDER BY date ASC"
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    df = pd.DataFrame(rows, columns=["date", "systolic", "diastolic", "heart_rate"])
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df["heart_rate"] = pd.to_numeric(df["heart_rate"], errors="coerce")
    return df

# -----------------------------
# Classification (WHO/CDC)
# -----------------------------
def classify_bp(systolic, diastolic):
    # Hypertensive crisis uses strict thresholds >180/>120
    if systolic > 180 or diastolic > 120:
        return "Hypertensive Crisis"
    if systolic >= 140 or diastolic >= 90:
        return "Stage 2 Hypertension"
    if (130 <= systolic <= 139) or (80 <= diastolic <= 89):
        return "Stage 1 Hypertension"
    if (120 <= systolic <= 129) and diastolic < 80:
        return "Elevated"
    if systolic < 120 and diastolic < 80:
        return "Normal"
    # Fallback for edge cases
    return "Unclassified"

# -----------------------------
# Rule-based risk prediction
# -----------------------------
def predict_risk(df):
    if df.empty:
        return "No data"
    recent = df.tail(7)
    avg_sys = recent["systolic"].mean()
    avg_dia = recent["diastolic"].mean()
    sd_sys = recent["systolic"].std() or 0.0
    sd_dia = recent["diastolic"].std() or 0.0

    # Frequency of elevated and hypertensive readings
    def is_elevated(row):
        s, d = row["systolic"], row["diastolic"]
        return (120 <= s <= 129 and d < 80)

    def is_stage1(row):
        s, d = row["systolic"], row["diastolic"]
        return (130 <= s <= 139) or (80 <= d <= 89)

    def is_stage2(row):
        s, d = row["systolic"], row["diastolic"]
        return (s >= 140) or (d >= 90)

    elevated_count = recent.apply(is_elevated, axis=1).sum()
    stage1_count = recent.apply(is_stage1, axis=1).sum()
    stage2_count = recent.apply(is_stage2, axis=1).sum()

    # Trend: slope of systolic over last 7 readings
    x = range(len(recent))
    if len(recent) > 1:
        sys_values = recent["systolic"].values
        slope = pd.Series(sys_values).diff().mean()  # simple average diff
    else:
        slope = 0.0

    # Base risk from averages
    if avg_sys > 140 or avg_dia > 90:
        risk = "High"
    elif avg_sys > 130 or avg_dia > 85:
        risk = "Moderate"
    elif stage2_count >= 2:
        risk = "Moderate"
    else:
        risk = "Low"

    # Adjust for variability and upward trend
    notes = []
    if sd_sys > 15 or sd_dia > 10:
        notes.append("unstable readings")
        if risk == "Low":
            risk = "Moderate"
    if slope and slope > 2:  # average increase >2 mmHg per reading
        notes.append("rising trend")
        if risk == "Moderate":
            risk = "High"
        elif risk == "Low":
            risk = "Moderate"

    if notes:
        return f"{risk} ({', '.join(notes)})"
    return risk

# -----------------------------
# Analytics helpers
# -----------------------------
def compute_analytics(df, window=7):
    if df.empty:
        return df
    df = df.copy().sort_values("date")
    df["ma_sys"] = df["systolic"].rolling(window).mean()
    df["ma_dia"] = df["diastolic"].rolling(window).mean()
    df["sd_sys"] = df["systolic"].rolling(window).std()
    df["sd_dia"] = df["diastolic"].rolling(window).std()
    return df

def morning_evening_flag(date_str):
    # Example: You can extend to actual times if recorded; for now, simple placeholder based on day parity
    # Even day -> "Morning", Odd day -> "Evening"
    d = datetime.strptime(date_str, "%Y-%m-%d")
    return "Morning" if d.day % 2 == 0 else "Evening"

# -----------------------------
# Visualization
# -----------------------------
def plot_weekly(df):
    if df.empty:
        messagebox.showinfo("Info", "No data to plot.")
        return

    # Last 7 days
    end = df["date"].max()
    start = end - timedelta(days=6)
    weekly = df[(df["date"] >= start) & (df["date"] <= end)].copy()
    if weekly.empty:
        messagebox.showinfo("Info", "No readings in the last 7 days.")
        return

    weekly = compute_analytics(weekly, window=3)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(weekly["date"], weekly["systolic"], label="Systolic", color="tab:red", marker="o")
    ax.plot(weekly["date"], weekly["diastolic"], label="Diastolic", color="tab:blue", marker="o")

    # Risk zones as shaded areas
    ymin, ymax = 40, 220
    ax.axhspan(0, 80, color="#d6f5d6",alpha=0.3)    # Normal diastolic
    ax.axhspan(80, 89, color="#fff3cd",alpha=0.3)   # Stage 1 dia
    ax.axhspan(90, ymax, color="#f8d7da",alpha=0.2) # Stage 2+ dia
    ax.axhspan(0, 120, color="#d6f5d6", alpha=0.2)   # Normal systolic
    ax.axhspan(120, 129, color="#fff3cd",alpha=0.2) # Elevated sys
    ax.axhspan(130, 139, color="#ffeeba",alpha=0.2) # Stage 1 sys
    ax.axhspan(140, ymax, color="#f8d7da",alpha=0.2)# Stage 2+ sys

    ax.set_title("Weekly Blood Pressure Trend")
    ax.set_xlabel("Date")
    ax.set_ylabel("mmHg")
    ax.legend()
    ax.xaxis.set_major_formatter(DateFormatter("%Y-%m-%d"))
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def plot_monthly(df):
    if df.empty:
        messagebox.showinfo("Info", "No data to plot.")
        return

    end = df["date"].max()
    start = end - timedelta(days=29)
    monthly = df[(df["date"] >= start) & (df["date"] <= end)].copy()
    if monthly.empty:
        messagebox.showinfo("Info", "No readings in the last 30 days.")
        return

    monthly = compute_analytics(monthly, window=7)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(monthly["date"], monthly["systolic"], label="Systolic", color="tab:red")
    ax.plot(monthly["date"], monthly["diastolic"], label="Diastolic", color="tab:blue")
    ax.plot(monthly["date"], monthly["ma_sys"], label="7-day MA (Sys)", color="darkred", linestyle="--")
    ax.plot(monthly["date"], monthly["ma_dia"], label="7-day MA (Dia)", color="navy", linestyle="--")

    ax.set_title("Monthly Blood Pressure Trend with Moving Averages")
    ax.set_xlabel("Date")
    ax.set_ylabel("mmHg")
    ax.legend()
    ax.xaxis.set_major_formatter(DateFormatter("%Y-%m-%d"))
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def plot_hr_scatter(df):
    if df.empty:
        messagebox.showinfo("Info", "No data to plot.")
        return
    df2 = df.dropna(subset=["heart_rate"]).copy()
    if df2.empty:
        messagebox.showinfo("Info", "No heart rate data available.")
        return

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(df2["heart_rate"], df2["systolic"], label="Systolic vs HR", color="tab:red", alpha=0.7)
    ax.scatter(df2["heart_rate"], df2["diastolic"], label="Diastolic vs HR", color="tab:blue", alpha=0.7)
    ax.set_title("Heart Rate vs Blood Pressure")
    ax.set_xlabel("Heart Rate (bpm)")
    ax.set_ylabel("mmHg")
    ax.legend()
    plt.tight_layout()
    plt.show()

# -----------------------------
# UI (Tkinter)
# -----------------------------
class BPApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Blood Pressure Monitoring & Risk Prediction")
        self.geometry("700x480")
        self.resizable(False, False)

        # Frames
        self.input_frame = ttk.LabelFrame(self, text="Daily Input")
        self.input_frame.pack(fill="x", padx=10, pady=10)

        self.summary_frame = ttk.LabelFrame(self, text="Summary & Risk")
        self.summary_frame.pack(fill="x", padx=10, pady=10)

        self.actions_frame = ttk.LabelFrame(self, text="Actions")
        self.actions_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Input widgets
        ttk.Label(self.input_frame, text="Date (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.date_entry = ttk.Entry(self.input_frame, textvariable=self.date_var, width=18)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.input_frame, text="Systolic (mmHg):").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.sys_var = tk.StringVar()
        self.sys_entry = ttk.Entry(self.input_frame, textvariable=self.sys_var, width=10)
        self.sys_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self.input_frame, text="Diastolic (mmHg):").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.dia_var = tk.StringVar()
        self.dia_entry = ttk.Entry(self.input_frame, textvariable=self.dia_var, width=10)
        self.dia_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(self.input_frame, text="Heart Rate (bpm):").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.hr_var = tk.StringVar()
        self.hr_entry = ttk.Entry(self.input_frame, textvariable=self.hr_var, width=10)
        self.hr_entry.grid(row=3, column=1, padx=5, pady=5)

        self.submit_btn = ttk.Button(self.input_frame, text="Submit Reading", command=self.submit_reading)
        self.submit_btn.grid(row=4, column=0, columnspan=2, pady=10)

        # Summary labels
        self.class_label = ttk.Label(self.summary_frame, text="Classification: -")
        self.class_label.pack(anchor="w", padx=5, pady=3)

        self.risk_label = ttk.Label(self.summary_frame, text="Risk (last 7): -")
        self.risk_label.pack(anchor="w", padx=5, pady=3)

        self.stats_label = ttk.Label(self.summary_frame, text="Stats: -")
        self.stats_label.pack(anchor="w", padx=5, pady=3)

        # Actions
        self.refresh_btn = ttk.Button(self.actions_frame, text="Refresh Summary", command=self.refresh_summary)
        self.refresh_btn.grid(row=0, column=0, padx=5, pady=5, sticky="w")

        self.week_btn = ttk.Button(self.actions_frame, text="Plot Weekly Trend", command=self.plot_week)
        self.week_btn.grid(row=1, column=0, padx=5, pady=5, sticky="w")

        self.month_btn = ttk.Button(self.actions_frame, text="Plot Monthly Trend", command=self.plot_month)
        self.month_btn.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        self.hr_btn = ttk.Button(self.actions_frame, text="Plot HR Scatter", command=self.plot_hr)
        self.hr_btn.grid(row=1, column=2, padx=5, pady=5, sticky="w")

        self.export_btn = ttk.Button(self.actions_frame, text="Export CSV", command=self.export_csv)
        self.export_btn.grid(row=2, column=0, padx=5, pady=5, sticky="w")

        self.after(200, self.refresh_summary)

    def submit_reading(self):
        date_str = self.date_var.get().strip()
        sys_str = self.sys_var.get().strip()
        dia_str = self.dia_var.get().strip()
        hr_str = self.hr_var.get().strip()

        # Validate date
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD.")
            return

        # Validate numeric inputs
        try:
            systolic = int(sys_str)
            diastolic = int(dia_str)
            heart_rate = int(hr_str) if hr_str else None
        except ValueError:
            messagebox.showerror("Error", "Systolic, Diastolic, and Heart Rate must be integers.")
            return

        # Range checks (basic sanity; can be adjusted)
        if not (50 <= systolic <= 250 and 30 <= diastolic <= 150):
            messagebox.showerror("Error", "Values out of expected range.")
            return

        insert_reading(date_str, systolic, diastolic, heart_rate)

        # Immediate classification
        category = classify_bp(systolic, diastolic)
        self.class_label.config(text=f"Classification: {category}")

        # Immediate warnings
        if systolic > 160 or diastolic > 100:
            messagebox.showwarning("Warning",
                                   "⚠ Warning: Your blood pressure appears dangerously high. Seek medical attention.")
        self.sys_var.set("")
        self.dia_var.set("")
        self.hr_var.set("")
        self.refresh_summary()

    def refresh_summary(self):
        df = fetch_readings()
        if df.empty:
            self.class_label.config(text="Classification: -")
            self.risk_label.config(text="Risk (last 7): -")
            self.stats_label.config(text="Stats: No data")
            return

        # Latest classification
        latest = df.iloc[-1]
        category = classify_bp(int(latest["systolic"]), int(latest["diastolic"]))
        self.class_label.config(text=f"Classification: {category} (Latest: {latest['date'].date()})")

        # Risk over last 7
        risk = predict_risk(df)
        self.risk_label.config(text=f"Risk (last 7): {risk}")

        # Stats
        last7 = df.tail(7)
        avg_sys = last7["systolic"].mean()
        avg_dia = last7["diastolic"].mean()
        sd_sys = last7["systolic"].std() or 0.0
        sd_dia = last7["diastolic"].std() or 0.0
        self.stats_label.config(text=f"Stats: Avg Sys={avg_sys:.1f}, Avg Dia={avg_dia:.1f}, SD Sys={sd_sys:.1f}, SD Dia={sd_dia:.1f}")

    def plot_week(self):
        df = fetch_readings()
        plot_weekly(df)

    def plot_month(self):
        df = fetch_readings()
        plot_monthly(df)

    def plot_hr(self):
        df = fetch_readings()
        plot_hr_scatter(df)

    def export_csv(self):
        df = fetch_readings()
        if df.empty:
            messagebox.showinfo("Info", "No data to export.")
            return
        out = "bp_export.csv"
        df.sort_values("date").to_csv(out, index=False)
        messagebox.showinfo("Export", f"Data exported to {os.path.abspath(out)}")

# -----------------------------
# Entry point
# -----------------------------
if __name__ == "__main__":
    init_db()
    app = BPApp()
    app.mainloop()