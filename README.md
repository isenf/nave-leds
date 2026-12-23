# Nave Leds - Escape Room UTFPR-CP

LED controller and simulator for the Nave LEDs Escape Room project at UTFPR-CP.

The repository contains two main components:

Here's the updated README.md:
markdown

# Nave Leds — Escape Room (UTFPR-CP)

LED controller and simulator for the Nave Escape Room project at UTFPR-CP.

The repository contains two main components:

- **`src/nave_leds` (Python simulator)**:  a `uv`-managed Python package that simulates the LED strips, allowing the escape room logic to be developed and tested without physical hardware.
- **`arduino/` (firmware)**: Arduino/ESP sketches that run on the microcontroller:
  - `nave_test_strips`: test and mapping sketch for the LED strips
  - `nave_leds`: arrow directions display
  - `snake_game`:  snake game

## Wokwi Simulations

You can preview the firmware behavior directly in the browser:

| Sketch | Link |
| --- | --- |
| Arrow directions | https://wokwi.com/projects/469203354299626497 |
| Snake game | https://wokwi.com/projects/483994289461746689 |


## Prerequisites

Before you begin, make sure you have [uv](https://docs.astral.sh/uv/) installed. `uv` is a Python package and environment manager that automatically downloads and manages the correct Python version for this project.

### Installing `uv`

If you don't have `uv` installed, you can install it using the following methods:

Linux/MacOS:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Or via pip:
```bash
pip install uv
```

## Setup and Environment Configuration

1. **Clone the repository:**

```bash
git clone git@github.com:isenf/nave-leds.git
cd nave-leds
```

2. **Create the virtual environment and install dependencies:**

```bash
uv sync
```

3. **Activate the virtual environment (optional):**

For Linux/macOS:
```bash
source .venv/bin/activate
```

For Windows:
```cmd
.venv\Scripts\activate.bat
```

## Running the Python with uv

```bash
uv run nave_leds
```

## Flashing the Firmware
The sketches under `arduino/` can be built and uploaded with the Arduino IDE. Check the `config.h` files for pinout and library requirements.
