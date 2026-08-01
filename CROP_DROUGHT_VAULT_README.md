# [01] Agricultural Parametric Drought Escrow Vault

⚡ An Intelligent Contract primitive built on **GenLayer** for automated crop drought protection, grounded in historical daily precipitation records from **Open-Meteo Archive API**.

---

## [02] System Architecture & Operational Workflow

1. ⚙️ **Vault Initialization**: An agricultural insurer or cooperative locks a deposit pool (`deposit_amount`) into the vault (`create_vault`). State records `farmer`, `insurer`, `latitude`, `longitude`, `min_precipitation_mm`, `start_date`, and `end_date`.
2. 🛡️ **Access Control Guardrails**: Audit execution via `audit_drought_claim` is strictly restricted to authorized participants (`farmer`, `insurer`, or contract `operator`).
3. 🛰️ **Meteorological Consensus Audit**: GenLayer validators fetch raw daily precipitation arrays (`daily.precipitation_sum`) directly from `archive-api.open-meteo.com`, compute total rainfall sum, and evaluate drought conditions.
4. ⏱️ **Grounded Time Guard (Frankfurter API)**: If no drought is detected, a second consensus round fetches today's date from the **ECB Frankfurter API**:
   - If today **< end_date** → Vault stays **`ACTIVE`** (retryable if rainfall deficit occurs later in season).
   - If today **≥ end_date** → Vault settles as **`EXPIRED_REFUNDED_TO_INSURER`** (deposit returned to insurer).
5. 📊 **Automated Escrow Custody Split**:
   - **Drought Confirmed** (`rainfall < threshold`): **100% deposit transferred to farmer** (`status: DROUGHT_CLAIM_APPROVED`).
   - **Season Expired** (`rainfall >= threshold`): **100% deposit refunded to insurer** (`status: EXPIRED_REFUNDED_TO_INSURER`).

---

## [03] Financial & Data Specifications

* **Data Provider**: Open-Meteo Archive API (`archive-api.open-meteo.com`)
* **Endpoint**: `https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date={start_date}&end_date={end_date}&daily=precipitation_sum`
* **Grounded Clock**: ECB Frankfurter API (`api.frankfurter.app`)
* **Consensus Engine**: `gl.eq_principle.prompt_non_comparative`

---

## [04] Studio Deployment & Verification Guide

### 1. Deploy Contract
Deploy `CropDroughtVault` with your active wallet address as `operator`.

### 2. Initialize Agri-Vault
Call `create_vault`:
* `farmer`: `"0xe7fc6215d4bc5aefa5d74d764d539a7e8b40ddfa"`
* `latitude`: `"31.5204"` (Dry agricultural zone)
* `longitude`: `"74.3587"`
* `min_precipitation_mm`: `500` (High threshold to trigger drought)
* `start_date`: `"2026-07-01"`
* `end_date`: `"2026-07-20"`
* `deposit_amount`: `10000`

> **Returns**: `"AGRI_VAULT_001"`

### 3. Execute Audit & Inspect Proof
Call `audit_drought_claim("AGRI_VAULT_001")`, then call `get_vault("AGRI_VAULT_001")`.
