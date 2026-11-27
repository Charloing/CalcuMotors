import math
import streamlit as st

st.set_page_config(page_title="CalcuMotors", page_icon="⚙️", layout="wide")

st.markdown("""
<style>
.stApp { background: #e6e9eb; color: #26343b; }
.block-container { padding-top: 1.5rem; max-width: 1250px; }
.cm-header { background:#26343b; color:white; padding:22px 26px; border-radius:12px; margin-bottom:18px; }
.cm-header h1 { margin:0; font-size:2rem; color:white; }
.cm-header p { margin:5px 0 0; color:#bdc9ce; }
.cm-card { background:white; border:1px solid #d7dfe1; border-radius:10px; padding:14px; margin:7px 0; }
.metric-card { background:white; border:1px solid #dce3e4; border-radius:9px; padding:13px; min-height:82px; }
.metric-label { color:#43545b; font-size:.86rem; font-weight:600; }
.metric-value { color:#168184; font-size:1.25rem; font-weight:700; margin-top:5px; }
div.stButton > button[kind="primary"] { background:#168f91; border-color:#168f91; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="cm-header">
  <h1>⚙️ CalcuMotors</h1>
  <p>Cálculo de motores eléctricos · Análisis individual y general</p>
</div>
""", unsafe_allow_html=True)

st.markdown("### Datos de los motores")
st.caption("Agrega los motores que necesites y captura los datos de cada placa.")

count = st.number_input("Cantidad de motores", min_value=1, max_value=20, value=1, step=1)
defaults = [
    {"Potencia":200.0, "Unidad":"HP", "Voltaje":460.0, "Corriente":225.0, "Factor de potencia":0.865,
     "Frecuencia":60.0, "Velocidad nominal":1795.0, "Número de polos":4, "Horas de funcionamiento":24.0,
     "Días de funcionamiento":30, "FP deseado":0.98},
    {"Potencia":20.11, "Unidad":"HP", "Voltaje":400.0, "Corriente":29.0, "Factor de potencia":0.90,
     "Frecuencia":50.0, "Velocidad nominal":2910.0, "Número de polos":2, "Horas de funcionamiento":24.0,
     "Días de funcionamiento":30, "FP deseado":0.98},
]
motors = []
tabs = st.tabs([f"Motor {i+1}" for i in range(int(count))])
for i, tab in enumerate(tabs):
    d = defaults[0] if i == 0 else defaults[1]
    with tab:
        st.markdown(f"**MOTOR {i+1}**")
        c1, c2 = st.columns(2)
        with c1:
            power = st.number_input("Potencia", min_value=0.1, max_value=10000.0, value=float(d["Potencia"]), step=1.0, key=f"power_{i}")
            unit = st.selectbox("Unidad de potencia", ["HP", "kW"], index=0, key=f"unit_{i}")
            voltage = st.number_input("Voltaje (V)", min_value=1.0, max_value=15000.0, value=float(d["Voltaje"]), step=1.0, key=f"voltage_{i}")
            current = st.number_input("Corriente (A)", min_value=0.01, max_value=10000.0, value=float(d["Corriente"]), step=0.1, key=f"current_{i}")
            pf = st.number_input("Factor de potencia", min_value=0.1, max_value=1.0, value=float(d["Factor de potencia"]), step=0.01, format="%.3f", key=f"pf_{i}")
        with c2:
            freq = st.number_input("Frecuencia (Hz)", min_value=0.1, max_value=400.0, value=float(d["Frecuencia"]), step=1.0, key=f"freq_{i}")
            rpm = st.number_input("Velocidad nominal (RPM)", min_value=1.0, max_value=30000.0, value=float(d["Velocidad nominal"]), step=1.0, key=f"rpm_{i}")
            poles = st.selectbox("Número de polos", list(range(2, 25, 2)), index=list(range(2,25,2)).index(int(d["Número de polos"])), key=f"poles_{i}")
            hours = st.number_input("Horas de funcionamiento (h/día)", min_value=0.1, max_value=24.0, value=float(d["Horas de funcionamiento"]), step=0.5, key=f"hours_{i}")
            days = st.number_input("Días de funcionamiento (días/mes)", min_value=1, max_value=31, value=int(d["Días de funcionamiento"]), step=1, key=f"days_{i}")
            target_pf = st.number_input("FP deseado", min_value=0.1, max_value=1.0, value=float(d["FP deseado"]), step=0.01, format="%.3f", key=f"target_{i}")
        motors.append({
            "Potencia":power, "Unidad":unit, "Voltaje":voltage, "Corriente":current,
            "Factor de potencia":pf, "Frecuencia":freq, "Velocidad nominal":rpm,
            "Número de polos":poles, "Horas de funcionamiento":hours,
            "Días de funcionamiento":days, "FP deseado":target_pf
        })

