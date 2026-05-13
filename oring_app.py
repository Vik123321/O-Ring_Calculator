import streamlit as st

# --- OPSÆTNING AF SIDEN ---
st.set_page_config(page_title="M-Seals O-ring Beregner", page_icon="🔧")

st.title("---- O-RING CALCULATOR ----")
st.caption("Baseret på M-Seals standarder for rilledesign")

# --- DATA: Standard snittykkelser (d2) ---
standard_data = {
    1.00: (0.80, 0.90, 1.30, 0.1, 0.25),
    1.20: (0.96, 1.08, 1.56, 0.1, 0.25),
    1.50: (1.20, 1.35, 1.95, 0.1, 0.25),
    1.78: (1.44, 1.62, 2.34, 0.1, 0.25),
    2.00: (1.60, 1.80, 2.60, 0.1, 0.25),
    2.50: (2.00, 2.25, 3.25, 0.1, 0.25),
    2.62: (2.08, 2.34, 3.38, 0.1, 0.25),
    2.80: (2.24, 2.52, 3.64, 0.2, 0.63),
    3.00: (2.40, 2.70, 3.90, 0.2, 0.63),
    3.53: (2.80, 3.15, 4.55, 0.2, 0.63),
    4.00: (3.20, 3.60, 5.20, 0.2, 0.63),
    5.00: (4.00, 4.50, 6.50, 0.2, 0.63),
}

# --- SIDEBAR: INPUTS ---
st.sidebar.header("Konfiguration")

type_valg = st.sidebar.selectbox(
    "Vælg rille type:",
    ["A: Stempel (Udv. rille)", "B: Stang (Indv. rille)", "C: Plan (Indv. tryk)", "D: Plan (Udv. tryk)"]
)
type_kode = type_valg[0] # Henter 'A', 'B', 'C' eller 'D'

mode_valg = st.sidebar.radio("Anvendelse:", ["Statisk (S)", "Dynamisk (D)"])
mode_kode = "D" if "(D)" in mode_valg else "S"

d2_liste = sorted(standard_data.keys())
d2 = st.sidebar.selectbox("Vælg snittykkelse (d2) [mm]:", d2_liste)

# Input for diameter
if type_kode in ["A", "B"]:
    label = "Indtast modpartens diameter (Ø):"
else:
    label = "Indtast rillens reference diameter (Ø):"
dia_input = st.sidebar.number_input(label, value=50.0, step=1.0)

# --- BEREGNINGSLOGIK ---
t_stat, t_dyn, b, r1, r2 = standard_data[d2]

if mode_kode == "D":
    t = t_dyn
    if 0.9 <= t <= 1.8:    t_base_tol = 0.05
    elif 1.8 < t <= 4.05:  t_base_tol = 0.06
    else:                  t_base_tol = 0.10
else:
    t = t_stat
    if 1.0 <= t <= 2.24:   t_base_tol = 0.05
    elif 2.24 < t <= 3.6:  t_base_tol = 0.10
    else:                  t_base_tol = 0.15

t_tol_str = f"+0 / -{t_base_tol}"

# Beregn rille mål
if type_kode == "A":
    g_dia = dia_input - (2 * t)
    dia_tol = f"+{round(t_base_tol * 2, 2)} / -0"
    dia_navn = "Rille diameter (d3)"
elif type_kode == "B":
    g_dia = dia_input + (2 * t)
    dia_tol = f"+0 / -{round(t_base_tol * 2, 2)}"
    dia_navn = "Rille diameter (d6)"
else:
    g_dia = dia_input
    dia_tol = "+/- 0.20"
    dia_navn = "Reference diameter"

# --- VISNING AF RESULTATER ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Rille Dimensioner")
    st.metric(dia_navn, f"Ø{round(g_dia, 3)} mm", dia_tol)
    st.metric("Rille dybde (t)", f"{round(t, 2)} mm", t_tol_str)
    st.metric("Rille bredde (b)", f"{b} mm", "+0.1 / -0")

with col2:
    st.subheader("Anbefalet O-ring")
    if type_kode == "A":
        d1_min, d1_max = g_dia * 0.94, g_dia * 0.97
    elif type_kode in ["B", "C"]:
        od_min, od_max = g_dia * 1.00, g_dia * 1.05
        d1_min, d1_max = od_min - 2*d2, od_max - 2*d2
    else: # D
        d1_min, d1_max = g_dia * 0.95, g_dia * 1.00
    
    st.write(f"Søg efter **d1** mellem:")
    st.info(f"Ø{round(d1_min, 2)} - Ø{round(d1_max, 2)} mm")
    st.write(f"Valgt snittykkelse (**d2**): {d2} mm")

st.divider()
st.subheader("Teknisk Info")
st.write(f"**Radius:** Bund (R2): {r2} mm / Kant (R1): {r1} mm")
st.write(f"**Overfladekrav:** Modpart skal være **Ra {0.8 if mode_kode == 'D' else 1.6} µm**")
