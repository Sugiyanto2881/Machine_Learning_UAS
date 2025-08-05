import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load data
df = pd.read_csv("data/datariject1.csv", parse_dates=["Tanggal"])
df.dropna(subset=["Out / Shift", "Qty Riject"], inplace=True)
df["Week"] = df["Tanggal"].dt.isocalendar().week

# Judul Dashboard
st.title("📊 Dashboard Produksi & Maintenance (Enhanced)Sugiyanto 4123042")
st.markdown("Analisis Produksi, Reject, dan Penyebab NG berdasarkan Mesin, Shift, dan Minggu")

# Sidebar filter
st.sidebar.header("🔍 Filter Data")
min_date = df["Tanggal"].min().date()
max_date = df["Tanggal"].max().date()
start_date, end_date = st.sidebar.date_input("Tanggal (Rentang)", [min_date, max_date])
selected_week = st.sidebar.multiselect("Pilih Week", df["Week"].unique(), default=df["Week"].unique())
mesin = st.sidebar.multiselect("Pilih Mesin", df["Mesin"].unique(), default=df["Mesin"].unique())
shift = st.sidebar.multiselect("Pilih Shift", df["Shift"].unique(), default=df["Shift"].unique())
ng_type = st.sidebar.multiselect("Pilih Jenis NG", df["NG Type"].unique(), default=df["NG Type"].unique())

# Filter data
filtered = df[
    (df["Tanggal"] >= pd.to_datetime(start_date)) &
    (df["Tanggal"] <= pd.to_datetime(end_date)) &
    (df["Week"].isin(selected_week)) &
    (df["Mesin"].isin(mesin)) &
    (df["Shift"].isin(shift)) &
    (df["NG Type"].isin(ng_type))
]

# Summary
total_output = filtered["Out / Shift"].sum()
total_reject = filtered["Qty Riject"].sum()
reject_ratio = (total_reject / total_output * 100) if total_output else 0

col1, col2, col3 = st.columns(3)
col1.metric("🎯 Total Output", f"{int(total_output)} pcs")
col2.metric("🛑 Total Reject", f"{int(total_reject)} pcs")
col3.metric("⚠️ Reject Ratio", f"{reject_ratio:.2f} %")

# Grafik 1: Output & Reject per Tanggal
st.subheader("📈 Output & Reject per Tanggal")
agg_daily = filtered.groupby("Tanggal")[["Out / Shift", "Qty Riject"]].sum()
st.line_chart(agg_daily)

# Grafik 2: Pareto Chart Penyebab NG
st.subheader("📊 Pareto Chart Penyebab NG")
ng_pareto = filtered.groupby("Penyebab")["Qty Riject"].sum().sort_values(ascending=False)
plt.figure(figsize=(10, 4))
sns.barplot(x=ng_pareto.values, y=ng_pareto.index, palette="Reds_r")
plt.xlabel("Qty Reject")
plt.ylabel("Penyebab")
plt.title("Pareto Penyebab NG")
st.pyplot(plt.gcf())
plt.clf()

# Grafik 3: Rata-rata Reject per Mesin
st.subheader("⚙️ Rata-rata Qty Reject per Mesin")
avg_mesin = filtered.groupby("Mesin")["Qty Riject"].mean().sort_values(ascending=False)
st.bar_chart(avg_mesin)

# Grafik 4: Rata-rata Reject per Shift
st.subheader("👷‍♂️ Rata-rata Qty Reject per Shift")
avg_shift = filtered.groupby("Shift")["Qty Riject"].mean().sort_values(ascending=False)
st.bar_chart(avg_shift)

# Grafik 5: Distribusi Jenis NG
st.subheader("🧪 Distribusi Jenis NG")
ng_dist = filtered["NG Type"].value_counts()
plt.figure(figsize=(8, 4))
sns.barplot(x=ng_dist.values, y=ng_dist.index, palette="Blues_r")
plt.xlabel("Frekuensi")
plt.ylabel("Jenis NG")
plt.title("Distribusi Jenis NG")
st.pyplot(plt.gcf())
plt.clf()