def calculate_motor(m):
    hp = m["Potencia"]
    p_out = hp * 0.746 if m["Unidad"] == "HP" else hp
    pf, target_pf = m["Factor de potencia"], m["FP deseado"]
    freq, voltage, current = m["Frecuencia"], m["Voltaje"], m["Corriente"]
    rpm, poles = m["Velocidad nominal"], m["Número de polos"]
    hours, days = m["Horas de funcionamiento"], m["Días de funcionamiento"]
    p_in = math.sqrt(3) * voltage * current * pf / 1000
    if p_in <= 0:
        raise ValueError("Revisa el voltaje, corriente y factor de potencia.")
    ns = 120 * freq / poles
    if rpm >= ns:
        raise ValueError(f"Las RPM ({rpm:g}) deben ser menores que la velocidad sincrónica ({ns:,.2f} RPM).")
    slip = (ns-rpm)/ns*100
    kva = p_in/pf
    kvar = p_in*math.tan(math.acos(pf))
    torque = 9550*p_out/rpm
    daily_kwh = p_in*hours
    monthly_kwh = daily_kwh*days
    base = monthly_kwh*3.0
    penalty_pct = (3/5)*((0.95/pf)-1)*100 if pf < 0.95 else 0
    bonus_pct = (1/4)*(1-0.95/target_pf)*100 if target_pf > 0.95 else 0
    invoice_penalty = (base+base*penalty_pct/100)*1.16
    invoice_bonus = (base-base*bonus_pct/100)*1.16
    savings = invoice_penalty-invoice_bonus
    qc = p_in*(math.tan(math.acos(pf))-math.tan(math.acos(target_pf))) if target_pf > pf else 0
    qc = max(0,qc)
    capacitor_cost = qc*1200
    investment = capacitor_cost+15000
    efficiency = p_out/p_in*100
    return {
        "ns":ns,"slip":slip,"torque":torque,"efficiency":efficiency,"kva":kva,"kvar":kvar,
        "daily_kwh":daily_kwh,"monthly_kwh":monthly_kwh,"base":base,
        "invoice_penalty":invoice_penalty,"invoice_bonus":invoice_bonus,"savings":savings,
        "qc":qc,"capacitor_cost":capacitor_cost,"investment":investment,
        "payback":investment/savings if savings>0 else None,
        "p_in":p_in,"p_out":p_out
    }

def money(x):
    return f"${x:,.2f}"

