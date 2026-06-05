import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# --- Page Config ---
st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS Styling (Modern & Premium) ---
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background-color: #f8f9fa;
    }
    
    /* Header Styling */
    h1, h2, h3 {
        color: #1e293b;
        font-family: 'Inter', sans-serif;
    }
    
    /* KPI Cards */
    .kpi-card {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        text-align: center;
        border-left: 5px solid #3b82f6;
        transition: transform 0.2s;
    }
    .kpi-card:hover {
        transform: translateY(-5px);
    }
    .kpi-title {
        color: #64748b;
        font-size: 14px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 5px;
    }
    .kpi-value {
        color: #0f172a;
        font-size: 32px;
        font-weight: 700;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #1e293b;
        color: white;
    }
    [data-testid="stSidebar"] * {
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# --- Data Loading ---
@st.cache_data
def load_data():
    try:
        # Construct path relative to this script
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_path = os.path.join(base_dir, 'data', 'clean', 'student_performance_clean.csv')
        df = pd.read_csv(data_path)
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

df = load_data()

if df is None:
    st.stop()

# --- Sidebar (Filters) ---
st.sidebar.title("🔍 Filter Data")
st.sidebar.markdown("Gunakan filter di bawah untuk memodifikasi data yang ditampilkan pada dashboard.")

# Grade Filter
grades = ['Semua'] + sorted(list(df['grade'].unique()))
selected_grade = st.sidebar.selectbox("Filter berdasarkan Grade", grades)

# Attendance Filter
min_att, max_att = float(df['attendance_percentage'].min()), float(df['attendance_percentage'].min())
max_att_val = float(df['attendance_percentage'].max())

att_range = st.sidebar.slider(
    "Rentang Kehadiran (%)", 
    min_value=min_att, 
    max_value=max_att_val, 
    value=(min_att, max_att_val)
)

# Study Hours Filter
min_study = float(df['weekly_self_study_hours'].min())
max_study = float(df['weekly_self_study_hours'].max())
study_range = st.sidebar.slider(
    "Jam Belajar Mingguan", 
    min_value=min_study, 
    max_value=max_study, 
    value=(min_study, max_study)
)

# Apply filters
filtered_df = df.copy()
if selected_grade != 'Semua':
    filtered_df = filtered_df[filtered_df['grade'] == selected_grade]
    
filtered_df = filtered_df[
    (filtered_df['attendance_percentage'] >= att_range[0]) & 
    (filtered_df['attendance_percentage'] <= att_range[1]) &
    (filtered_df['weekly_self_study_hours'] >= study_range[0]) &
    (filtered_df['weekly_self_study_hours'] <= study_range[1])
]

# --- Main Dashboard ---
st.title("🎓 Student Performance Dashboard")
st.markdown("Dashboard interaktif untuk menganalisis performa siswa berdasarkan kehadiran, partisipasi, dan jam belajar mandiri.")

st.markdown("---")

# --- KPIs ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f'''
        <div class="kpi-card" style="border-left-color: #3b82f6;">
            <div class="kpi-title">Total Siswa</div>
            <div class="kpi-value">{len(filtered_df):,}</div>
        </div>
    ''', unsafe_allow_html=True)

with col2:
    st.markdown(f'''
        <div class="kpi-card" style="border-left-color: #10b981;">
            <div class="kpi-title">Rata-rata Skor Total</div>
            <div class="kpi-value">{filtered_df['total_score'].mean():.1f}</div>
        </div>
    ''', unsafe_allow_html=True)

with col3:
    st.markdown(f'''
        <div class="kpi-card" style="border-left-color: #f59e0b;">
            <div class="kpi-title">Rata-rata Kehadiran</div>
            <div class="kpi-value">{filtered_df['attendance_percentage'].mean():.1f}%</div>
        </div>
    ''', unsafe_allow_html=True)

with col4:
    st.markdown(f'''
        <div class="kpi-card" style="border-left-color: #8b5cf6;">
            <div class="kpi-title">Jam Belajar Rata-rata</div>
            <div class="kpi-value">{filtered_df['weekly_self_study_hours'].mean():.1f}h</div>
        </div>
    ''', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- Visualizations ---
st.header("📊 Explanatory Visualizations")

# Gunakan data sample untuk plotting agar dashboard responsif dan cepat
plot_df = filtered_df.sample(n=min(5000, len(filtered_df)), random_state=42) if len(filtered_df) > 5000 else filtered_df

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Distribusi Grade Siswa")
    fig1, ax1 = plt.subplots(figsize=(8, 5))
    grade_order = ['A', 'B', 'C', 'D', 'F']
    sns.countplot(data=filtered_df, x='grade', order=[g for g in grade_order if g in filtered_df['grade'].unique()], palette='viridis', ax=ax1)
    ax1.set_xlabel('Grade')
    ax1.set_ylabel('Jumlah Siswa')
    sns.despine()
    st.pyplot(fig1)

with col_right:
    st.subheader("Dampak Kehadiran Terhadap Skor Total")
    fig2, ax2 = plt.subplots(figsize=(8, 5))
    sns.scatterplot(data=plot_df, x='attendance_percentage', y='total_score', hue='grade', hue_order=grade_order, palette='viridis', alpha=0.6, ax=ax2)
    ax2.set_xlabel('Persentase Kehadiran (%)')
    ax2.set_ylabel('Total Skor')
    sns.despine()
    st.pyplot(fig2)

st.markdown("<br>", unsafe_allow_html=True)
st.subheader("Jam Belajar Mandiri vs Persentase Kehadiran")
fig3, ax3 = plt.subplots(figsize=(10, 6))
sns.scatterplot(data=plot_df, x='weekly_self_study_hours', y='attendance_percentage', hue='grade', hue_order=grade_order, palette='viridis', alpha=0.6, ax=ax3)
ax3.set_xlabel('Jam Belajar Mingguan')
ax3.set_ylabel('Persentase Kehadiran (%)')
sns.despine()
st.pyplot(fig3)

# --- Insights/Conclusions ---
st.markdown("---")
st.header("💡 Kesimpulan Bisnis")
st.info("""
**Berdasarkan data yang ditampilkan:**
1. **Kehadiran adalah Kunci:** Terdapat korelasi positif yang sangat kuat antara persentase kehadiran dengan skor total. Siswa yang memperoleh nilai tinggi (Grade A/B) hampir selalu memiliki tingkat kehadiran di atas 80%.
2. **Belajar Mandiri Memberi Dampak Besar:** Jam belajar mandiri juga sangat krusial. Siswa dengan jam belajar tinggi secara konsisten memiliki probabilitas kelulusan yang jauh lebih baik dibandingkan mereka yang jarang belajar di luar kelas.
3. **Data Leakage Prevented:** Variabel `total_score` tidak digunakan dalam dataset *training* masa depan karena secara langsung mendikte `grade`, menghindari kebocoran data.
""")
