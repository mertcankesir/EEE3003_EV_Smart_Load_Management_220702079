import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import CheckButtons, Button

V_ll_nom = 400.0
S_trafo = 100e3
I_nom_trafo = S_trafo / (np.sqrt(3) * V_ll_nom)

Z_base = (V_ll_nom ** 2) / S_trafo
Z_trafo = 0.04 * Z_base
R_trafo = 0.25 * Z_trafo
X_trafo = 0.968 * Z_trafo

I_base_load = 45.0
I_ev_unit = 32.0
I_trip = 135.0
I_reset = 105.0

state = {
    "ev2": False,
    "ev3": False,
    "smart_control": True,
    "paused": False,
    "Q": 0,
    "i_rms": 109.0,
    "t_now": 0.0,
    "flow_phase": 0.0
}

window_len = 150
t_data = np.linspace(-15, 0, window_len)
i_data = np.full(window_len, 109.0)
v_data = np.full(window_len, 393.5)

fig = plt.figure(figsize=(15, 8.8), facecolor="#0d1117")
fig.suptitle("LIVE SCADA: 3-Phase 400V (50 Hz) EV Charging Station & Smart Load Management",
             fontsize=14, fontweight="bold", color="#f0f6fc", y=0.97)

ax_vis = fig.add_axes([0.26, 0.49, 0.72, 0.43], facecolor="#161b22")
ax_vis.set_xlim(0, 100)
ax_vis.set_ylim(0, 56)
ax_vis.set_xticks([])
ax_vis.set_yticks([])
for spine in ax_vis.spines.values():
    spine.set_edgecolor("#30363d")

ax_i = fig.add_axes([0.26, 0.27, 0.72, 0.18], facecolor="#161b22")
line_i, = ax_i.plot(t_data, i_data, color="#58a6ff", linewidth=2.2, label="RMS Current (A)")
ax_i.axhline(I_trip, color="#f0883e", linestyle=":", linewidth=1.5, label=f"Trip ({I_trip} A)")
ax_i.axhline(I_reset, color="#3fb950", linestyle=":", linewidth=1.5, label=f"Reset ({I_reset} A)")
ax_i.axhline(I_nom_trafo, color="#f85149", linestyle="-.", linewidth=1.2, label=f"Nominal ({I_nom_trafo:.1f} A)")
ax_i.set_ylabel("Current (A)", color="#c9d1d9", labelpad=8)
ax_i.set_ylim(0, 200)
ax_i.tick_params(colors="#8b949e")
ax_i.legend(loc="upper left", fontsize=8, ncol=4, facecolor="#21262d", edgecolor="#30363d", labelcolor="white")
ax_i.grid(True, color="#30363d", alpha=0.5)
ax_i.set_xticklabels([])

ax_v = fig.add_axes([0.26, 0.06, 0.72, 0.17], facecolor="#161b22")
line_v, = ax_v.plot(t_data, v_data, color="#f85149", linewidth=2.0, label="400V Bus Voltage (V)")
ax_v.set_ylabel("Voltage (V)", color="#c9d1d9", labelpad=8)
ax_v.set_xlabel("Time (seconds)", color="#c9d1d9")
ax_v.set_ylim(385, 402)
ax_v.tick_params(colors="#8b949e")
ax_v.legend(loc="lower left", fontsize=8.5, facecolor="#21262d", edgecolor="#30363d", labelcolor="white")
ax_v.grid(True, color="#30363d", alpha=0.5)

rax = fig.add_axes([0.015, 0.61, 0.175, 0.27], facecolor="#21262d")
rax.set_title("Station Control Panel", fontsize=10.5, fontweight="bold", color="#f0f6fc", pad=8)
for spine in rax.spines.values():
    spine.set_edgecolor("#484f58")

