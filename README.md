# [01] Open-Meteo Parametric Agricultural Drought & Deficit Oracle

⚡ An Intelligent Contract primitive built on **GenLayer** for automated crop drought risk auditing and parametric deficit verdicts, grounded in historical daily precipitation records from **Open-Meteo Archive API**.

---

## [02] System Architecture & Operational Workflow

1. ⚙️ **Agri-Oracle Registration**: An agricultural insurer or farm cooperative registers a farm risk gate (`create_vault`). State records `farmer`, `insurer`, `latitude`, `longitude`, `min_precipitation_mm`, `start_date`, and `end_date`.
2. 🛡️ **Access Control Guardrails**: Audit execution via `audit_drought_claim` is strictly restricted to authorized participants (`farmer`, `insurer`, or contract `operator`).
3. 🛰️ **Meteorological Consensus Audit**: GenLayer validators fetch raw daily precipitation arrays (`daily.precipitation_sum`) directly from `archive-api.open-meteo.com`, compute total rainfall sum, and evaluate drought conditions.
4. 📊 **Automated Decision Verdict Execution**:
   - **Drought Deficit Triggered** (`rainfall < threshold`): Status set to **`DROUGHT_DEFICIT_TRIGGERED`**.
   - **Precipitation Sufficient** (`rainfall >= threshold`): Status set to **`SEASON_COMPLETED_SUFFICIENT`**.

---

## [03] Financial & Data Specifications

* **Data Provider**: Open-Meteo Archive API (`archive-api.open-meteo.com`)
* **Endpoint**: `https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date={start_date}&end_date={end_date}&daily=precipitation_sum`
* **Consensus Engine**: `gl.eq_principle.prompt_non_comparative`

---

## [04] Studio Deployment & Verification Guide

### 1. Deploy Contract
Deploy `CropDroughtVault` with your active wallet address as `operator`.

### 2. Initialize Agri-Oracle Gate
Call `create_vault`:
* `farmer`: `"0xe7fc6215d4bc5aefa5d74d764d539a7e8b40ddfa"`
* `latitude`: `"31.5204"`
* `longitude`: `"74.3587"`
* `min_precipitation_mm`: `500`
* `start_date`: `"2026-07-01"`
* `end_date`: `"2026-07-20"`

> **Returns**: `"AGRI_VAULT_001"`

### 3. Execute Audit & Inspect Proof
Call `audit_drought_claim("AGRI_VAULT_001")`, then call `get_vault("AGRI_VAULT_001")`.
