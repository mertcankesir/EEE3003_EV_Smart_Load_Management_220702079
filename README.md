# ⚡ EV Charging Grid Stress and Smart Load Management Simulation (TR 400V / 50 Hz)

An EV Charging Grid Stress and S-R Flip Flop Hysteresis Controlled Smart Load Shedding Simulation, using the Python programming language and tailored to Turkish low voltage distribution grid standards (**3-Phase 400V / 50Hz**, **34.5kV / 0.4kV - 100kVA**).

The present project illustrates the load created due to connection of many 22 kW AC charging stations for electric vehicles in parallel with the distribution transformer, the 400V voltage drop on the busbar, and also explains how the intelligent control system safeguards the transformer, along with a **working SCADA interface**, **comparison summary**, and **technical report**.

---

## 🎯 Project Features

- **Turkish Grid Standard:** 34.5 kV / 0.4 kV, 100 kVA (Rated Current ≈ 144.3 A, uk = 4%) distribution transformer and 50 Hz grid configuration.
- **Load Profile:** 45 A building base load + 4 parallel **22 kW (~32 A) 3-phase** AC EV charging stations.
- **S-R Flip-Flop Hysteresis Control Strategy:**
  - **Threshold Shedding Point:** When the RMS current becomes higher than **135 A**, the non-priority charging station (**EV4**) will automatically be disconnected through the `K4` switch.
  - **Threshold Restoration Point:** When the RMS current is less than **105 A**, EV4 is automatically reconnected (to avoid chattering).
- **Live Interactive SCADA Screen:**
  - Live animated simulation of energy flow from the transformer to the parked electric vehicles using 22 kW charging pedestals and charging cables.
  - **Control Station Panel:** Plug/unplug `EV2` and `EV3` cars in real-time and enable/disable the **Smart Control** system.
  - **Pause / Resume (PAUSE / RESUME):** Stop the simulation at any moment in order to have a close look.
  - **Mouse Over Value Reader:** Put your mouse over the current and voltage graphs to see exact **Time (s), Current (A) and Voltage (V)** at this particular moment.
  - **Terminal Automatically Printed Table + Fullscreen Mode:** When starting, an uncontrolled/controlled table is automatically printed to the terminal and then the SCADA screen opens in fullscreen mode.

---

## 🖼️ Screenshots and Diagrams

### 1. Single-Line Diagram of the Distribution System
![Single-Line Diagram](images/Figure_1.png)

### 2. Smart Load-Shedding Control Block Diagram
![Control Block Diagram](images/Figure_2.png)

### 3. Uncontrolled vs. Controlled Simulation Results
![Simulation Result Chart](images/Figure_3.png)

### 4. Live Interactive SCADA Interface
![Live SCADA Interface](images/Figure_4.png)

---

## 🏗️ System Architecture and Control Logic

```mermaid
graph TD
    A["34.5 kV MV Grid (50 Hz)"] --> B["100 kVA Distribution Transformer (34.5 / 0.4 kV)"]
    B --> C["400V 3-Phase Main Busbar"]
    C --> D["Base Load (45 A)"]
    C --> E["EV1 - Fixed (22 kW)"]
    C --> F["EV2 - Test (22 kW)"]
    C --> G["EV3 - Test (22 kW)"]
    C --> H["K4 Smart Breaker"] --> I["EV4 - Controlled (22 kW)"]

    C -.->|"Current Transformer (CT)"| J["20 ms RMS Measurement"]
    J --> K{"I_rms > 135 A (Set)"}
    J --> L{"I_rms < 105 A (Reset)"}
    K --> M["S-R Flip-Flop"]
    L --> M
    M -.->|"!Q Control Signal"| H
```

---

## 📊 Simulation Comparison Summary

A comparison of the **Uncontrolled** and **Controlled** charging conditions created numerically by the program on execution in the terminal:

| Metric | Uncontrolled Charging | Controlled Charging (Smart Load Shedding) |
| :--- | :---: | :---: |
| **Transformer Nominal Current (100 kVA)** | 144.3 A | 144.3 A |
| **Maximum RMS Current** | **173.6 A** | **141.5 A** |
| **Maximum Transformer Loading** | **120.2% (Overload)** | **98.0% (Safe)** |
| **Minimum 400V Bus Voltage** | 389.7 V | 391.6 V |
| **EV4 Automatic Re-engagement** | None | Active (below 105 A) |

---

## 🚀 Installation and Operation

The following commands should be executed to load the required libraries and begin the simulation:

```bash
# 1. Install Python (skip if already installed)
winget install -e --id Python.Python.3.12   # Windows
# brew install python                       # macOS
# sudo apt install python3 python3-pip      # Linux

# 2. Install libraries and run ('python -m pip' prevents pip PATH errors)
python -m pip install numpy matplotlib
python ev_visual_station.py
```

---

## 📄 Technical Report and Video Demo

- 📄 **[Technical Project Report (PDF)](reports/EEE3003_Design_Project_Report.pdf)**
- ▶️ **[YouTube Video Demo](https://www.youtube.com/watch?v=4FqbbzQqTyQ&feature=youtu.be)**

---

## 👨‍💻 Developers

**Mert Can KEŞİR - 220702079**  
Electrical and Electronic Engineering Student | Muğla Sıtkı Koçman University

**Emirhan ÜZÜM - 230702007**  
Electrical and Electronic Engineering Student | Muğla Sıtkı Koçman University

**Emre ÇINAR - 220702078**  
Electrical and Electronic Engineering Student | Muğla Sıtkı Koçman University