labels = ["Plug In EV2 (22 kW)", "Plug In EV3 (22 kW)", "Smart Control Active"]
actives = [state["ev2"], state["ev3"], state["smart_control"]]
check = CheckButtons(
    rax, labels, actives,
    frame_props={"edgecolor": ["#ffffff"] * 3, "facecolor": ["#0d1117"] * 3, "linewidth": 1.8, "s": 130},
    check_props={"color": ["#3fb950"] * 3, "linewidth": 2.4, "s": 130},
    label_props={"color": ["#f0f6fc"] * 3, "fontsize": [9.2] * 3}
)

def on_toggle(label):
    if label == labels[0]:
        state["ev2"] = not state["ev2"]
    elif label == labels[1]:
        state["ev3"] = not state["ev3"]
    elif label == labels[2]:
        state["smart_control"] = not state["smart_control"]

check.on_clicked(on_toggle)

btn_ax = fig.add_axes([0.015, 0.51, 0.175, 0.065])
btn_pause = Button(btn_ax, "PAUSE", color="#238636", hovercolor="#2ea043")
btn_pause.label.set_color("white")
btn_pause.label.set_fontweight("bold")
btn_pause.label.set_fontsize(10)

def toggle_pause(event):
    state["paused"] = not state["paused"]
    if state["paused"]:
        btn_pause.label.set_text("RESUME")
        btn_pause.color = "#d29922"
        btn_pause.hovercolor = "#e3b341"
    else:
        btn_pause.label.set_text("PAUSE")
        btn_pause.color = "#238636"
        btn_pause.hovercolor = "#2ea043"
    fig.canvas.draw_idle()

btn_pause.on_clicked(toggle_pause)

info_ax = fig.add_axes([0.015, 0.14, 0.175, 0.33], facecolor="#161b22")
info_ax.set_xticks([])
info_ax.set_yticks([])
for spine in info_ax.spines.values():
    spine.set_edgecolor("#484f58")
info_text = info_ax.text(0.08, 0.5, "", color="#3fb950", fontsize=9.5, family="monospace", va="center")

vline_i = ax_i.axvline(0, color="#ffffff", linestyle="--", linewidth=0.9, alpha=0.6, visible=False)
vline_v = ax_v.axvline(0, color="#ffffff", linestyle="--", linewidth=0.9, alpha=0.6, visible=False)
dot_i, = ax_i.plot([], [], "o", color="#ffffff", markersize=6, zorder=10, visible=False)
dot_v, = ax_v.plot([], [], "o", color="#ffffff", markersize=6, zorder=10, visible=False)

annot_i = ax_i.annotate(
    "", xy=(0, 0), xytext=(12, 12), textcoords="offset points",
    bbox=dict(boxstyle="round,pad=0.4", fc="#0d1117", ec="#58a6ff", lw=1.2),
    color="#f0f6fc", fontsize=8.5, fontweight="bold", zorder=15
)
annot_i.set_visible(False)

annot_v = ax_v.annotate(
    "", xy=(0, 0), xytext=(12, 12), textcoords="offset points",
    bbox=dict(boxstyle="round,pad=0.4", fc="#0d1117", ec="#f85149", lw=1.2),
    color="#f0f6fc", fontsize=8.5, fontweight="bold", zorder=15
)
annot_v.set_visible(False)

def on_hover(event):
    if event.inaxes in (ax_i, ax_v) and event.xdata is not None:
        idx = int(np.argmin(np.abs(t_data - event.xdata)))
        tx, ix, vx = t_data[idx], i_data[idx], v_data[idx]

        vline_i.set_xdata([tx, tx])
        vline_v.set_xdata([tx, tx])
        vline_i.set_visible(True)
        vline_v.set_visible(True)

        dot_i.set_data([tx], [ix])
        dot_v.set_data([tx], [vx])
        dot_i.set_visible(True)
        dot_v.set_visible(True)

        x_offset = -115 if idx > window_len * 0.78 else 12

        if event.inaxes == ax_i:
            annot_i.xy = (tx, ix)
            annot_i.set_position((x_offset, 10))
            annot_i.set_text(f"t = {tx:.1f} s\nI = {ix:.1f} A\nV = {vx:.1f} V")
            annot_i.set_visible(True)
            annot_v.set_visible(False)
        else:
            annot_v.xy = (tx, vx)
            annot_v.set_position((x_offset, 10))
            annot_v.set_text(f"t = {tx:.1f} s\nV = {vx:.1f} V\nI = {ix:.1f} A")
            annot_v.set_visible(True)
            annot_i.set_visible(False)

        fig.canvas.draw_idle()
    else:
        if vline_i.get_visible():
            vline_i.set_visible(False)
            vline_v.set_visible(False)
            dot_i.set_visible(False)
            dot_v.set_visible(False)
            annot_i.set_visible(False)
            annot_v.set_visible(False)
            fig.canvas.draw_idle()

