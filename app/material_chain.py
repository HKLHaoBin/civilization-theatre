"""Issue #5 pure fixture composition and effect vocabulary.

This module deliberately owns no world state, ledger, queue, receipt, or
adjudication authority. It composes the already-versioned scenario declarations
used by WorldStore and exposes only deterministic inputs for the cross-chain
acceptance fixture. All mutations still enter through WorldStore/Adjudicator.

Integration assumptions for the soft I3/I6 seams:
- staged-project knowledge is the only research authority;
- military state and ration/battle settlement remain the existing WorldStore
  military authority;
- non-grain cargo has pending/arrived semantics only in this version;
- "supply loss" means explicit military ration attrition, not cargo loss.
"""
from copy import deepcopy
import json
from pathlib import Path


DAY = 86_400
HORIZON_DAYS = 90
PROJECT_ID = "local_tool_trial"
KNOWLEDGE_ID = "local_verified_tool_trial"
RESOURCE_ID = "iron_tool"
FINANCE = "person-country-1-finance"
MARSHAL = "person-country-1-marshal"
ARMY = "army-1"
ENEMY_ARMY = "army-2"

_DATA = Path(__file__).with_name("data")
_STAGED = _DATA / "scenarios" / "staged-projects-v1-iron-4.json"
_MILITARY = _DATA / "scenarios" / "military-v1-iron-4.json"


def synthetic_cross_chain_scenario():
    """Return one canonical, schema-3 research-to-battle scenario.

    The returned object is a private copy of two existing scenario contracts.
    It is intentionally not a second runtime state and must be passed to the
    normal WorldStore initializer.
    """
    staged = json.loads(_STAGED.read_text(encoding="utf-8"))
    military = json.loads(_MILITARY.read_text(encoding="utf-8"))
    scenario = deepcopy(staged)
    scenario.update(
        scenario_id="i5-research-manufacture-material-military-v1",
        version="i5-cross-chain-v1",
        # Keep the synthetic declaration deliberately small: the existing
        # bounded geography decoder prices the complete frozen declaration.
        # These are still explicit authored assumptions, not omitted rules.
        assumptions=(
            "I5 synthetic chain: research knowledge, manufacture, non-grain "
            "shipment, arrival, march, supply, ration, and battle. Supply loss "
            "means explicit military ration attrition; this version has no "
            "material cargo interception, cancellation, or loss producer. I3 "
            "knowledge and I6 military authorities remain existing WorldStore "
            "and Adjudicator seams, not duplicated state."
        ),
        military=deepcopy(military["military"]),
    )
    scenario.pop("event_wakeup", None)
    # Keep pathology clock nodes outside the 90-day chain; disease behavior is
    # not part of this acceptance and the existing v1/contact tests remain the
    # authority for that subsystem.
    scenario["pathology"]["contact_offset"] = HORIZON_DAYS * DAY + DAY
    scenario["economy"]["assumptions"] = "I5 fictional resource rates."
    scenario["staged_projects"]["assumptions"] = "I5 staged inputs burn and tools release at terminal settlement."
    scenario["staged_projects"]["knowledge"][KNOWLEDGE_ID] = "I5 local research result; not a real-world efficacy claim."
    scenario["military"]["assumptions"] = "I5 fictional standing forces; ration attrition is explicit."

    # The chain needs iron, one held anvil, and a manufactured iron tool. The
    # unused fuel/timber commodities from the broader staged fixture would only
    # increase the frozen declaration and are intentionally not part of this
    # narrow synthetic contract.
    for resource_id in ("timber", "charcoal"):
        scenario["economy"]["units"].pop(resource_id)
        for materials in scenario["economy"]["initial_materials"].values():
            materials.pop(resource_id)
        scenario["economy"]["recipes"]["forge_agricultural_tool"]["inputs"].pop(resource_id, None)
        for stage in scenario["staged_projects"]["projects"][PROJECT_ID]["stages"]:
            stage["inputs"].pop(resource_id, None)

    # Leave enough civilian grain for the 90-day horizon and keep military
    # grain high enough that the final post-battle ration loss is intentional,
    # not an accidental pre-march starvation.
    for country in scenario["countries"]:
        for place in country["places"]:
            place["grain"] = 100_000

    for place_id, materials in scenario["economy"]["initial_materials"].items():
        materials[RESOURCE_ID] = 0
    scenario["economy"]["initial_materials"]["place-0"]["anvil"] = 1

    stages = scenario["staged_projects"]["projects"][PROJECT_ID]["stages"]
    stages[0]["duration_seconds"] = HORIZON_DAYS * DAY + DAY // 24
    stages[1]["duration_seconds"] = DAY // 24

    scenario["military"]["armies"][0]["grain"] = 90 * 12 + 12
    scenario["military"]["armies"][1]["grain"] = 2_000
    return scenario


def start_research_effect():
    return {"action": "start_project", "project_id": PROJECT_ID}


def continue_manufacture_effect(task_id):
    return {"action": "continue_project", "project_task_id": task_id}


def ship_manufactured_tool_effect():
    return {
        "action": "ship_material",
        "to": "place-1",
        "resource_id": RESOURCE_ID,
        "quantity": 1,
    }


def supply_and_march_effects():
    return [
        {"action": "military_supply", "army_id": ARMY, "quantity": 7},
        {"action": "military_move", "army_id": ARMY, "to": "place-10"},
    ]


def battle_effect():
    return {
        "action": "military_engage",
        "army_id": ARMY,
        "losses": {ARMY: 1, ENEMY_ARMY: 4},
    }
