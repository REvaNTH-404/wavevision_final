import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

from operations import (
    time_scaling,
    amplitude_scaling,
    time_shifting,
    time_reversal,
    signal_addition,
    signal_multiplication
)

def generate_base_signal(t, amp=1, freq=1):
    return amp * np.sin(2 * np.pi * freq * t)

# --- F1 Racing / Speed Theme Colors ---
F1_BG = "#181818"
F1_PANEL = "#232323"
F1_ACCENT = "#e10600"
F1_LABEL = "#f4f4f4"
F1_ENTRY_BG = "#282828"
F1_SEPARATOR = F1_ACCENT  # Add this line after your other F1 color variables

st.set_page_config(page_title="WaveVision", layout="wide")

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@700&display=swap');
    .modern-title {{
        color: {F1_ACCENT};
        text-align: center;
        font-family: 'Montserrat', 'Segoe UI', 'Roboto', Arial, sans-serif;
        font-size: 3.5rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        margin: 0.5em 0 0.2em 0;
        line-height: 1.1;
    }}
    </style>
    <div style="background-color:{F1_BG};padding:0;margin:0">
        <h1 class="modern-title">
            🏎️ WAVE VISION 🏎️
        </h1>
    </div>
    """,
    unsafe_allow_html=True
)

with st.sidebar:
    # ...existing code...
    st.markdown(
        f"<div style='color:{F1_ACCENT};font-size:1.5rem;font-family:Arial Black;'>Signal 1</div>",
        unsafe_allow_html=True
    )
    sig_type = st.selectbox("Type", ["Sine", "Step", "Ramp", "Impulse", "Sawtooth"])
    amp = st.number_input("Amplitude 1", value=1.0, step=1.0, format="%.2f")
    freq = st.number_input("Frequency 1", value=1.0, step=1.0, format="%.2f")

    st.markdown(
        f"<div style='color:{F1_ACCENT};font-size:1.5rem;font-family:Arial Black;'>Discrete Signal</div>",
        unsafe_allow_html=True
    )
    is_discrete = st.checkbox("Discrete", value=False)
    num_samples = st.number_input("Samples", min_value=2, max_value=1000, value=20, step=1)

    st.markdown(
        f"<div style='color:{F1_ACCENT};font-size:1.5rem;font-family:Arial Black;'>Operations</div>",
        unsafe_allow_html=True
    )
    shift_param = st.slider("Time Shifting", -2.0, 2.0, 0.0, 0.01)
    scaling_param = st.slider("Time Scaling", 0.1, 3.0, 1.0, 0.01)
    amplitude_scaling_param = st.slider("Amplitude Scaling", 0.1, 3.0, 1.0, 0.01)

    st.markdown(
        f"<div style='color:{F1_ACCENT};font-size:1.5rem;font-family:Arial Black;'>Menu</div>",
        unsafe_allow_html=True
    )
    menu_ops = ["None", "Signal Addition", "Signal Multiplication", "Time Reversal"]
    menu_operation = st.selectbox("Operation", menu_ops)

    # Signal 2 controls
    if menu_operation in ["Signal Addition", "Signal Multiplication"]:
        st.markdown(
            f"<div style='color:{F1_ACCENT};font-size:1.2rem;font-family:Arial Black;'>Signal 2</div>",
            unsafe_allow_html=True
        )
        sig2_type = st.selectbox("Type 2", ["Sine", "Step", "Ramp", "Impulse", "Sawtooth"])
        amp2 = st.number_input("Amplitude 2", value=1.0, step=1.0, format="%.2f")
        freq2 = st.number_input("Frequency 2", value=1.0, step=1.0, format="%.2f")
        shift_param2 = st.slider("Time Shift 2", -2.0, 2.0, 0.0, 0.01)
        scaling_param2 = st.slider("Time Scaling 2", 0.1, 3.0, 1.0, 0.01)
        amplitude_scaling_param2 = st.slider("Amplitude Scaling 2", 0.1, 3.0, 1.0, 0.01)
        op_mode = None
    else:
        sig2_type = None
        amp2 = None
        freq2 = None
        shift_param2 = None
        scaling_param2 = None
        amplitude_scaling_param2 = None
        op_mode = None

    if menu_operation == "Time Reversal":
        reversal_target = st.selectbox("Reverse Target", ["Original", "Processed"])
    else:
        reversal_target = None

    if menu_operation in ["Signal Addition", "Signal Multiplication"]:
        reverse_signal1 = st.checkbox("Reverse Signal 1 (before operation)", value=False)
        reverse_signal2 = st.checkbox("Reverse Signal 2 (before operation)", value=False)
    else:
        reverse_signal1 = False
        reverse_signal2 = False

    # Controls for shifting and reversing the result (sum/product)
    if menu_operation in ["Signal Addition", "Signal Multiplication"]:
        st.markdown(f"<div style='color:{F1_ACCENT};font-size:1.2rem;font-family:Arial Black;'>Result Signal Controls</div>", unsafe_allow_html=True)
        result_shift = st.slider("Result Time Shift", -2.0, 2.0, 0.0, 0.01)
        result_reverse = st.checkbox("Time Reversal (Result)", value=False)
    else:
        result_shift = 0.0
        result_reverse = False

 # --- Signal Generation ---
# Use a fixed time window [0, 1] so frequency controls the number of cycles in the plot
t_input = np.linspace(0, 1, num_samples if is_discrete else 500)
def get_signal(t, amp, freq, sig_type):
    if sig_type == "Sine":
        return generate_base_signal(t, amp=amp, freq=freq)
    elif sig_type == "Step":
        return amp * np.heaviside(t, 1)
    elif sig_type == "Ramp":
        return amp * t
    elif sig_type == "Impulse":
        s = np.zeros_like(t)
        s[len(s)//2] = amp
        return s
    elif sig_type == "Sawtooth":
        return amp * (2 * (freq * t - np.floor(0.5 + freq * t)))
    else:
        return generate_base_signal(t, amp=amp, freq=freq)

# --- Signal 1 (original and processed) ---
s_input = get_signal(t_input, amp, freq, sig_type)
t_processed, s_processed = t_input, s_input
t_processed, s_processed = time_shifting(t_processed, s_processed, shift_param)
t_processed, s_processed = time_scaling(t_processed, s_processed, scaling_param)
t_processed, s_processed = t_processed, amplitude_scaling(s_processed, amplitude_scaling_param)

# --- Apply time reversal if selected ---
if reverse_signal1:
    t_input_rev, s_input_rev = time_reversal(t_input, s_input)
    t_processed_rev, s_processed_rev = time_reversal(t_processed, s_processed)
else:
    t_input_rev, s_input_rev = t_input, s_input
    t_processed_rev, s_processed_rev = t_processed, s_processed

# --- Signal 2 (if needed) ---
if menu_operation in ["Signal Addition", "Signal Multiplication"]:
    s2 = get_signal(t_input, amp2, freq2, sig2_type)
    t2, s2 = time_shifting(t_input, s2, shift_param2)
    t2, s2 = time_scaling(t2, s2, scaling_param2)
    t2, s2 = t2, amplitude_scaling(s2, amplitude_scaling_param2)
    t2_processed, s2_processed = t2, s2
    # Also keep original signal 2 (before processing)
    t2_original = t_input
    s2_original = get_signal(t_input, amp2, freq2, sig2_type)
    # --- Apply time reversal if selected ---
    if reverse_signal2:
        t2_original_rev, s2_original_rev = time_reversal(t2_original, s2_original)
        t2_processed_rev, s2_processed_rev = time_reversal(t2_processed, s2_processed)
    else:
        t2_original_rev, s2_original_rev = t2_original, s2_original
        t2_processed_rev, s2_processed_rev = t2_processed, s2_processed
else:
    t2, s2 = None, None
    t2_processed, s2_processed = None, None
    t2_original, s2_original = None, None
    t2_original_rev, s2_original_rev = None, None
    t2_processed_rev, s2_processed_rev = None, None

# --- Operations ---

t_sum, s_sum = None, None
t_mul, s_mul = None, None
if menu_operation == "Signal Addition":
    # Always use Processed Signal 1 + Processed Signal 2
    t1_use, s1_use = t_processed_rev, s_processed_rev
    t2_use, s2_use = t2_processed_rev, s2_processed_rev
    min_len = min(len(s1_use), len(s2_use))
    t_sum = t1_use[:min_len]
    s_sum = signal_addition(s1_use, s2_use)
    # Apply result shift and reversal
    t_sum_shifted, s_sum_shifted = time_shifting(t_sum, s_sum, result_shift)
    if result_reverse:
        t_sum_final, s_sum_final = time_reversal(t_sum_shifted, s_sum_shifted)
    else:
        t_sum_final, s_sum_final = t_sum_shifted, s_sum_shifted
elif menu_operation == "Signal Multiplication":
    # Always use Processed Signal 1 × Processed Signal 2
    t1_use, s1_use = t_processed_rev, s_processed_rev
    t2_use, s2_use = t2_processed_rev, s2_processed_rev
    min_len = min(len(s1_use), len(s2_use))
    t_mul = t1_use[:min_len]
    s_mul = signal_multiplication(s1_use, s2_use)
    # Apply result shift and reversal
    t_mul_shifted, s_mul_shifted = time_shifting(t_mul, s_mul, result_shift)
    if result_reverse:
        t_mul_final, s_mul_final = time_reversal(t_mul_shifted, s_mul_shifted)
    else:
        t_mul_final, s_mul_final = t_mul_shifted, s_mul_shifted


# --- Plotting ---
fig, ax = plt.subplots(facecolor=F1_BG)
ax.set_facecolor(F1_BG)
color_original = "#e10600"
color_processed = "#00e1d2"
color_signal2 = "#f7c873"
color_sum = "#6a7fdb"
color_product = "#ff7f50"
color_reversed = "#ff00ff"

# --- Time Reversal mode: define t_rev, s_rev for plotting and axes ---
t_rev, s_rev = None, None
if menu_operation == "Time Reversal":
    if 'reversal_target' in locals() and reversal_target == "Original":
        t_rev, s_rev = t_input_rev, s_input_rev
    elif 'reversal_target' in locals() and reversal_target == "Processed":
        t_rev, s_rev = t_processed_rev, s_processed_rev

ax.axhline(0, color=F1_SEPARATOR, linewidth=1)
ax.axvline(0, color=F1_SEPARATOR, linewidth=1)

# --- Only show signals involved in the selected operation mode ---
    # ...existing code...
if menu_operation == "Signal Addition" and t_sum is not None and s_sum is not None:
    # Show only the two signals being summed and the sum (with shift/reversal)
    if is_discrete:
        ax.stem(t1_use[:min_len], s1_use[:min_len], linefmt=color_processed, markerfmt="o", basefmt=" ", label="Signal 1")
        ax.stem(t2_use[:min_len], s2_use[:min_len], linefmt=color_signal2, markerfmt="o", basefmt=" ", label="Signal 2")
        ax.stem(t_sum_final, s_sum_final, linefmt=color_sum, markerfmt="o", basefmt=" ", label="Sum")
    else:
        ax.plot(t1_use[:min_len], s1_use[:min_len], label="Signal 1", color=color_processed, linestyle="--", linewidth=2)
        ax.plot(t2_use[:min_len], s2_use[:min_len], label="Signal 2", color=color_signal2, linestyle="--", linewidth=2)
        ax.plot(t_sum_final, s_sum_final, label="Sum", color=color_sum, linewidth=2)
elif menu_operation == "Signal Multiplication" and t_mul is not None and s_mul is not None:
    # Show only the two signals being multiplied and the product (with shift/reversal)
    if is_discrete:
        ax.stem(t1_use[:min_len], s1_use[:min_len], linefmt=color_processed, markerfmt="o", basefmt=" ", label="Signal 1")
        ax.stem(t2_use[:min_len], s2_use[:min_len], linefmt=color_signal2, markerfmt="o", basefmt=" ", label="Signal 2")
        ax.stem(t_mul_final, s_mul_final, linefmt=color_product, markerfmt="o", basefmt=" ", label="Product")
    else:
        ax.plot(t1_use[:min_len], s1_use[:min_len], label="Signal 1", color=color_processed, linestyle="--", linewidth=2)
        ax.plot(t2_use[:min_len], s2_use[:min_len], label="Signal 2", color=color_signal2, linestyle="--", linewidth=2)
        ax.plot(t_mul_final, s_mul_final, label="Product", color=color_product, linewidth=2)
elif menu_operation == "Time Reversal" and t_rev is not None and s_rev is not None:
    # Show only the reversed signal
    if is_discrete:
        ax.stem(t_rev, s_rev, linefmt=color_reversed, markerfmt="o", basefmt=" ", label="Reversed")
    else:
        ax.plot(t_rev, s_rev, label="Reversed", color=color_reversed, linewidth=2)
elif menu_operation == "None":
    # Show only original and processed
    if is_discrete:
        ax.stem(t_input, s_input, linefmt=color_original, markerfmt="o", basefmt=" ", label="Original")
        ax.stem(t_processed, s_processed, linefmt=color_processed, markerfmt="o", basefmt=" ", label="Processed")
    else:
        ax.plot(t_input, s_input, label="Original", color=color_original, linestyle="--", linewidth=2)
        ax.plot(t_processed, s_processed, label="Processed", color=color_processed, linewidth=2)

ax.legend(facecolor=F1_PANEL, labelcolor=F1_LABEL, edgecolor=F1_ACCENT)
ax.grid(True, which='major', linestyle='-', color=F1_SEPARATOR, alpha=0.5)
ax.grid(True, which='minor', linestyle=':', color=F1_SEPARATOR, alpha=0.3)
ax.minorticks_on()
ax.set_xlabel("Time (t)", color=F1_LABEL)
ax.set_ylabel("Amplitude", color=F1_LABEL)


# --- Dynamic axes calculation ---
def get_dynamic_limits(*signals, margin_ratio=0.05):
    all_x = np.concatenate([s[0] for s in signals if s[0] is not None and s[1] is not None])
    all_y = np.concatenate([s[1] for s in signals if s[0] is not None and s[1] is not None])
    if all_x.size == 0 or all_y.size == 0:
        return [-2, 2], [-1, 1]
    x_min, x_max = np.min(all_x), np.max(all_x)
    y_min, y_max = np.min(all_y), np.max(all_y)
    x_margin = (x_max - x_min) * margin_ratio if x_max > x_min else 0.5
    y_margin = (y_max - y_min) * margin_ratio if y_max > y_min else 0.5
    return [x_min - x_margin, x_max + x_margin], [y_min - y_margin, y_max + y_margin]

# --- Dynamic x-axis calculation ---
def get_dynamic_xlim(*signals, margin_ratio=0.05):
    all_x = np.concatenate([s[0] for s in signals if s[0] is not None and s[1] is not None])
    if all_x.size == 0:
        return [0, 1]
    x_min, x_max = np.min(all_x), np.max(all_x)
    x_margin = (x_max - x_min) * margin_ratio if x_max > x_min else 0.5
    return [x_min - x_margin, x_max + x_margin]

# Calculate dynamic xlim for the current operation
if menu_operation == "Signal Addition" and t_sum is not None and s_sum is not None:
    dyn_xlim = get_dynamic_xlim((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_sum_final, s_sum_final))
elif menu_operation == "Signal Multiplication" and t_mul is not None and s_mul is not None:
    dyn_xlim = get_dynamic_xlim((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_mul_final, s_mul_final))
elif menu_operation == "Time Reversal" and 't_rev' in locals() and t_rev is not None and s_rev is not None:
    dyn_xlim = get_dynamic_xlim((t_rev, s_rev))
elif menu_operation == "None":
    dyn_xlim = get_dynamic_xlim((t_input, s_input), (t_processed, s_processed))
else:
    dyn_xlim = list(ax.get_xlim())

ax.tick_params(colors=F1_LABEL)
fig.tight_layout()

# --- Zoom and Reset Zoom controls ---
col1, col2, col3 = st.columns(3)
with col1:
    zoom_in = st.button("Zoom In")
with col2:
    zoom_out = st.button("Zoom Out")
with col3:
    reset_zoom = st.button("Reset Zoom")

# --- Only keep Reset Plot button ---


# --- Only y-axis is dynamic, x-axis is always [0, 1] ---
    # ...existing code...
if menu_operation == "Signal Addition" and t_sum is not None and s_sum is not None:
    _, dyn_ylim = get_dynamic_limits((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_sum, s_sum))
elif menu_operation == "Signal Multiplication" and t_mul is not None and s_mul is not None:
    _, dyn_ylim = get_dynamic_limits((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_mul, s_mul))
elif menu_operation == "Time Reversal" and 't_rev' in locals() and t_rev is not None and s_rev is not None:
    _, dyn_ylim = get_dynamic_limits((t_rev, s_rev))
elif menu_operation == "None":
    _, dyn_ylim = get_dynamic_limits((t_input, s_input), (t_processed, s_processed))
else:
    dyn_ylim = [ax.get_ylim()[0], ax.get_ylim()[1]]



# Set or reset ylim based on dynamic calculation
if "ylim" not in st.session_state or reset_zoom:
    st.session_state.ylim = dyn_ylim

# Zoom controls (only for y-axis)
if zoom_in:
    ymid = sum(st.session_state.ylim) / 2
    yspan = (st.session_state.ylim[1] - st.session_state.ylim[0]) / 4
    st.session_state.ylim = [ymid - yspan, ymid + yspan]
if zoom_out:
    ymid = sum(st.session_state.ylim) / 2
    yspan = (st.session_state.ylim[1] - st.session_state.ylim[0])
    st.session_state.ylim = [ymid - yspan, ymid + yspan]

ax.set_xlim(dyn_xlim)
ax.set_ylim(st.session_state.ylim)
fig.tight_layout()
st.pyplot(fig, use_container_width=True)

# --- Dynamic x-axis calculation (like y-axis) ---
def get_dynamic_xlim(*signals, margin_ratio=0.05):
    all_x = np.concatenate([s[0] for s in signals if s[0] is not None and s[1] is not None])
    if all_x.size == 0:
        return [0, 1]
    x_min, x_max = np.min(all_x), np.max(all_x)
    x_margin = (x_max - x_min) * margin_ratio if x_max > x_min else 0.5
    return [x_min - x_margin, x_max + x_margin]

# Calculate dynamic xlim for the current operation
if menu_operation == "Signal Addition" and t_sum is not None and s_sum is not None:
    dyn_xlim = get_dynamic_xlim((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_sum, s_sum))
elif menu_operation == "Signal Multiplication" and t_mul is not None and s_mul is not None:
    dyn_xlim = get_dynamic_xlim((t1_use[:min_len], s1_use[:min_len]), (t2_use[:min_len], s2_use[:min_len]), (t_mul, s_mul))
elif menu_operation == "Time Reversal" and 't_rev' in locals() and t_rev is not None and s_rev is not None:
    dyn_xlim = get_dynamic_xlim((t_rev, s_rev))
elif menu_operation == "None":
    dyn_xlim = get_dynamic_xlim((t_input, s_input), (t_processed, s_processed))
else:
    dyn_xlim = list(ax.get_xlim())


ax.set_xlim(st.session_state.xlim)
ax.set_ylim(st.session_state.ylim)
fig.tight_layout()
st.pyplot(fig, use_container_width=True)