fig.canvas.mpl_connect("motion_notify_event", on_hover)

trafo_box = patches.FancyBboxPatch((36, 44), 28, 9.5, boxstyle="round,pad=0.6",
                                   facecolor="#1b3a2b", edgecolor="#3fb950", linewidth=2.2)
ax_vis.add_patch(trafo_box)
ax_vis.add_patch(patches.Circle((39.5, 48.7), 1.8, fill=False, edgecolor="#f1c40f", linewidth=1.6))
ax_vis.add_patch(patches.Circle((41.8, 48.7), 1.8, fill=False, edgecolor="#f1c40f", linewidth=1.6))
trafo_txt = ax_vis.text(52.5, 48.7, "100 kVA TRAFO (34.5/0.4 kV)\nLoad: 75.4% | SAFE",
                        color="white", fontsize=8.5, fontweight="bold", ha="center", va="center")

ax_vis.plot([50, 50], [44, 38], color="#f1c40f", linewidth=3.5)
ax_vis.plot([8, 92], [38, 38], color="#f1c40f", linewidth=4.5)
ax_vis.text(8.5, 39.6, "400V 3-PHASE MAIN BUS (50 Hz)", color="#f1c40f", fontsize=8.5, fontweight="bold")

bx = 11
ax_vis.plot([bx, bx], [38, 25], color="#3fb950", linewidth=2.5)
ax_vis.add_patch(patches.FancyBboxPatch((4.5, 5), 13, 19, boxstyle="round,pad=0.4",
                                        facecolor="#21262d", edgecolor="#3fb950", linewidth=1.8))
for wy in [18.5, 13.5, 8.5]:
    for wx in [7.0, 11.8]:
        ax_vis.add_patch(patches.Rectangle((wx, wy), 3.0, 2.8, facecolor="#f1c40f", alpha=0.85))
ax_vis.text(bx, 2.3, "BASE LOAD (45A)", color="#c9d1d9", fontsize=8, fontweight="bold", ha="center")

ev_xs = [30, 49, 68, 87]
ev_names = ["EV1 (Fixed)", "EV2 (Test)", "EV3 (Test)", "EV4 (Controlled)"]
car_colors = ["#1f6feb", "#8957e5", "#d29922", "#00b4d8"]
ev_elements = []

