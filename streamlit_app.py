import streamlit as st
import pandas as pd
import time
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


# --- Page Config ---
st.set_page_config(page_title="Superdense Coding Discovery", layout="wide", page_icon="⚛️")

# --- Sidebar Context ---
with st.sidebar:
    # st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/ce/Bloch_sphere.svg/500px-Bloch_sphere.svg.png", width=150) # Educational image of a qubit
    st.title("About the Protocol")
    st.write("""
    **Superdense coding** is a secure quantum communication protocol that demonstrates the power of entanglement. 
    
    It allows **Alice** to transmit two bits of classical information to **Bob** by physically transmitting only a single qubit.
    """)
    st.info("Requirement: Alice and Bob must pre-share a maximally entangled pair of qubits (a Bell state).")

# --- Main Content ---
st.title("⚛️ Superdense Coding Sandbox")
st.markdown("Explore how manipulating a single quantum bit can transmit a 2-bit classical message.")

# --- Tab Layout ---
tab1, tab2, tab3 = st.tabs(["🎮 The Interactive Protocol", "🧮 The Math Behind It", "🌍 Real-World Practicality"])

with tab1:
    col_encode, col_intercept = st.columns(2)
    
    with col_encode:
        st.subheader("Phase 1: Alice Encodes")
        st.write("Select the 2-bit message Alice wants to send to Bob:")
        
        # Modern radio buttons
        message = st.radio(
            "Target Message (b₁b₂):", 
            ["00", "01", "10", "11"],
            horizontal=True
        )
        
        if message == "00":
            st.success("Alice applies **Identity** (does nothing).")
        elif message == "01":
            st.success("Alice applies a **Pauli-X (Bit-flip)** gate.")
        elif message == "10":
            st.success("Alice applies a **Pauli-Z (Phase-flip)** gate.")
        else:
            st.success("Alice applies both **Pauli-X** and **Pauli-Z** gates.")

    with col_intercept:
        st.subheader("Phase 2: Transmission")
        st.write("Alice sends her single qubit to Bob through a fiber optic cable.")
        
        # Putting the eavesdropper in an eye-catching container
        with st.container(border=True):
            st.warning("Eavesdropper Simulation")
            eve_intercepts = st.toggle("Simulate Eve intercepting the qubit mid-transit")
            if eve_intercepts:
                st.error("🚨 **Alert:** Eve has intercepted and measured the qubit! Quantum state collapsed.")

    st.divider()

    # --- Qiskit Simulation Construction ---
    protocol = QuantumCircuit(2, 3)
    protocol.h(0)
    protocol.cx(0, 1)
    protocol.barrier(label="Entangled")

    if message == "01" or message == "11":
        protocol.x(0)
    if message == "10" or message == "11":
        protocol.z(0)
    protocol.barrier(label="Encoded")

    if eve_intercepts:
        protocol.measure(0, 2) 
        protocol.barrier(label="Intercepted")

    protocol.cx(0, 1)
    protocol.h(0)
    protocol.measure([0, 1], [0, 1]) 

    # --- Display Results ---
    st.header("Phase 3: Bob's Decoding & Measurement")
    
    col_circuit, col_results = st.columns([1.5, 1])

    with col_circuit:
        st.caption("Generated Quantum Circuit")
        fig_circuit = protocol.draw(output="mpl", style="clifford") # 'clifford' style is more colorful
        st.pyplot(fig_circuit)

    with col_results:
        # Add a spinner to simulate "computing" time
        with st.spinner('Running quantum simulation...'):
            time.sleep(0.5) # Slight delay for dramatic effect
            simulator = AerSimulator()
            compiled_circuit = transpile(protocol, simulator)
            job = simulator.run(compiled_circuit, shots=1024)
            counts = job.result().get_counts()
        
        clean_counts = {}
        for bitstring, count in counts.items():
            bob_bits = bitstring[1:] 
            clean_counts[f"{bob_bits}"] = count

        df_counts = pd.DataFrame(list(clean_counts.items()), columns=['Measurement', 'Count']).set_index('Measurement')
        
        # Make the chart pop based on success/failure
        chart_color = "#FF4B4B" if eve_intercepts else "#00CC96"
        st.bar_chart(df_counts, color=chart_color)

    # --- The Big Reveal (Metrics) ---
    st.divider()
    m1, m2, m3 = st.columns(3)
    
    with m1:
        st.metric(label="Alice Sent", value=message)
        
    with m2:
        if not eve_intercepts:
            st.metric(label="Bob Received", value=message, delta="100% Match")
        else:
            st.metric(label="Bob Received", value="Noise", delta="- Entanglement Broken", delta_color="inverse")

    with m3:
        if not eve_intercepts:
            st.success("✅ **Transmission Secure!**")
            st.toast('Message decoded successfully!', icon='🎉')
        else:
            st.error("❌ **Data Corrupted!**")

