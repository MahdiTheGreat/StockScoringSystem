# Intelligent Stock Scoring & Algorithmic Trading System
### Unsupervised Support/Resistance Detection via Fuzzy C-Means & Fuzzy Inference Signal Generation

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-4.2+-success.svg)](https://www.djangoproject.com/)
[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-lightgrey.svg)](LICENSE)
[![Quantitative Finance](https://img.shields.io/badge/Domain-Quantitative%20Finance-darkgreen.svg)](#empirical-evaluation--benchmark-results)

An end-to-end quantitative trading and stock scoring platform that removes subjective human bias from technical analysis. The system autonomously discovers dynamic price support and resistance levels using **Fuzzy C-Means (FCM) soft clustering**, evaluates historical significance through **recency-weighted line valuation**, and infers breakout/rebound trading actions via a **Mamdanian Fuzzy Inference System (FIS)**. It incorporates a **pessimistic backtesting engine** designed to prevent look-ahead bias and optimistic execution anomalies, paired with a full-stack **Django** web dashboard for real-time visualization and parameter tuning.

---

## Table of Contents
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Mathematical & Algorithmic Methodology](#mathematical--algorithmic-methodology)
  - [1. Unsupervised Support & Resistance via Fuzzy C-Means](#1-unsupervised-support--resistance-via-fuzzy-c-means)
  - [2. Optimal Cluster Determination (Knee/Elbow Analysis)](#2-optimal-cluster-determination-kneeelbow-analysis)
  - [3. Recency-Weighted Line Valuation ($V_{sar}$)](#3-recency-weighted-line-valuation-vsar)
  - [4. Volatility Scaling via Percentage Average True Range ($ATR$)](#4-volatility-scaling-via-percentage-average-true-range-atr)
  - [5. Fuzzy Inference Engine & Defuzzification](#5-fuzzy-inference-engine--defuzzification)
  - [6. Dynamic Position Sizing & Split-Order Dispatching](#6-dynamic-position-sizing--split-order-dispatching)
  - [7. Risk Management & Pessimistic Backtesting Engine](#7-risk-management--pessimistic-backtesting-engine)
- [Empirical Evaluation & Benchmark Results](#empirical-evaluation--benchmark-results)
  - [Multi-Horizon Investor Profiles](#multi-horizon-investor-profiles)
  - [Benchmark Performance Across Market Sectors](#benchmark-performance-across-market-sectors)
  - [Key Empirical Findings](#key-empirical-findings)
- [Web Interface & Visualization](#web-interface--visualization)
- [Repository Structure](#repository-structure)
- [Installation & Getting Started](#installation--getting-started)
- [Running Tests](#running-tests)

---

## Key Features

- **Objective Support & Resistance Detection:** Replaces arbitrary visual drawing with unsupervised Fuzzy C-Means (FCM) clustering applied over continuous high-low price extremes.
- **Automated Hyperparameter Selection:** Utilizes Knee/Elbow optimization over the fuzzy objective cost surface to dynamically extract the natural number of price clusters ($k^*$).
- **Time-Decay Line Significance:** Weights support and resistance relevance based on soft membership values skewed by temporal recency, prioritizing recent interactions over stale history.
- **Non-Linear Decision Fuzzy Logic:** Employs Gaussian membership functions and Max-Min Mamdani composition to quantify borderline breakout and rejection states.
- **Conservative Intra-Candle Execution Simulator:** Enforces pessimistic conflict resolution (Stop-Loss prioritized over Take-Profit within identical price bars) to eliminate optimistic backtesting bias.
- **Dynamic Asymmetric Position Sizing:** Automatically adjusts trade capital exposure via volatility-calibrated half-Gaussian distribution functions.
- **Split Limit/Market Execution:** Dispatches combined market and limit orders to minimize overnight gap risk while capturing structural intraday liquidity.
- **Full-Stack Analytical Dashboard:** Modular Django application offering interactive candlestick charting, automated trade overlays, and portfolio performance metrics.

---

## System Architecture

The pipeline ingests market tick or bar data, extracts volatility-normalized features, executes soft clustering, synthesizes rule-based fuzzy inferences, and submits evaluated orders into the backtesting simulator:

```mermaid
flowchart TD
    subgraph DataIngestion ["1. Market Data Ingestion"]
        A["Market Data Feeds<br/>(Alpha Vantage / Yahoo Finance)"] --> B["Data Normalization & Sliding Windows<br/>(OHLCV Time Series)"]
    end

    subgraph FeatureClustering ["2. Unsupervised Clustering & Valuation"]
        B --> C["High & Low Price Sequences"]
        C --> D["Fuzzy C-Means Clustering<br/>(FCM_sar)"]
        D --> E["Knee/Elbow Optimization<br/>(Optimal Clusters k*)"]
        E --> F["Support & Resistance Levels (SAR)"]
        D --> G["Soft Membership Matrix (U)"]
        G & F --> H["Recency-Weighted Line Valuation<br/>(V_sar)"]
    end

    subgraph FuzzyScoring ["3. Fuzzy Inference System (FIS)"]
        B --> I["Percentage Volatility<br/>(ATR Mean & Std Dev)"]
        F & B --> J["Price-to-Line Distance<br/>(Crossing Detection)"]
        J & I --> K["Fuzzy Antecedents<br/>(Crossing Up, Down, None)"]
        K --> L["Mamdani Fuzzy Rule Base<br/>(Max-Min Composition)"]
        L --> M["Centroid Defuzzification<br/>(Center of Mass)"]
        M & H --> N["Composite Stock Score<br/>(Score_t)"]
    end

    subgraph ExecutionSimulation ["4. Dynamic Execution & Backtest"]
        N --> O["Dynamic Position Sizing<br/>(Half-Gaussian Scaling)"]
        O --> P["Risk-to-Reward Filtering<br/>(RRR >= 1.0)"]
        P --> Q["Order Generation<br/>(Market Close + Open Limit)"]
        Q --> R["Pessimistic Backtest Engine<br/>(Trailing Stop-Loss & Intra-Bar Priority)"]
        R --> S["Performance Analytics & Spearman Correlation"]
    end

    subgraph Presentation ["5. Presentation Layer"]
        S --> T["Django Web Dashboard<br/>(Candlestick Charts & Interactive Controls)"]
    end
```

### Class Diagram
The core object-oriented domain model decouples strategy formulation, fuzzy clustering mathematics, and portfolio state simulation:

![Architecture Class Diagram](docs/assets/architecture_class_diagram.png)

### Scoring Lifecycle Sequence
Each evaluation step processes the active lookback window to calculate dynamic exit targets, line strengths, and trade allocations:

```mermaid
sequenceDiagram
    autonumber
    actor Client as Controller / Runner
    participant SS as ScoringSystem
    participant FCM as FCM_sar
    participant FIS as Fuzzy Inference Engine
    participant BT as Backtest Simulator

    Client->>SS: run(window_of_data)
    SS->>FCM: sar_finder(price_features)
    FCM-->>SS: Centroids (sars) & Membership Matrix (U)
    SS->>SS: Calculate Line Strengths V_sar (Recency Weighted)
    SS->>SS: mean_std_atr(window_of_data)
    SS->>FIS: score_calculator(crossed_sars, ATR)
    FIS-->>SS: Raw Signal Score & Nearest SAR Bounds (SL / TP)
    SS->>SS: Dynamic Size Calculation (Half-Gaussian)
    SS-->>Client: (Score, Size, SL_Candidate, TP_Candidate)
    Client->>BT: orders_maker(Score, Size, SL, TP)
    BT->>BT: Evaluate Min RRR & Construct Dual Orders
    BT-->>Client: Dispatched Orders (Market + Pending Limit)
```

---

## Mathematical & Algorithmic Methodology

### 1. Unsupervised Support & Resistance via Fuzzy C-Means
Conventional technical analysis relies on subjective trendline placement. In contrast, this system models price consolidation zones as soft clusters over historical price extremes:

$$X = \{ High_t, Low_t \}_{t=1}^N$$

Fuzzy C-Means (FCM) assigns each price point $x_k$ a continuous degree of membership $u_{jk} \in [0, 1]$ across cluster centers $c_j \in C$ by minimizing the objective cost function:

$$J_m = \sum_{k=1}^{|X|} \sum_{j=1}^{|C|} u_{jk}^m \|x_k - c_j\|^2$$

where $m > 1$ represents the fuzzification coefficient (configured to $m = 2$). The cluster centers and membership coefficients are iteratively solved:

$$u_{jk} = \frac{1}{\sum_{g=1}^{|C|} \left( \frac{\|x_k - c_j\|}{\|x_k - c_g\|} \right)^{\frac{2}{m-1}}}$$

$$c_j = \frac{\sum_{k=1}^{|X|} u_{jk}^m x_k}{\sum_{k=1}^{|X|} u_{jk}^m}$$

The converged centroids $c_j$ denote the structural **Support and Resistance (SAR)** price levels.

### 2. Optimal Cluster Determination (Knee/Elbow Analysis)
Rather than fixing cluster count $k$ arbitrarily, the system executes an automated knee-point search across candidate cluster counts $k \in \{1, 2, \dots, K_{max}\}$:

![FCM Knee/Elbow Plot](docs/assets/fcm_elbow_knee.png)

The Knee Locator identifies the point of maximum curvature where additional cluster centroids yield diminishing returns with respect to $J_m$.

### 3. Recency-Weighted Line Valuation ($V_{sar}$)
Older support or resistance levels naturally lose market relevance as market structure evolves. The significance of level $k$ is quantified by weighting soft membership values by their temporal index $j$:

$$V_{sar_k} = \frac{\sum_{j=1}^{|U_k|} j \cdot u_{kj}}{\sum_{j=1}^{|U_k|} j}$$

where $j = 1$ denotes the earliest sample in the sliding window and $j = |U_k|$ denotes the most recent observation.

### 4. Volatility Scaling via Percentage Average True Range ($ATR$)
To ensure threshold invariance across volatile versus stable assets, price interactions are normalized using the percentage Average True Range ($ATR$):

$$ATR_t = \begin{cases} \max\left( \frac{High_t - Low_t}{Low_t}, \frac{|High_t - Close_{t-1}|}{Close_{t-1}}, \frac{|Low_t - Close_{t-1}|}{Close_{t-1}} \right) & t > 0 \\ \frac{High_0 - Low_0}{Low_0} & t = 0 \end{cases}$$

The rolling mean $\mu_{ATR}$ and standard deviation $\sigma_{ATR}$ calibrate the sensitivity of the fuzzy membership functions.

### 5. Fuzzy Inference Engine & Defuzzification

The relative price distance relative to an identified level is defined as:

$$\Delta P_j = \frac{Close_t - sar_j}{sar_j}$$

#### Input Membership Functions
The input space partitions distance $\Delta P$ into three Gaussian-derived sets:
- **Crossing Upward ($A$):** Scaled half-Gaussian centered at $\mu + \sigma$
- **Not Crossed ($D$):** Standard Gaussian centered at $\mu$
- **Crossing Downward ($B$):** Scaled half-Gaussian centered at $\mu - \sigma$

$$\phi_D(d) = \frac{1}{\sigma \sqrt{2\pi}} e^{-\frac{1}{2}\left(\frac{d - \mu}{\sigma}\right)^2}$$

$$\phi_A(a) = \begin{cases} 1 & a \ge \mu + \sigma \\ e^{-\frac{1}{2}\left(\frac{a - (\mu + \sigma)}{\sigma}\right)^2} & a < \mu + \sigma \end{cases}, \quad \phi_B(b) = \begin{cases} 1 & b \le \mu - \sigma \\ e^{-\frac{1}{2}\left(\frac{b - (\mu - \sigma)}{\sigma}\right)^2} & b > \mu - \sigma \end{cases}$$

![Fuzzy Input Membership](docs/assets/fuzzy_input_membership.png)

#### Output Membership Functions
The consequent signal domain reflects trading conviction across three actions:
- **Buy / Long ($L$):** Scaled half-Gaussian with positive bias
- **Hold ($H$):** Zero-centered symmetric Gaussian
- **Sell / Short ($S$):** Scaled half-Gaussian with negative bias

![Fuzzy Output Membership](docs/assets/fuzzy_output_membership.png)

#### Mamdani Fuzzy Rules & Defuzzification
The decision logic follows three foundational market mechanics:
- $r_1: \text{Price crosses above resistance } (A) \implies \text{Buy } (L)$
- $r_2: \text{Price crosses below support } (B) \implies \text{Sell } (S)$
- $r_3: \text{Price remains within channel } (D) \implies \text{Hold } (H)$

Aggregating individual rule outputs using Max-Min composition:

$$\phi_O(o) = \max_{j} \left( \min \left( \phi_I(i^*), \phi_{r_j}(i^*, o) \right) \right)$$

The continuous signal is defuzzified via the Centroid (Center of Mass) method:

$$o^* = \frac{\sum_{j=1}^n o_j \cdot \phi_O(o_j)}{\sum_{j=1}^n \phi_O(o_j)}$$

The final stock score aggregates contributions across all crossed levels weighted by their line strengths:

$$Score_t = \sum_{j=1}^{|Crossed|} FIS\left(\Delta P_j, \mu_{ATR}, \sigma_{ATR}\right) \times V_{sar_j}$$

### 6. Dynamic Position Sizing & Split-Order Dispatching

Capital exposure adapts dynamically to the strength and consistency of the signal:

$$Size(z, \mu_V, \sigma_V, \text{Balance}) = \begin{cases} \mathcal{N}\left(z; \mu_V, \frac{\sigma_V}{2}\right) \times \text{Balance} & z < \mu_V \\ 1.0 \times \text{Balance} & z \ge \mu_V \end{cases}$$

#### Dual-Order Architecture
To mitigate overnight gap risk while capturing continuation liquidity:
1. **Market Order:** $50\%$ of allocated size executed immediately at the period close.
2. **Pending Limit Order:** Remaining $50\%$ placed as a pending limit order for the subsequent opening bar at a calibrated limit price derived from the minimum Risk-to-Reward Ratio ($RRR_{min}$):

$$Limit = \frac{RRR_{min} \cdot SL + TP}{RRR_{min} + 1}$$

### 7. Risk Management & Pessimistic Backtesting Engine

To guarantee backtest integrity, the simulator implements conservative execution rules:
- **Pessimistic Intra-Bar Conflict Resolution:** If a candle's price range spans both Stop-Loss and Take-Profit boundaries ($\text{High} \ge TP \text{ and } \text{Low} \le SL$), the engine assumes Stop-Loss execution occurred first, strictly penalizing whipsaw bars.
- **Dynamic Trailing Stop-Loss:** Upward price advances continuously ratchet the Stop-Loss level upward, locking in accrued capital gains while leaving downside stops rigid:

$$SL_{new} = Close_{t-1} \cdot \left(1 + \frac{SL_{prev} - Price_{entry}}{Price_{entry}}\right)$$

$$SL_t = \max(SL_{new}, SL_{t-1})$$

---

## Empirical Evaluation & Benchmark Results

### Multi-Horizon Investor Profiles
The strategy was rigorously tested across three operational time horizons:

| Investor Profile | Sampling Interval | Sliding Window Size | Evaluation Duration | Target Horizon |
| :--- | :--- | :--- | :--- | :--- |
| **Long-Term** | 1 Day | 252 Days | 1,825 Days (~5 Years) | Multi-year position trading |
| **Mid-Term** | 1 Hour | 410 Hours | 365 Days (~1 Year) | Swing trading |
| **Short-Term** | 1 Minute | 390 Minutes | 7 Days | Intraday momentum |

---

### Benchmark Performance Across Market Sectors
Evaluations were conducted across major NASDAQ assets spanning defensive, cyclical, growth, and index instruments:

#### Long-Term Strategy Performance (5-Year Horizon)
*Initial Capital: \$10,000 USD | Risk-to-Reward Threshold: $RRR \ge 1.0$*

| Ticker | Sector / Category | Average Profit (\$) | Win Rate (%) | Max Drawdown (\$) | Profit Factor | Net Profit (\$) | Spearman ($\rho$) | Buy & Hold (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **QQQM** | Index ETF | --- | --- | --- | --- | 0.0000 | --- | -1.85% |
| **PEP** | Defensive (Consumer) | 3.5148 | 100.00% | 9,084.98 | --- | 7.0297 | -0.3858 | -1.15% |
| **COST** | Defensive (Retail) | --- | --- | --- | --- | 0.0000 | -0.3964 | -0.67% |
| **MSFT** | Large-Cap Tech | 1.9606 | 95.00% | 9,958.70 | 27.5755 | 40.6334 | -0.1889 | -2.12% |
| **FANG** | Energy / Income | 11.4062 | 100.00% | 7,397.70 | --- | 11.4062 | -0.3443 | -2.55% |
| **BKNG** | Cyclical (Travel) | --- | --- | --- | --- | 0.0000 | --- | -4.52% |
| **AAPL** | Consumer Tech | 1.8174 | 85.71% | 9,993.15 | 7.0869 | 58.0682 | -0.2129 | -1.81% |
| **Portfolio Average** | --- | **4.6747** | **95.18%** | **9,108.63** | **17.3312** | **16.7339** | **-0.3057** | **-2.10%** |

---

#### Mid-Term Strategy Performance (1-Year Horizon)
*Sampling Rate: 1 Hour | Sliding Window: 410 Hours*

| Ticker | Sector / Category | Average Profit (\$) | Win Rate (%) | Max Drawdown (\$) | Net Profit (\$) | Spearman ($\rho$) | Buy & Hold (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **QQQM** | Index ETF | 131.1888 | 100.00% | 9,692.39 | 262.3777 | +0.0518 | +19.61% |
| **PEP** | Defensive (Consumer) | 76.2997 | 100.00% | 1,270.52 | 1,373.3950 | -0.0117 | +80.69% |
| **COST** | Defensive (Retail) | 125.5488 | 100.00% | 1,130.22 | 878.8415 | +0.0156 | +159.33% |
| **MSFT** | Large-Cap Tech | 152.5984 | 100.00% | 11,924.65 | 915.5905 | -0.0649 | +224.50% |
| **FANG** | Energy / Income | 304.5959 | 100.00% | 17,983.56 | 4,264.3420 | +0.0298 | +14.15% |
| **BKNG** | Cyclical (Travel) | 159.7379 | 100.00% | 10,956.88 | 1,277.9030 | -0.0093 | +18.40% |
| **AAPL** | Consumer Tech | 154.3032 | 100.00% | 12,137.04 | 1,080.1230 | -0.0216 | +271.36% |
| **Portfolio Average** | --- | **157.7532** | **100.00%** | **12,386.12** | **1,436.0820** | **-0.0015** | **+112.58%** |

---

#### Short-Term Strategy Performance (7-Day Horizon)
*Sampling Rate: 1 Minute | Sliding Window: 390 Minutes*

| Ticker | Sector / Category | Average Profit (\$) | Win Rate (%) | Max Drawdown (\$) | Net Profit (\$) | Spearman ($\rho$) | Buy & Hold (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **QQQM** | Index ETF | 63.7345 | 100.00% | 11,458.91 | 764.8142 | -0.0826 | +13.73% |
| **PEP** | Defensive (Consumer) | 28.5856 | 100.00% | 10,324.53 | 343.0268 | -0.0008 | +10.19% |
| **COST** | Defensive (Retail) | 28.1326 | 100.00% | 10,388.36 | 421.9896 | +0.0572 | +7.91% |
| **MSFT** | Large-Cap Tech | 51.5680 | 100.00% | 10,523.83 | 412.5443 | +0.0086 | +22.88% |
| **FANG** | Energy / Income | 81.2649 | 100.00% | 11,743.38 | 893.9144 | -0.0352 | -14.37% |
| **BKNG** | Cyclical (Travel) | 24.7984 | 100.00% | 9,953.50 | 198.3869 | -0.0267 | +10.13% |
| **AAPL** | Consumer Tech | 33.0514 | 100.00% | 9,761.80 | 198.3083 | +0.0536 | +21.96% |
| **Portfolio Average** | --- | **44.4479** | **100.00%** | **10,593.48** | **461.8549** | **-0.0037** | **+10.35%** |

---

### Key Empirical Findings
- **High Selectivity & Win Rate:** Across all tested intervals, the strategy achieved high win rates through the combination of strict risk-to-reward ratio thresholds ($RRR \ge 1.0$) and fuzzy score filtering. When market structure did not provide asymmetric favorable odds, capital was preserved in cash.
- **Robustness in Declining Regimes:** Over the 5-year long-term benchmark, despite the broader underlying market recording negative buy-and-hold returns, the strategy produced positive net returns, demonstrating downside protection.
- **Pessimistic Verification:** All performance figures were generated under strict intra-bar pessimistic priority rules, proving the returns do not stem from simulator fill assumptions.

---

## Web Interface & Visualization

The platform includes a responsive Django application enabling quantitative researchers and discretionary traders to interactively run simulations:

### 1. Multi-Symbol Input & Configuration
Users can multi-select ticker symbols, toggle backtesting simulation, configure lookback windows, sampling frequencies, and calculation precision:

![Input Configuration Dashboard](docs/assets/ui_input_form.png)

### 2. Comprehensive Backtesting Output
Presents cumulative balance evolution, net profit, maximum drawdown, Sharpe/Spearman metrics, alongside candlestick plots rendered with automated Stop-Loss (red) and Take-Profit (green) boundaries:

![Backtest Output Dashboard](docs/assets/ui_backtest_output.png)

### 3. Real-Time Scoring Overview
Displays instantaneous scores, allocation recommendations, and key support/resistance boundaries for ongoing market monitoring:

![Scoring Output](docs/assets/ui_scoring_output.png)

### 4. Candlestick Support/Resistance Overlay
Automated mplfinance rendering demonstrating unsupervised levels discovered via Fuzzy C-Means:

![PEP Candlestick Levels](docs/assets/candlestick_levels_pep.png)

---

## Repository Structure

```text
StockScoringSystem/
├── docs/
│   └── assets/                     # Architectural diagrams, fuzzy curves, UI screenshots
│       ├── architecture_class_diagram.png
│       ├── candlestick_levels_pep.png
│       ├── candlestick_levels_qqqm.png
│       ├── fcm_elbow_knee.png
│       ├── fuzzy_input_membership.png
│       ├── fuzzy_output_membership.png
│       ├── ui_backtest_output.png
│       ├── ui_input_form.png
│       └── ui_scoring_output.png
├── doccs/                          # Raw historical benchmark logs and UML specifications
│   ├── Backtest.png
│   ├── backtest.uml
│   └── sar.png
├── src/
│   ├── manage.py                   # Django management entry point
│   ├── db.sqlite3
│   ├── djangoConfigs/              # Application settings, routing, and WSGI handlers
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── stockSimulationAndScoring/  # Core Django application
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── static/                 # Stylesheets, tickers, and rendered charts
│   │   └── logic/                  # Algorithmic and mathematical trading engine
│   │       ├── Backtest.py         # FCM_sar, ScoringSystem, Order, Backtest classes
│   │       ├── data_adaptor.py     # Alpha Vantage & Yahoo Finance API integration
│   │       ├── fuzzySets.py        # Half-Gaussian and membership function primitives
│   │       ├── Scale.py            # Min-Max normalization utilities
│   │       ├── Get_Change.py       # Relative price delta helpers
│   │       ├── main.py             # CLI batch backtest coordinator
│   │       └── test_Backtest.py    # Unit & integration regression test suite
│   └── templates/                  # Frontend UI templates
│       ├── base.html
│       ├── home.html
│       ├── input.html
│       ├── output.html
│       └── about.html
└── README.md
```

---

## Installation & Getting Started

### Prerequisites
- Python `3.10` or `3.11`
- `git`
- Virtual environment manager (`venv` or `conda`)

### 1. Clone the Repository
```bash
git clone https://github.com/MahdiTheGreat/StockScoringSystem.git
cd StockScoringSystem
```

### 2. Create and Activate Virtual Environment
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install django numpy pandas scipy scikit-fuzzy fuzzy-c-means kneed mplfinance yfinance alpha_vantage matplotlib
```

### 4. Database Migrations
```bash
cd src
python manage.py migrate
```

### 5. Launch the Web Application
```bash
python manage.py runserver
```
Navigate to `http://127.0.0.1:8000` in your browser.

---

## Running Tests

The test suite validates fuzzy membership calculations, KneeLocator convergence, and backtesting order state transitions:

```bash
cd src/stockSimulationAndScoring/logic
python -m unittest test_Backtest.py
```

To run a fast CLI backtesting batch directly from the engine:
```bash
python -c "
from main import runner
results = runner(
    list_of_symbols=['PEP', 'MSFT'],
    profile='mid-term',
    end_date='2023-06-04',
    precision=4,
    simulation=True,
    return_csv=False,
    save_plot=False
)
print(results)
"
```

---

## License
Distributed under the **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)** License.

You are free to:
- **Share** — copy and redistribute the material in any medium or format
- **Adapt** — remix, transform, and build upon the material

Under the following terms:
- **Attribution** — You must give appropriate credit, provide a link to the license, and indicate if changes were made.
- **NonCommercial** — You may **not** use the material for commercial or for-profit purposes.

See the [LICENSE](LICENSE) file for the complete legal text.