for i, x in enumerate(ev_xs):
    ax_vis.add_patch(patches.Rectangle((x - 7.5, 3.5), 15, 22.5, facecolor="#0d1117",
                                       edgecolor="#30363d", linestyle="--", linewidth=1.2))
    line_p, = ax_vis.plot([x - 4.8, x - 4.8], [38, 24], color="#3fb950", linewidth=2.4)
    dot_p, = ax_vis.plot([x - 4.8], [31], marker="o", markersize=5.5, color="#ffffff", zorder=8)

    pedestal = patches.FancyBboxPatch((x - 6.6, 15.5), 3.6, 8.0, boxstyle="round,pad=0.3",
                                      facecolor="#21262d", edgecolor="#3fb950", linewidth=1.6)
    ax_vis.add_patch(pedestal)
    ped_led = patches.Rectangle((x - 6.0, 21.8), 2.4, 1.0, facecolor="#3fb950")
    ax_vis.add_patch(ped_led)
    ax_vis.text(x - 4.8, 18.8, "22\nkW", color="#c9d1d9", fontsize=6.5, fontweight="bold", ha="center", va="center")

    cable_x = np.linspace(x - 3.0, x - 0.5, 20)
    cable_y = 17.5 - 2.0 * np.sin(np.linspace(0, np.pi, 20))
    cable_line, = ax_vis.plot(cable_x, cable_y, color="#3fb950", linewidth=2.2)

    car_body = patches.FancyBboxPatch((x - 0.5, 6.2), 6.5, 14.5, boxstyle="round,pad=0.6",
                                      facecolor=car_colors[i], edgecolor="#f0f6fc", linewidth=1.2, zorder=4)
    windshield = patches.Polygon([[x + 0.3, 16.5], [x + 5.2, 16.5], [x + 4.6, 14.2], [x + 0.9, 14.2]],
                                 facecolor="#0d1117", edgecolor="#58a6ff", linewidth=0.8, zorder=5)
    rear_glass = patches.Polygon([[x + 0.9, 9.8], [x + 4.6, 9.8], [x + 5.0, 7.8], [x + 0.5, 7.8]],
                                 facecolor="#0d1117", edgecolor="#58a6ff", linewidth=0.8, zorder=5)
    headlight_l = patches.Rectangle((x + 0.2, 20.4), 1.4, 0.7, facecolor="#fff3b0", zorder=6)
    headlight_r = patches.Rectangle((x + 3.9, 20.4), 1.4, 0.7, facecolor="#fff3b0", zorder=6)
    bat_bar = patches.Rectangle((x + 1.2, 11.4), 3.1, 1.4, facecolor="#3fb950", edgecolor="white", linewidth=0.6, zorder=6)

    for p in [car_body, windshield, rear_glass, headlight_l, headlight_r, bat_bar]:
        ax_vis.add_patch(p)

    ax_vis.text(x, 1.6, ev_names[i], color="#c9d1d9", fontsize=8, fontweight="bold", ha="center")
    st_txt = ax_vis.text(x + 2.7, 23.6, "CHARGING", color="#3fb950", fontsize=7.5, fontweight="bold", ha="center")

    ev_elements.append({
        "line": line_p, "dot": dot_p, "pedestal": pedestal, "led": ped_led,
        "cable": cable_line, "st_txt": st_txt, "x_line": x - 4.8,
        "car_parts": [car_body, windshield, rear_glass, headlight_l, headlight_r, bat_bar],
        "bat_bar": bat_bar
    })

breaker_box = patches.Rectangle((87 - 7.3, 29.5), 5.0, 3.8, facecolor="#1b3a2b",
                                edgecolor="#3fb950", linewidth=1.8, zorder=9)
ax_vis.add_patch(breaker_box)
breaker_txt = ax_vis.text(87 - 4.8, 31.4, "K4:ON", color="white", fontsize=7.2,
                          fontweight="bold", ha="center", va="center", zorder=10)