with tab2:
    st.header("The Math Behind the Magic")
    st.write("When Alice encodes her message, she transforms the shared entangled state into one of the four unique Bell states:")
    
    # Alice's Encoding Math
    if message == "00":
        st.latex(r"|\psi_{00}\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)")
    elif message == "01":
        st.latex(r"|\psi_{01}\rangle = (X \otimes I)\frac{1}{\sqrt{2}}(|00\rangle + |11\rangle) = \frac{1}{\sqrt{2}}(|10\rangle + |01\rangle)")
    elif message == "10":
        st.latex(r"|\psi_{10}\rangle = (Z \otimes I)\frac{1}{\sqrt{2}}(|00\rangle + |11\rangle) = \frac{1}{\sqrt{2}}(|00\rangle - |11\rangle)")
    else:
        st.latex(r"|\psi_{11}\rangle = (Z \otimes I)(X \otimes I)\frac{1}{\sqrt{2}}(|00\rangle + |11\rangle) = \frac{1}{\sqrt{2}}(|10\rangle - |01\rangle)")
        
    st.divider()

    # Bob's Decoding Math (Dynamically linked to user choice)
    st.subheader(f"Mathematical Breakdown of Bob's Decoding for '{message}'")
    st.write("To decode the message, Bob applies a **CNOT gate** (control = Alice's qubit, target = Bob's qubit) followed by a **Hadamard (H) gate** on Alice's qubit.")

    if message == "00":
        st.write("**1. Bob receives the state:**")
        st.latex(r"|\psi_{00}\rangle = \frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)")
        st.write("**2. Apply CNOT:**")
        st.latex(r"CNOT\left(\frac{1}{\sqrt{2}}(|00\rangle + |11\rangle)\right) = \frac{1}{\sqrt{2}}(|00\rangle + |10\rangle)")
        st.write("**3. Factor out Bob's qubit (qubit 2):**")
        st.latex(r"= \frac{1}{\sqrt{2}}(|0\rangle + |1\rangle) \otimes |0\rangle")
        st.write("**4. Apply H to Alice's qubit (qubit 1):**")
        st.latex(r"(H \otimes I)\left(\frac{1}{\sqrt{2}}(|0\rangle + |1\rangle) \otimes |0\rangle\right) = |0\rangle \otimes |0\rangle = |00\rangle")

    elif message == "01":
        st.write("**1. Bob receives the state:**")
        st.latex(r"|\psi_{01}\rangle = \frac{1}{\sqrt{2}}(|10\rangle + |01\rangle)")
        st.write("**2. Apply CNOT:**")
        st.latex(r"CNOT\left(\frac{1}{\sqrt{2}}(|10\rangle + |01\rangle)\right) = \frac{1}{\sqrt{2}}(|11\rangle + |01\rangle)")
        st.write("**3. Factor out Bob's qubit (qubit 2):**")
        st.latex(r"= \frac{1}{\sqrt{2}}(|1\rangle + |0\rangle) \otimes |1\rangle")
        st.write("**4. Apply H to Alice's qubit (qubit 1):**")
        st.latex(r"(H \otimes I)\left(\frac{1}{\sqrt{2}}(|0\rangle + |1\rangle) \otimes |1\rangle\right) = |0\rangle \otimes |1\rangle = |01\rangle")

    elif message == "10":
        st.write("**1. Bob receives the state:**")
        st.latex(r"|\psi_{10}\rangle = \frac{1}{\sqrt{2}}(|00\rangle - |11\rangle)")
        st.write("**2. Apply CNOT:**")
        st.latex(r"CNOT\left(\frac{1}{\sqrt{2}}(|00\rangle - |11\rangle)\right) = \frac{1}{\sqrt{2}}(|00\rangle - |10\rangle)")
        st.write("**3. Factor out Bob's qubit (qubit 2):**")
        st.latex(r"= \frac{1}{\sqrt{2}}(|0\rangle - |1\rangle) \otimes |0\rangle")
        st.write("**4. Apply H to Alice's qubit (qubit 1):**")
        st.latex(r"(H \otimes I)\left(\frac{1}{\sqrt{2}}(|0\rangle - |1\rangle) \otimes |0\rangle\right) = |1\rangle \otimes |0\rangle = |10\rangle")

    else:
        st.write("**1. Bob receives the state:**")
        st.latex(r"|\psi_{11}\rangle = \frac{1}{\sqrt{2}}(|10\rangle - |01\rangle)")
        st.write("**2. Apply CNOT:**")
        st.latex(r"CNOT\left(\frac{1}{\sqrt{2}}(|10\rangle - |01\rangle)\right) = \frac{1}{\sqrt{2}}(|11\rangle - |01\rangle)")
        st.write("**3. Factor out Bob's qubit (qubit 2):**")
        st.latex(r"= \frac{1}{\sqrt{2}}(|1\rangle - |0\rangle) \otimes |1\rangle = -\frac{1}{\sqrt{2}}(|0\rangle - |1\rangle) \otimes |1\rangle")
        st.write("**4. Apply H to Alice's qubit (qubit 1):**")
        st.latex(r"(H \otimes I)\left(-\frac{1}{\sqrt{2}}(|0\rangle - |1\rangle) \otimes |1\rangle\right) = -|1\rangle \otimes |1\rangle = -|11\rangle")
        
        st.info("**Note on Global Phase:** The resulting state is $-|11\\rangle$[cite: 78]. In quantum mechanics, this negative sign is a global phase[cite: 78]. When Bob measures the qubits in the computational basis, the probability of measuring 11 is the magnitude squared: $|-1|^2 = 1$[cite: 79]. The global phase disappears upon measurement, correctly yielding the bits $b_1=1, b_2=1$[cite: 79].")


with tab3:
    st.header("Real-World Practicality")
    
    # Use Expanders to keep the UI clean but informative
    with st.expander("🏆 Current Successes", expanded=True):
        st.write("Physicists have successfully executed superdense coding using various hardware, including early breakthroughs with trapped beryllium-9 ions in 2004, and achieving a 1.665-bit channel capacity using optical fibers in 2017.")
    
    with st.expander("🚧 Practical Hurdles"):
        st.markdown("""
        * **Pre-sharing Entanglement:** Distributing entangled particles over vast distances without breaking their delicate connection is incredibly difficult.
        * **Decoherence and Noise:** Environmental noise and natural loss in fiber optics easily degrade entanglement.
        * **Specialized Hardware:** Requires highly sensitive equipment kept at near-absolute zero or strictly isolated from the environment.
        """)
    
    with st.expander("🔒 Why the Effort is Worth It"):
        st.write("If an eavesdropper attempts to intercept the transmitted qubit, the very act of measuring it collapses its quantum state. This permanently alters the data and immediately alerts the sender and receiver that the channel has been compromised. This built-in physical security makes it highly promising for transmitting sensitive government and financial data.")