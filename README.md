# AI25
Collection of python chatbots
# Automotive AI Suite - User Manual & Technical Report

## Table of Contents
1. [Overview](#overview)
2. [Getting Started](#getting-started)
3. [Module Directory](#module-directory)
4. [Architecture](#architecture)
5. [System Features](#system-features)
6. [Troubleshooting](#troubleshooting)

---

## Overview

**Automotive AI Suite** is an integrated Python GUI application that bundles 10 automotive AI modules into a unified, user-friendly dashboard. Each module runs independently while maintaining seamless I/O integration through the main GUI interface.

### Key Features
- Dark-themed, responsive Tkinter GUI (1600×900)
- Thread-safe module execution with I/O redirection
- Configurable parameters via JSON config files
- Real-time statistics and performance tracking
- Interactive gameplay and simulation modules
- Data-driven analysis and visualization

---

## Getting Started

### Prerequisites
- **Python 3.13+**
- Required packages: `tkinter`, `pandas`, `scikit-learn`, `matplotlib`, `PyPDF2`, `nltk`, `turtle`

### Installation
```bash
pip install -r requirements.txt
python main.py
```

### Running the Application
1. Launch `main.py` - the GUI window opens
2. Select a module from the left panel by clicking its button
3. Module output appears in the right panel
4. Use the input field to send responses when prompted
5. Press ESC in turtle-based modules (carSnake, raceCar) to exit

---

## Module Directory

| # | Module Name | Type | Description |
|---|---|---|---|
| 1 | **Autobot** | Interactive | Automotive troubleshooting chatbot with decision trees |
| 2 | **CorneringBot** | Interactive | Diagnoses vehicle cornering performance issues |
| 3 | **Cruise Control** | Interactive | Simulates cruise control system with speed adjustments |
| 4 | **Car Recommender** | Interactive | Recommends vehicles based on user preferences |
| 5 | **KNN Regressor** | Interactive | K-Nearest Neighbors for MPG prediction |
| 6 | **Analyst** | Automated | PDF sentiment analysis with word clouds |
| 7 | **carSnake** | Game/Sim | Autonomous car obstacle avoidance simulator |
| 8 | **raceCar** | Game/Sim | Racing car simulation game |
| 9 | **Chess** | Automated Game | Chess game simulation (AI vs AI with blitz time control) |
| 10 | **AI car training game** | Automated Game | Stochastic decision-making under uncertainty |

### Module Types
- **Interactive**: Text-based dialogue with user input and responses
- **Automated**: Runs without user input (AI agents or automated algorithms)
- **Game/Sim**: Opens turtle graphics window for visualization

---

## Architecture

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    AUTOMOTIVE AI SUITE                           │
│                    (main.py - AutoAISuite)                       │
└─────────────────────────────────────────────────────────────────┘
                              ▲
                              │
                ┌─────────────┼─────────────┐
                │             │             │
                ▼             ▼             ▼
        ┌────────────┐  ┌─────────────┐  ┌──────────────┐
        │   GUI      │  │  Threading  │  │  I/O Queue   │
        │   Layer    │  │  Manager    │  │  System      │
        └────────────┘  └─────────────┘  └──────────────┘
                │             │             │
         ┌──────┴─────────────┼─────────────┴──────┐
         │                    │                    │
         ▼                    ▼                    ▼
    ┌─────────────┐   ┌─────────────┐   ┌──────────────┐
    │   Display   │   │   Executor  │   │   Monkey-    │
    │   Output    │   │   Threads   │   │   Patching   │
    │   (Widget)  │   │   (Daemon)  │   │   (Builtins) │
    └─────────────┘   └─────────────┘   └──────────────┘
         │                    │                    │
         └────────────────────┼────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
                    ▼                   ▼
            ┌──────────────┐   ┌──────────────┐
            │   MODULES    │   │  CONFIG      │
            │  (10 active) │   │   FILES      │
            └──────────────┘   └──────────────┘
```

### Data Flow: Module Execution

```
User Clicks Module Button
         │
         ▼
┌──────────────────────────────────────┐
│ run_moduleX() launches                │
│ - Clears output display              │
│ - Spawns daemon thread               │
└──────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────┐
│ Thread Target Function                │
│ - Import module                       │
│ - Create input queue                  │
│ - Monkey-patch print/input            │
└──────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────┐
│ Module Execution                      │
│ print() → _module_print() → GUI       │
│ input()  → _module_input() → Queue    │
└──────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────┐
│ User Input Flow                       │
│ User types in input field             │
│ → send_input() processes              │
│ → Puts string in module_input_queue   │
│ → Module's input() call unblocks      │
└──────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────┐
│ GUI Event Processing                  │
│ process_gui_event_queue() on main     │
│ thread (called every 100ms via        │
│ root.after())                         │
└──────────────────────────────────────┘
```

### Thread Safety Implementation

The application uses a **queue-based cross-thread communication pattern**:

```
Background Thread              Main Thread (GUI Loop)
      │                              │
      │  schedule_gui(func, args)    │
      ├─────────────────────────────>│
      │  (puts in gui_event_queue)   │
      │                              │
      │                         process_gui_event_queue()
      │                              │
      │                              ├─ get_nowait() from queue
      │                              ├─ Execute func(*args)
      │                              ├─ Reschedule in 100ms
      │                              │
      │  (display updates safely)    │
      │<─────────────────────────────┤
```

---

## System Features

### 1. **GUI Components**
- **Header**: Title and branding
- **Left Panel (300px)**: Scrollable module button list with descriptions
- **Right Panel**: Output display (ScrolledText, 25 lines visible)
- **Input Area**: Text entry + Send button + Clear button
- **Mousewheel Support**: Scroll through module list easily

### 2. **Thread-Safe I/O Routing**

All modules use monkey-patching for seamless GUI integration (would have used different
methods if this collection was planned from the start):

```python
# Before module execution:
chatmod.print = _module_print        # Routes print() to GUI
chatmod.input = _module_input        # Captures input from GUI queue

# Result: Module code unchanged, but all I/O uses GUI
```

### 3. **Interactive Module Pattern (Modules 1-6, 9, 10)**

These modules use full GUI integration with threading:
- Spawn daemon thread for module execution
- Create `queue.Queue()` for input buffering
- Monkey-patch print/input before module launch
- Display all output in GUI text widget
- Accept user input via GUI input field
- Modules 9 & 10 run fully automated without user input

### 4. **Subprocess Module Pattern (Modules 7-8)**

These modules use `subprocess.run()` for safety:
- Runs as separate Python process
- Opens own windows (turtle graphics)
- Captures stdout for logging
- Timeout protection (30s)

### 5. **Module Discovery & Registration**

Modules are defined in a dictionary:
```python
self.modules = {
    "Autobot": {"file": "chatbotAuto_rev2.py", "function": self.run_chatbotAuto_rev2, ...},
    "CorneringBot": {...},
    ...
}
```

GUI buttons auto-generate from this dictionary at startup.

---

## System Features (Page 2)

### 6. **Configuration Management**

Some modules support JSON config files:
- `carSnake_config.json`: Autonomous car parameters
- Loads custom settings without code modification
- Fallback to defaults if file missing

### 7. **Error Handling**

- Try-catch blocks in all launcher methods
- Errors printed to GUI output area
- Module cleanup on exception (queue reset)
- Graceful fallback for missing files

### 8. **Performance Considerations**

- **FPS Control**: Most simulations run at 30 FPS
- **Event Queue**: Processes GUI events every 100ms
- **Daemon Threads**: Exit when main window closes
- **Memory**: Dynamic obstacle management (spawn/despawn)

---

## Troubleshooting

### Issue: Module prints to terminal instead of GUI
**Solution**: Module likely has module-level code that runs on import. Refactor into a `main_menu()` function and call it after monkey-patching.

### Issue: GUI freezes when running module
**Solution**: Module is running on main thread. Ensure launcher uses `threading.Thread(target=thread_target, daemon=True).start()`.

### Issue: Input prompts appear twice
**Solution**: Prompt is printed AND shown in input field. This is expected behavior. Only one input per prompt.

### Issue: Turtle graphics window doesn't appear
**Solution**: carSnake/raceCar open separate windows. Check taskbar or bring to foreground. Press ESC to close.

### Issue: "No module named X" error
**Solution**: 
1. Check module file exists in `modules/` folder
2. Verify filename case sensitivity (e.g., `kNNreg.py` not `knnreg.py`)
3. Ensure module in `__init__.py` is imported or accessible

### Issue: Application won't start
**Solution**:
1. Check Python 3.13+ installed: `python --version`
2. Install dependencies: `pip install -r requirements.txt`
3. Verify main.py exists and not corrupted
4. Run from project root: `cd AI25 && python main.py`

### Issue: Data files not found (CSV, PDF, JSON)
**Solution**: Ensure files in `modules/` folder:
- `auto_mpg.csv` - KNN Regressor
- `carDB.csv` - Car Recommender
- `F1-Sustainability-Update.pdf` - Analyst
- `carSnake_config.json` - Optional carSnake settings

---