def set_ev_visual(ev_obj, parked, charging, cut_off=False, flow_y=31):
    for part in ev_obj["car_parts"]:
        part.set_visible(parked)

    if charging:
        ev_obj["line"].set_color("#3fb950")
        ev_obj["line"].set_linestyle("-")
        ev_obj["dot"].set_visible(True)
        ev_obj["dot"].set_data([ev_obj["x_line"]], [flow_y])
        ev_obj["pedestal"].set_edgecolor("#3fb950")
        ev_obj["led"].set_facecolor("#3fb950")
        ev_obj["cable"].set_visible(True)
        ev_obj["cable"].set_color("#3fb950")
        ev_obj["cable"].set_linestyle("-")
        ev_obj["bat_bar"].set_facecolor("#3fb950")
        ev_obj["st_txt"].set_text("CHARGING")
        ev_obj["st_txt"].set_color("#3fb950")
    elif cut_off:
        ev_obj["line"].set_color("#f85149")
        ev_obj["line"].set_linestyle(":")
        ev_obj["dot"].set_visible(False)
        ev_obj["pedestal"].set_edgecolor("#f85149")
        ev_obj["led"].set_facecolor("#f85149")
        ev_obj["cable"].set_visible(True)
        ev_obj["cable"].set_color("#f85149")
        ev_obj["cable"].set_linestyle("--")
        ev_obj["bat_bar"].set_facecolor("#f85149")
        ev_obj["st_txt"].set_text("CUT OFF!")
        ev_obj["st_txt"].set_color("#f85149")
    else:
        ev_obj["line"].set_color("#484f58")
        ev_obj["line"].set_linestyle("--")
        ev_obj["dot"].set_visible(False)
        ev_obj["pedestal"].set_edgecolor("#484f58")
        ev_obj["led"].set_facecolor("#484f58")
        ev_obj["cable"].set_visible(False)
        ev_obj["st_txt"].set_text("IDLE")
        ev_obj["st_txt"].set_color("#8b949e")

def update(frame):
    global t_data, i_data, v_data

    if state["paused"]:
        return line_i, line_v, info_text

    state["t_now"] += 0.1
    state["flow_phase"] = (state["flow_phase"] + 1.4) % 14.0
    flow_y = 38.0 - state["flow_phase"]

    target_i = I_base_load + I_ev_unit
    if state["ev2"]:
        target_i += I_ev_unit
    if state["ev3"]:
        target_i += I_ev_unit

    ev4_connected = (1 - state["Q"]) if state["smart_control"] else 1
    if ev4_connected:
        target_i += I_ev_unit

    state["i_rms"] = state["i_rms"] * 0.55 + target_i * 0.45 + np.random.normal(0, 0.35)

    S = 1 if state["i_rms"] > I_trip else 0
    R = 1 if state["i_rms"] < I_reset else 0
    if S == 1 and R == 0:
        state["Q"] = 1
    elif S == 0 and R == 1:
        state["Q"] = 0

    v_drop = np.sqrt(3) * state["i_rms"] * (R_trafo * 0.95 + X_trafo * 0.31)
    v_bus = V_ll_nom - v_drop
    load_pct = (state["i_rms"] / I_nom_trafo) * 100

    if load_pct > 100:
        trafo_box.set_facecolor("#5a1a1a")
        trafo_box.set_edgecolor("#f85149")
        trafo_txt.set_text(f"100 kVA TRAFO (34.5/0.4 kV)\nLoad: {load_pct:.1f}% | OVERLOAD!")
    elif load_pct > 88:
        trafo_box.set_facecolor("#4d3812")
        trafo_box.set_edgecolor("#f0883e")
        trafo_txt.set_text(f"100 kVA TRAFO (34.5/0.4 kV)\nLoad: {load_pct:.1f}% | WARNING")
    else:
        trafo_box.set_facecolor("#1b3a2b")
        trafo_box.set_edgecolor("#3fb950")
        trafo_txt.set_text(f"100 kVA TRAFO (34.5/0.4 kV)\nLoad: {load_pct:.1f}% | SAFE")

    set_ev_visual(ev_elements[0], parked=True, charging=True, flow_y=flow_y)
    set_ev_visual(ev_elements[1], parked=state["ev2"], charging=state["ev2"], flow_y=flow_y)
    set_ev_visual(ev_elements[2], parked=state["ev3"], charging=state["ev3"], flow_y=flow_y)
    set_ev_visual(ev_elements[3], parked=True, charging=bool(ev4_connected), cut_off=not bool(ev4_connected), flow_y=flow_y)

    if ev4_connected:
        breaker_box.set_facecolor("#1b3a2b")
        breaker_box.set_edgecolor("#3fb950")
        breaker_txt.set_text("K4:ON")
    else:
        breaker_box.set_facecolor("#5a1a1a")
        breaker_box.set_edgecolor("#f85149")
        breaker_txt.set_text("K4:OFF")

    t_data = np.roll(t_data, -1)
    i_data = np.roll(i_data, -1)
    v_data = np.roll(v_data, -1)
    t_data[-1], i_data[-1], v_data[-1] = state["t_now"], state["i_rms"], v_bus

    line_i.set_data(t_data, i_data)
    line_v.set_data(t_data, v_data)
    ax_i.set_xlim(t_data[0], t_data[-1])
    ax_v.set_xlim(t_data[0], t_data[-1])

    status = "OVERLOAD!" if load_pct > 100 else "SAFE"
    ev4_str = "CHARGING" if ev4_connected else "CUT OFF"
    info_text.set_text(
        f"TRAFO  : 100 kVA\n"
        f"CURRENT: {state['i_rms']:.1f} A\n"
        f"LOAD   : {load_pct:.1f}%\n"
        f"VOLTAGE: {v_bus:.1f} V\n"
        f"EV4    : {ev4_str}\n"
        f"STATUS : {status}"
    )
    info_text.set_color("#f85149" if load_pct > 100 else "#3fb950")

    return line_i, line_v, info_text