if st.button("CALCULAR TODO", type="primary", use_container_width=True):
    try:
        results = [calculate_motor(m) for m in motors]
        st.markdown("---")
        st.markdown("## Resultados")
        result_tabs = st.tabs([f"Motor {i+1}" for i in range(len(results))] + ["General"])
        labels = [
            ("Velocidad sincrónica","ns","RPM"),("Porcentaje de deslizamiento","slip","%"),
            ("Par (torque) del motor","torque","N·m"),("Rendimiento (eficiencia)","efficiency","%"),
            ("Potencia aparente","kva","kVA"),("Potencia reactiva","kvar","kVAR"),
            ("Consumo por día","daily_kwh","kWh"),("Consumo por mes","monthly_kwh","kWh"),
            ("Costo de energía antes de ajustes","base","$"),("Pago mensual con penalización","invoice_penalty","$"),
            ("Pago mensual con FP corregido","invoice_bonus","$"),("Ahorro estimado al mes","savings","$"),
            ("Capacidad del banco de capacitores","qc","kVAR"),("Costo de los capacitores","capacitor_cost","$"),
            ("Inversión total estimada","investment","$"),("Tiempo aproximado de recuperación","payback","meses")
        ]
        for i, (tab, data) in enumerate(zip(result_tabs, results)):
            with tab:
                cols = st.columns(2)
                for j, (label,key,unit) in enumerate(labels):
                    value = data[key]
                    if value is None:
                        formatted = "No aplica"
                    elif unit == "$":
                        formatted = money(value)
                    else:
                        formatted = f"{value:,.2f} {unit}"
                    with cols[j%2]:
                        st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{formatted}</div></div>', unsafe_allow_html=True)
        total_kwh = sum(d["monthly_kwh"] for d in results)
        total_daily = sum(d["daily_kwh"] for d in results)
        total_base = total_kwh*3.0
        total_p_in = sum(d["p_in"] for d in results)
        total_p_out = sum(d["p_out"] for d in results)
        total_q = sum(d["kvar"] for d in results)
        total_kva = math.sqrt(total_p_in**2+total_q**2)
        total_pf = total_p_in/total_kva if total_kva else 0
        total_eff = total_p_out/total_p_in*100 if total_p_in else 0
        total_target_pf = min(1.0, sum(m["FP deseado"] for m in motors)/len(motors))
        target_q = total_p_in*math.tan(math.acos(total_target_pf))
        total_qc = max(0,total_q-target_q)
        penalty_pct = (3/5)*((0.95/total_pf)-1)*100 if 0<total_pf<0.95 else 0
        bonus_pct = (1/4)*(1-0.95/total_target_pf)*100 if total_target_pf>0.95 else 0
        total_penalty = (total_base+total_base*penalty_pct/100)*1.16
        total_bonus = (total_base-total_base*bonus_pct/100)*1.16
        total_savings = total_penalty-total_bonus
        total_cap_cost = total_qc*1200
        total_investment = total_cap_cost+15000
        general = [
            ("Cantidad de motores",str(len(results))),("Consumo total por día",f"{total_daily:,.2f} kWh"),
            ("Consumo total por mes",f"{total_kwh:,.2f} kWh"),("Potencia eléctrica total",f"{total_p_in:,.2f} kW"),
            ("Potencia mecánica total",f"{total_p_out:,.2f} kW"),("Factor de potencia combinado",f"{total_pf:,.3f}"),
            ("Potencia aparente total",f"{total_kva:,.2f} kVA"),("Potencia reactiva total",f"{total_q:,.2f} kVAR"),
            ("Eficiencia global",f"{total_eff:,.2f} %"),("Costo de energía antes de ajustes",money(total_base)),
            ("Pago total con penalización",money(total_penalty)),("Pago total con FP corregido",money(total_bonus)),
            ("Ahorro total estimado",money(total_savings)),("Banco de capacitores total",f"{total_qc:,.2f} kVAR"),
            ("Costo total de capacitores",money(total_cap_cost)),
            ("Inversión general (incluye cable y mano de obra)",money(total_investment)),
            ("Recuperación aproximada",f"{total_investment/total_savings:,.2f} meses" if total_savings>0 else "No aplica")
        ]
        with result_tabs[-1]:
            cols = st.columns(2)
            for j,(label,value) in enumerate(general):
                with cols[j%2]:
                    st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)
    except (ValueError, ZeroDivisionError) as exc:
        st.error(f"Revisa los datos: {exc}")
    except Exception as exc:
        st.error(f"No fue posible realizar el cálculo: {exc}")

st.markdown("---")
st.caption("CalcuMotors · Tarifa considerada: $3.00/kWh · IVA: 16%. Verifica las tarifas y supuestos antes de usar los resultados.")
