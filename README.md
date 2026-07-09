# Linear Programming: Fleet Optimization Engine

## Title & Description
This project is an advanced operational research and mathematical optimization toolkit designed to solve complex fleet routing and resource allocation problems[cite: 4]. Utilizing Integer Linear Programming (ILP), the system identifies the absolute optimal configuration for vehicle dispatching, minimizing operational costs while strictly adhering to logical and physical constraints[cite: 4].

The project transitions from pure mathematical formulation to computational modeling using GNU MathProg (AMPL), backed by a custom Python automation suite to benchmark the solver's computational limits (NP-Hardness) under scaling workloads[cite: 4].

## Architecture & Technical Implementation

The repository is structured to separate theoretical formulation, declarative modeling, and empirical benchmarking[cite: 4]:

### 1. Mathematical Formulation & Modeling
* **Spreadsheet Prototyping (`parte-1/Modelo 1.ods`):** Initial constraint mapping, decision variable definition, and objective function design using spreadsheet solvers to validate the mathematical logic before coding[cite: 4].
* **GNU MathProg Implementation (`parte-2/*.mod`):** The core ILP models (`parte-2-1.mod`, `parte-2-2.mod`) abstract the business rules into linear equations. It separates the logical model from the data parameters (`.dat` files) for high reusability[cite: 4].

### 2. Data Generation & Automation
* **Procedural Data Generators (`gen-1.py`, `generador-2.py`):** Python scripts engineered to procedurally generate valid, randomized fleet data (`.dat` and `.in` files) at varying scales (e.g., $N=50$, $N=100$, $N=150$) to test the algorithm's performance bounds[cite: 4].
* **Benchmarking Harness (`tester_script.py`, `RUN_TESTS.bat`):** An automated pipeline that orchestrates the execution of the GLPK solver across hundreds of generated instances, capturing critical metrics such as execution time, optimal objective values, and memory usage[cite: 4].

### 3. Analytics & Academic Reporting
* **Performance Analytics (`test-results/`):** The Python suite outputs aggregated data into CSV files (`resultados-1-escalabilidad.csv`, `resultados-2-ruptura.csv`) and generates graphs (`.png`) analyzing the solver's time complexity, exponential scaling, and absolute breaking points ("ruptura")[cite: 4].
* **Typeset Documentation (`doc/typst/`):** A comprehensive, mathematically rigorous academic report built with Typst (`main.typ`, `uc3mreport.typ`), documenting the system architecture, constraint formulations, and empirical results[cite: 4].

## Tech Stack
* **Optimization Solver:** GNU Linear Programming Kit (GLPK) / MathProg[cite: 4].
* **Automation & Scripting:** Python 3 (`solver_utils.py`, `tester_script.py`)[cite: 4].
* **Typesetting:** Typst (Modern alternative to LaTeX for academic papers)[cite: 4].
* **Prototyping:** LibreOffice Calc (`.ods`)[cite: 4].

## Key Challenges & Learnings
1. **Linearizing Complex Constraints:** A primary challenge in ILP is translating "If-Then" logical conditions or variable multiplications into strictly linear relationships using the Big-M method and binary indicator variables[cite: 4].
2. **Computational Complexity (NP-Hardness):** Fleet optimization problems scale exponentially. Through rigorous testing (`resultados-1-escalabilidad-tiempo.png`), the project successfully identifies the exact threshold where the Branch-and-Bound algorithm transitions from solving in milliseconds to taking hours[cite: 4].
3. **Automated Pipeline Design:** Bridging the gap between a low-level CLI solver (GLPK) and modern Python analytics required building a robust standard output parser (`solver_utils.py`) to systematically extract and structure the mathematical results[cite: 4].

## Academic Context
This project was developed for the Computer Engineering degree at Universidad Carlos III de Madrid (UC3M)[cite: 4]. It has been mirrored and restructured as a public portfolio piece, demonstrating proficiency in Operations Research, Algorithmic Complexity, and Data-Driven Benchmarking.

## Installation & Usage

1. **Prerequisites:** 
Ensure you have Python 3 and the `glpk` solver installed on your system (`glpsol` command available in your PATH).

2. **Run a Single Optimization Instance:**
```bash
glpsol -m p1-522253-522100/parte-2/parte-2-1.mod -d p1-522253-522100/parte-2/ejemplo.dat

```

3. **Run the Automated Benchmark Suite:**

```bash
cd p1-522253-522100/parte-2/
python3 tester_script.py

```

*(Results and CSVs will be populated in the `test-results/` directory)*.

4. **Generate Test Data:**

```bash
python3 p1-522253-522100/parte-2/generador-1.py --size 100 --output test_100.dat

```