def print_static_summary():
    f = 50.0
    dt = 1e-4
    t = np.arange(0, 1.2, dt)
    N = len(t)
    w_size = int((1.0 / f) / dt)
    sin_wave = np.sqrt(2) * np.sin(2 * np.pi * f * t)

    def run_sim(controlled=True):
        i_inst, i_rms, v_bus = np.zeros(N), np.zeros(N), np.zeros(N)
        Q = 0
        for k in range(N):
            tk = t[k]
            active_i = I_base_load + I_ev_unit
            if 0.25 <= tk < 0.85:
                active_i += I_ev_unit
            if 0.50 <= tk < 0.85:
                active_i += I_ev_unit
            if (1 - Q) if controlled else 1:
                active_i += I_ev_unit

            i_inst[k] = active_i * (sin_wave[k] + 0.08 * np.sqrt(2) * np.sin(5 * 2 * np.pi * f * tk))
            if k >= w_size:
                i_rms[k] = np.sqrt(np.mean(i_inst[k - w_size:k] ** 2))
            elif k > 0:
                i_rms[k] = np.sqrt(np.mean(i_inst[:k] ** 2))

            v_bus[k] = V_ll_nom - np.sqrt(3) * i_rms[k] * (R_trafo * 0.95 + X_trafo * 0.31)
            S = 1 if i_rms[k] > I_trip else 0
            R = 1 if i_rms[k] < I_reset else 0
            if S == 1 and R == 0:
                Q = 1
            elif S == 0 and R == 1:
                Q = 0
        return i_rms, v_bus

    i_unc, v_unc = run_sim(controlled=False)
    i_con, v_con = run_sim(controlled=True)

    print("-" * 62)
    print(f"TRANSFORMER: 34.5kV / 400V, 100 kVA (Nominal Current: {I_nom_trafo:.1f} A)")
    print("-" * 62)
    print(f"{'Metric':<32} | {'Uncontrolled':<12} | {'Controlled':<11}")
    print("-" * 62)
    print(f"{'Maximum Current (A)':<32} | {np.max(i_unc):<12.1f} | {np.max(i_con):<11.1f}")
    print(f"{'Max. Transformer Load (%)':<32} | {(np.max(i_unc)/I_nom_trafo)*100:<12.1f} | {(np.max(i_con)/I_nom_trafo)*100:<11.1f}")
    print(f"{'Minimum Bus Voltage (V)':<32} | {np.min(v_unc):<12.1f} | {np.min(v_con):<11.1f}")
    print("-" * 62)

print_static_summary()

ani = FuncAnimation(fig, update, interval=100, blit=False, cache_frame_data=False)

mng = plt.get_current_fig_manager()
try:
    mng.window.state("zoomed")
except AttributeError:
    mng.window.showMaximized()
    
plt.show()