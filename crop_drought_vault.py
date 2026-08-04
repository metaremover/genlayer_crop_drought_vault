# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
import json
import re
from dataclasses import dataclass
from genlayer import *


@allow_storage
@dataclass
class DroughtVault:
    id: str
    farmer: str
    insurer: str
    latitude: str
    longitude: str
    min_precipitation_mm: u256
    start_date: str
    end_date: str
    total_rainfall_detected_mm: str
    status: str
    last_audit_proof: str


class CropDroughtVault(gl.Contract):
    operator: str
    vaults: TreeMap[str, DroughtVault]
    next_vault_id: u256

    def __init__(self, operator: str):
        self.operator = operator.strip().strip('"').strip("'").lower()
        # GenLayer VM automatically instantiates storage-backed TreeMaps.
        # We must never assign TreeMap() manually in the constructor.
        self.next_vault_id = u256(0)

    @gl.public.write
    def create_vault(
        self,
        farmer: str,
        latitude: str,
        longitude: str,
        min_precipitation_mm: int,
        start_date: str,
        end_date: str
    ) -> str:
        sender = str(gl.message.sender_address).lower()
        farmer_clean = farmer.strip().strip('"').strip("'").lower()
        lat_clean = latitude.strip().strip('"').strip("'")
        lon_clean = longitude.strip().strip('"').strip("'")
        s_date = start_date.strip().strip('"').strip("'")
        e_date = end_date.strip().strip('"').strip("'")

        # Range and formatting validations
        assert -90.0 <= float(lat_clean) <= 90.0, "[ERR_VAL_01] Latitude out of bounds (-90 to 90)."
        assert -180.0 <= float(lon_clean) <= 180.0, "[ERR_VAL_02] Longitude out of bounds (-180 to 180)."
        assert min_precipitation_mm > 0, "[ERR_VAL_03] Minimum precipitation threshold must be > 0."
        assert len(s_date) == 10 and len(e_date) == 10, "[ERR_VAL_04] Dates must follow YYYY-MM-DD format."
        assert e_date >= s_date, "[ERR_VAL_05] end_date must be on or after start_date."

        v_num = int(self.next_vault_id) + 1
        self.next_vault_id = u256(v_num)
        v_id = "AGRI_VAULT_" + str(v_num).zfill(3)

        new_vault = DroughtVault(
            id=v_id,
            farmer=farmer_clean,
            insurer=sender,
            latitude=lat_clean,
            longitude=lon_clean,
            min_precipitation_mm=u256(min_precipitation_mm),
            start_date=s_date,
            end_date=e_date,
            total_rainfall_detected_mm="0.0",
            status="REGISTERED",
            last_audit_proof=f"Agri-oracle initialized for farm ({lat_clean}, {lon_clean}). Awaiting meteorological decision audit."
        )

        self.vaults[v_id] = new_vault
        return v_id

    @gl.public.write
    def audit_drought_claim(self, vault_id: str) -> None:
        assert vault_id in self.vaults, "[ERR_STATE_01] Vault ID does not exist."

        vault = self.vaults[vault_id]
        sender = str(gl.message.sender_address).lower()

        # Access Control Guardrail: Only insurer, farmer, or operator can trigger audit
        assert sender == vault.insurer or sender == vault.farmer or sender == self.operator, \
            "[ERR_AUTH_01] Unauthorized: caller must be vault farmer, insurer, or operator."

        assert vault.status == "REGISTERED", "[ERR_STATE_02] Vault decision audit has already been completed."

        # Derive Open-Meteo Archive API endpoint from immutable vault state
        lat = vault.latitude
        lon = vault.longitude
        s_date = vault.start_date
        e_date = vault.end_date
        min_precip = int(vault.min_precipitation_mm)

        open_meteo_url = (
            "https://archive-api.open-meteo.com/v1/archive"
            "?latitude=" + lat +
            "&longitude=" + lon +
            "&start_date=" + s_date +
            "&end_date=" + e_date +
            "&daily=precipitation_sum"
        )

        def get_input() -> str:
            web_data = gl.nondet.web.render(open_meteo_url, mode="text")
            return (
                f"Open-Meteo Historical Weather API Response for Farm Coordinates ({lat}, {lon}) "
                f"from {s_date} to {e_date} (Required Drought Minimum Precipitation: {min_precip}mm):\n\n"
                f"{web_data}"
            )

        task = (
            "You are an expert meteorological drought data auditor for agricultural decision gates.\n"
            "Parse the Open-Meteo JSON weather API response provided in the input.\n\n"
            "The payload contains a 'daily' object with:\n"
            "- daily.time: array of date strings\n"
            "- daily.precipitation_sum: array of daily rainfall totals in mm (floats)\n\n"
            "Your job:\n"
            "1. Verify that daily.precipitation_sum exists and contains valid numeric floats.\n"
            "2. Iterate through daily.precipitation_sum array and calculate the TOTAL ACCUMULATED PRECIPITATION (sum of all float values in mm).\n"
            "3. Compare total accumulated precipitation against the required minimum precipitation threshold.\n"
            "4. If total precipitation < min_precipitation_threshold, drought condition is TRIGGERED (true).\n\n"
            "Output JSON format:\n"
            "{\n"
            '  "data_found": true/false,\n'
            '  "drought_triggered": true/false,\n'
            '  "total_precipitation_mm": <calculated sum float, e.g. 14.2>,\n'
            '  "recorded_days": <length of precipitation_sum array>,\n'
            '  "summary": "<brief meteorological audit sentence describing rainfall deficit or sufficiency>"\n'
            "}\n"
            "Respond ONLY with raw JSON."
        )

        criteria = (
            "Independently parse the Open-Meteo weather JSON payload from the input. "
            "Inspect daily.precipitation_sum array yourself. "
            "Sum every float in the daily.precipitation_sum array yourself. "
            "Compare your calculated total precipitation against min_precipitation_threshold. "
            "REJECT the leader's proposal if: "
            "(1) the proposed data_found boolean is inconsistent with whether daily.precipitation_sum is a valid non-empty array in EITHER direction (true when missing/empty or false when valid), "
            "(2) the proposed drought_triggered boolean is inconsistent with (total_precipitation_mm < min_precipitation_threshold) in EITHER direction, "
            "(3) the proposed total_precipitation_mm deviates from the actual array sum, or "
            "(4) the proposed recorded_days does not match daily.precipitation_sum array length. "
            "The output must be valid JSON with keys: data_found, drought_triggered, "
            "total_precipitation_mm, recorded_days, and summary."
        )

        consensus_result = gl.eq_principle.prompt_non_comparative(
            get_input,
            task=task,
            criteria=criteria
        )

        # Clean thinking blocks and markdown wrappers
        raw_json = consensus_result.strip()
        if "</think>" in raw_json:
            raw_json = raw_json.split("</think>")[-1].strip()
        if raw_json.startswith("```"):
            lines = raw_json.split("\n")
            if len(lines) >= 3 and lines[0].startswith("```") and lines[-1].startswith("```"):
                raw_json = "\n".join(lines[1:-1]).strip()
            else:
                raw_json = raw_json.replace("```json", "").replace("```", "").strip()

        result = json.loads(raw_json)
        found = bool(result.get("data_found", False))
        drought_triggered = bool(result.get("drought_triggered", False))
        total_precip_val = float(result.get("total_precipitation_mm", 0.0))
        summary = str(result.get("summary", ""))

        assert found == True, "[ERR_DATA_01] Weather data payload empty or invalid."

        vault.total_rainfall_detected_mm = str(total_precip_val)

        if drought_triggered:
            vault.status = "DROUGHT_DEFICIT_TRIGGERED"
            vault.last_audit_proof = (
                f"DROUGHT DEFICIT DETECTED: Total rainfall of {total_precip_val}mm fell below safety threshold of {min_precip}mm. " + summary
            )
        else:
            vault.status = "SEASON_COMPLETED_SUFFICIENT"
            vault.last_audit_proof = (
                f"SEASON COMPLETED SUFFICIENT: Total rainfall of {total_precip_val}mm met or exceeded safety threshold of {min_precip}mm. " + summary
            )

        self.vaults[vault_id] = vault

    @gl.public.view
    def get_vault(self, vault_id: str) -> DroughtVault:
        assert vault_id in self.vaults, "[ERR_STATE_01] Vault ID does not exist."
        return self.vaults[vault_id]

    @gl.public.view
    def get_total_vaults(self) -> u256:
        return self.next_vault_id
