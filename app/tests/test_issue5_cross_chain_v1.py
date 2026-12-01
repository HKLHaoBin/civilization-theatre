"""Issue #5 cross-chain acceptance on the existing WorldStore boundaries.

The fixture is intentionally synthetic and uncalibrated. It uses scripted DM
responses only; no model, network, device, database service, or parallel state
is introduced. Registered activation coverage is a boundary smoke test; the
long horizon chain uses the same public WorldStore/Adjudicator primitives in an
unregistered world so the deterministic clock can be exercised directly.
"""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from app.adjudication import Adjudicator
from app.material_chain import (
    ARMY,
    DAY,
    FINANCE,
    HORIZON_DAYS,
    MARSHAL,
    PROJECT_ID,
    RESOURCE_ID,
    battle_effect,
    continue_manufacture_effect,
    ship_manufactured_tool_effect,
    start_research_effect,
    supply_and_march_effects,
    synthetic_cross_chain_scenario,
)
from app.scenario import source_digest
from app.world import DomainActionError, WorldStore


SCRATCH = Path("C:/Users/We3q/AppData/Local/hermes/cache/scratch")
TARGET = "place-10"
DAY90 = HORIZON_DAYS * DAY


class CrossChainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.serial = 0

    def world(self, config=None):
        self.serial += 1
        scenario = self.root / f"scenario-{self.serial}.json"
        payload = deepcopy(synthetic_cross_chain_scenario() if config is None else config)
        payload["geography_sha256"] = source_digest(
            (Path(__file__).parents[1] / "data/geography.json").read_bytes()
        )
        scenario.write_text(
            json.dumps(payload,
                       ensure_ascii=False, allow_nan=False),
            encoding="utf-8",
        )
        world = WorldStore(scenario.with_suffix(".sqlite"), scenario)
        world.initialize()
        world.control("resume")
        return world, Adjudicator(world)

    def test_world_initialization_uses_canonical_geography_digest_for_lf_and_crlf(self):
        geography_path = Path(__file__).parents[1] / "data/geography.json"
        raw = geography_path.read_bytes()
        lf = raw.replace(b"\r\n", b"\n")
        crlf = lf.replace(b"\n", b"\r\n")
        expected = source_digest(lf)
        self.assertEqual(source_digest(crlf), expected)

        with tempfile.TemporaryDirectory(dir=SCRATCH) as directory:
            root = Path(directory)
            for label, geography_bytes in (("lf", lf), ("crlf", crlf)):
                data = root / label / "data"
                data.mkdir(parents=True)
                (data / "geography.json").write_bytes(geography_bytes)
                scenario = root / f"{label}.json"
                payload = deepcopy(synthetic_cross_chain_scenario())
                payload["geography_sha256"] = source_digest(geography_bytes)
                scenario.write_text(
                    json.dumps(payload, ensure_ascii=False, allow_nan=False),
                    encoding="utf-8",
                )
                with patch("app.world.DATA", data):
                    initial = WorldStore(root / f"{label}.sqlite", scenario).initialize()
                self.assertEqual(initial["scenario_id"],
                                 "i5-research-manufacture-material-military-v1")
                self.assertEqual(len(initial["countries"]), 4)

    @staticmethod
    def decision(world, adjudicator, person_id, intent_id, effects, ruling="成功"):
        adjudicator.propose(person_id, intent_id, f"I5 synthetic intent: {intent_id}")
        state = world.snapshot()
        version = adjudicator.record(
            person_id,
            intent_id,
            dict(
                world_id=state["world_id"],
                base_revision=state["revision"],
                ruling=ruling,
                reason="synthetic local rules and actual state",
                goal="issue-5 cross-chain fixture",
                costs=[],
                benefits=[],
                effects=deepcopy(effects),
            ),
        )
        return adjudicator.commit(person_id, intent_id, version)

    @staticmethod
    def raw_state(world):
        with world._connection(readonly=True) as db:
            state = json.loads(
                db.execute(
                    "SELECT state FROM snapshots ORDER BY seq DESC LIMIT 1"
                ).fetchone()[0]
            )
            world._restore_geography(db, state)
            return state

    @staticmethod
    def material_conservation(world):
        state = CrossChainTests.raw_state(world)
        economy = state["economy"]
        ledger = economy["material_ledger"]
        resources = set(economy["units"]) - {"grain"}
        for resource in resources:
            held = sum(
                task["reserved_inputs"].get(resource, 0)
                for task in economy["tasks"]
                if task["status"] == "pending"
            )
            for project in state.get("projects", {}).get("tasks", []):
                if project["status"] != "pending":
                    continue
                run = project["runs"][-1]
                stage = state["projects"]["rules"]["projects"][project["project_id"]]["stages"][run["index"]]
                held += stage["tools"].get(resource, 0)
            pending = sum(
                transfer["quantity"]
                for transfer in economy.get("transport", {}).get("transfers", [])
                if transfer["status"] == "pending" and transfer["resource_id"] == resource
            )
            lhs = sum(
                ledger["initial"][place_id][resource]
                + ledger["produced"][place_id][resource]
                - ledger["consumed"][place_id][resource]
                - ledger["lost"][place_id][resource]
                for place_id in economy["materials"]
            )
            rhs = (
                sum(values[resource] for values in economy["materials"].values())
                + held
                + pending
            )
            if lhs != rhs:
                raise AssertionError((resource, lhs, rhs))
        world._production_accounts(state)
        return state

    @staticmethod
    def grain_conservation(state):
        armies = state.get("military", {}).get("armies", [])
        actual = (
            sum(place["grain"] for place in state["places"])
            + sum(item["quantity"] for item in state["in_transit"])
            + sum(army["grain"] for army in armies)
            + state["ledger"]["consumed"]
        )
        expected = state["ledger"]["initial"] + state["ledger"]["harvested"]
        if actual != expected:
            raise AssertionError((actual, expected))

    @staticmethod
    def assert_children(test, world, adjudicator, person_id, intent_id, receipt):
        for index, effect in enumerate(receipt["effect"]["effects"]):
            child = adjudicator._child_id(intent_id, receipt["decision_version"], index)
            child_receipt = world.receipt(person_id, child)
            test.assertIsNotNone(child_receipt, child)
            test.assertEqual(child_receipt["effect"], effect)

    def test_research_manufacture_transport_march_supply_ration_battle(self):
        world, adjudicator = self.world()
        initial = world.snapshot()
        config = synthetic_cross_chain_scenario()

        research = self.decision(
            world, adjudicator, FINANCE, "i5-research", [start_research_effect()]
        )
        self.assert_children(self, world, adjudicator, FINANCE, "i5-research", research)
        first_task = world.snapshot()["projects"]["tasks"][0]
        research_due = first_task["runs"][0]["due"]
        self.assertEqual(research_due, DAY90 + DAY // 24)
        self.assertEqual(world.snapshot()["economy"]["materials"]["place-0"]["anvil"], 0)
        self.assertEqual(world.snapshot()["projects"]["knowledge"], [])
        self.assertEqual(
            world.snapshot()["economy"]["material_ledger"]["consumed"]["place-0"]["iron"],
            1,
        )
        self.material_conservation(world)

        # One WorldStore clock mutation must consume every queued node up to
        # the horizon; no direct time or queue edits are permitted here.
        horizon = world.advance(DAY90)
        self.assertEqual((horizon["time"], horizon["status"]), (DAY90, "horizon_paused"))
        self.assertEqual(horizon["projects"]["tasks"][0]["runs"][0]["status"], "pending")
        self.assertEqual(horizon["projects"]["knowledge"], [])
        self.assertEqual(horizon["economy"]["materials"]["place-0"]["anvil"], 0)
        pending_trace = next(
            p for p in adjudicator.trace()["proposals"] if p["intent_id"] == "i5-research"
        )
        self.assertEqual(pending_trace["committed"]["tasks"][0]["status"], "pending")
        self.assertEqual(world.snapshot()["horizon"], DAY90)

        world.control("resume")
        self.assertEqual(world.snapshot()["horizon"], 2 * DAY90)
        world.advance(research_due)
        researched = world.snapshot()
        self.assertEqual(researched["projects"]["tasks"][0]["status"], "ready")
        self.assertEqual(len(researched["projects"]["knowledge"]), 1)
        self.assertEqual(researched["projects"]["knowledge"][0]["person_id"], FINANCE)
        self.assertEqual(researched["economy"]["materials"]["place-0"]["anvil"], 1)

        task_id = researched["projects"]["tasks"][0]["id"]
        manufacture = self.decision(
            world,
            adjudicator,
            FINANCE,
            "i5-manufacture",
            [continue_manufacture_effect(task_id)],
        )
        self.assert_children(self, world, adjudicator, FINANCE, "i5-manufacture", manufacture)
        manufacturing = world.snapshot()
        self.assertEqual(manufacturing["projects"]["tasks"][0]["status"], "pending")
        self.assertEqual(manufacturing["economy"]["materials"]["place-0"][RESOURCE_ID], 0)
        self.assertEqual(manufacturing["economy"]["materials"]["place-0"]["anvil"], 0)
        self.assertEqual(manufacturing["economy"]["material_ledger"]["consumed"]["place-0"]["iron"], 3)

        manufacture_due = manufacturing["projects"]["tasks"][0]["runs"][-1]["due"]
        world.advance(manufacture_due)
        manufactured = world.snapshot()
        self.assertEqual(manufactured["projects"]["tasks"][0]["status"], "completed")
        self.assertEqual(manufactured["economy"]["materials"]["place-0"][RESOURCE_ID], 1)
        self.assertEqual(manufactured["economy"]["materials"]["place-0"]["anvil"], 1)

        shipment = self.decision(
            world,
            adjudicator,
            FINANCE,
            "i5-material-shipment",
            [ship_manufactured_tool_effect()],
        )
        self.assert_children(
            self, world, adjudicator, FINANCE, "i5-material-shipment", shipment
        )
        pending_transfer = world.snapshot()["economy"]["transport"]["transfers"][0]
        self.assertEqual(pending_transfer["status"], "pending")
        self.assertEqual(pending_transfer["resource_id"], RESOURCE_ID)
        self.assertEqual(pending_transfer["cause_id"], adjudicator._child_id("i5-material-shipment", 1, 0))
        self.assertEqual(world.snapshot()["economy"]["materials"]["place-0"][RESOURCE_ID], 0)
        self.assertEqual(world.snapshot()["economy"]["materials"]["place-1"][RESOURCE_ID], 0)
        shipment_due = pending_transfer["due"]
        self.assertGreater(shipment_due, world.snapshot()["time"])
        self.material_conservation(world)

        world.advance(shipment_due)
        arrived = world.snapshot()
        arrived_transfer = arrived["economy"]["transport"]["transfers"][0]
        self.assertEqual((arrived_transfer["status"], arrived_transfer["arrived_at"]), ("arrived", shipment_due))
        self.assertEqual(arrived["economy"]["materials"]["place-1"][RESOURCE_ID], 1)
        self.assertFalse(any(q["kind"] == "material_shipment" for q in arrived["queue"]))
        self.assertEqual(
            len([e for e in arrived["events"] if e["kind"] == "material_shipment_arrived"]),
            1,
        )

        supply_and_march = self.decision(
            world,
            adjudicator,
            MARSHAL,
            "i5-supply-march",
            supply_and_march_effects(),
        )
        self.assert_children(self, world, adjudicator, MARSHAL, "i5-supply-march", supply_and_march)
        moving = world.snapshot()
        army = next(a for a in moving["military"]["armies"] if a["id"] == ARMY)
        self.assertIsNone(army["location"])
        self.assertEqual(army["stance"], "marching")
        self.assertEqual(army["grain"], 19)
        march_due = army["journey"]["due"]

        travel = self.decision(
            world,
            adjudicator,
            MARSHAL,
            "i5-marshal-travel",
            [{"action": "travel", "to": TARGET}],
        )
        self.assert_children(self, world, adjudicator, MARSHAL, "i5-marshal-travel", travel)
        world.advance(march_due)
        at_battle = world.snapshot()
        army = next(a for a in at_battle["military"]["armies"] if a["id"] == ARMY)
        marshal = next(p for p in at_battle["persons"] if p["id"] == MARSHAL)
        self.assertEqual((army["location"], marshal["location"], army["stance"]), (TARGET, TARGET, "field"))
        self.assertEqual(len([e for e in at_battle["events"] if e["kind"] == "military_arrived"]), 1)

        battle = self.decision(
            world, adjudicator, MARSHAL, "i5-battle", [battle_effect()]
        )
        self.assert_children(self, world, adjudicator, MARSHAL, "i5-battle", battle)
        fought = world.snapshot()
        attacker = next(a for a in fought["military"]["armies"] if a["id"] == ARMY)
        defender = next(a for a in fought["military"]["armies"] if a["id"] == "army-2")
        self.assertEqual((attacker["strength"], defender["strength"], attacker["grain"]), (11, 0, 7))
        battle_records = [r for r in fought["military"]["records"] if r["kind"] == "battle"]
        self.assertEqual(len(battle_records), 2)
        self.assertTrue(any(r["event_id"] == e["id"] for r in battle_records for e in fought["events"] if e["kind"] == "military_battle"))

        next_ration = ((fought["time"] // DAY) + 1) * DAY
        world.advance(next_ration)
        rationed = world.snapshot()
        attacker = next(a for a in rationed["military"]["armies"] if a["id"] == ARMY)
        ration_loss = [
            r for r in rationed["military"]["records"]
            if r["kind"] == "rations" and r["army_id"] == ARMY and r["troops"] > 0
        ]
        self.assertEqual(attacker["strength"], 7)
        self.assertEqual(len(ration_loss), 1)
        self.assertEqual((ration_loss[0]["troops"], ration_loss[0]["grain"]), (4, 7))
        self.assertTrue(all(value == 0 for row in rationed["economy"]["material_ledger"]["lost"].values() for value in row.values()))

        final_trace = adjudicator.trace()
        for intent_id in (
            "i5-research",
            "i5-manufacture",
            "i5-material-shipment",
            "i5-supply-march",
            "i5-marshal-travel",
        ):
            proposal = next(p for p in final_trace["proposals"] if p["intent_id"] == intent_id)
            self.assertTrue(proposal["committed"]["tasks"])
            self.assertTrue(all(task["status"] == "completed" for task in proposal["committed"]["tasks"]))
        events = rationed["events"]
        child_ids = {
            adjudicator._child_id(intent, 1, index)
            for intent, count in (
                ("i5-research", 1),
                ("i5-manufacture", 1),
                ("i5-material-shipment", 1),
                ("i5-supply-march", 2),
                ("i5-marshal-travel", 1),
                ("i5-battle", 1),
            )
            for index in range(count)
        }
        self.assertTrue(any(e.get("cause_id") in child_ids and e["kind"] == "project_stage_completed" for e in events))
        self.assertTrue(any(e.get("cause_id") in child_ids and e["kind"] == "material_shipment_arrived" for e in events))
        self.assertTrue(any(e.get("cause_id") in child_ids and e["kind"] == "military_battle" for e in events))
        self.material_conservation(world)
        self.grain_conservation(rationed)
        self.assertEqual(initial["world_id"], rationed["world_id"])
        self.assertEqual(config["scenario_id"], "i5-research-manufacture-material-military-v1")

    def test_shortages_and_compound_rollback_preserve_all_business_state(self):
        config = synthetic_cross_chain_scenario()
        config["economy"]["labor_hours_per_day"]["place-0"] = 8
        world, adjudicator = self.world(config)
        before = world.snapshot()
        adjudicator.propose(FINANCE, "i5-labor-rollback", "duplicate labor reservation")
        version = adjudicator.record(
            FINANCE,
            "i5-labor-rollback",
            dict(
                world_id=before["world_id"],
                base_revision=before["revision"],
                ruling="成功",
                reason="test",
                goal="test",
                costs=[],
                benefits=[],
                effects=[
                    {"action": "start_production", "recipe_id": "forge_agricultural_tool", "quantity": 1},
                    {"action": "start_production", "recipe_id": "forge_agricultural_tool", "quantity": 1},
                ],
            ),
        )
        with self.assertRaises(DomainActionError) as error:
            adjudicator.commit(FINANCE, "i5-labor-rollback", version)
        self.assertEqual((error.exception.code, error.exception.effect_index), ("INSUFFICIENT_LABOR", 1))
        self.assertEqual(world.snapshot(), before)
        self.assertEqual(world.receipt(FINANCE, "i5-labor-rollback"), None)
        self.assertEqual(self.raw_state(world)["economy"]["tasks"], [])
        self.material_conservation(world)

        production_config = synthetic_cross_chain_scenario()
        production_config.pop("military", None)
        world, adjudicator = self.world(production_config)
        production = self.decision(
            world,
            adjudicator,
            FINANCE,
            "i5-single-production",
            [{"action": "start_production", "recipe_id": "forge_agricultural_tool", "quantity": 1}],
        )
        world.advance(production["effect"]["effects"][0]["due"])
        self.assertEqual(world.snapshot()["economy"]["materials"]["place-0"][RESOURCE_ID], 1)
        before = world.snapshot()
        intent = "i5-duplicate-shipment-rollback"
        adjudicator.propose(FINANCE, intent, "duplicate shipment")
        version = adjudicator.record(
            FINANCE,
            intent,
            dict(
                world_id=before["world_id"],
                base_revision=before["revision"],
                ruling="成功",
                reason="test",
                goal="test",
                costs=[],
                benefits=[],
                effects=[ship_manufactured_tool_effect(), ship_manufactured_tool_effect()],
            ),
        )
        with self.assertRaises(DomainActionError) as error:
            adjudicator.commit(FINANCE, intent, version)
        self.assertEqual((error.exception.code, error.exception.effect_index), ("INSUFFICIENT_MATERIALS", 1))
        self.assertEqual(world.snapshot(), before)
        self.assertNotIn("transport", world.snapshot()["economy"])
        self.assertEqual(world.receipt(FINANCE, intent), None)
        self.material_conservation(world)

    def test_project_interruption_burns_inputs_and_releases_tools(self):
        config = synthetic_cross_chain_scenario()
        config["staged_projects"]["projects"][PROJECT_ID]["stages"][0]["duration_seconds"] = DAY
        world, adjudicator = self.world(config)
        start = self.decision(world, adjudicator, FINANCE, "i5-interrupt-start", [start_research_effect()])
        self.assert_children(self, world, adjudicator, FINANCE, "i5-interrupt-start", start)
        world.advance(3_599)
        travel = self.decision(
            world,
            adjudicator,
            FINANCE,
            "i5-interrupt-departure",
            [{"action": "travel", "to": "place-1"}],
        )
        state = world.snapshot()
        task = state["projects"]["tasks"][0]
        run = task["runs"][0]
        self.assertEqual(task["status"], "interrupted")
        self.assertEqual(run["status"], "interrupted")
        self.assertEqual(run["ended_at"], 3_599)
        self.assertEqual(state["economy"]["materials"]["place-0"]["iron"], 19)
        self.assertEqual(state["economy"]["materials"]["place-0"]["anvil"], 1)
        self.assertEqual(state["projects"]["knowledge"], [])
        self.assertFalse(any(q["kind"] == "project_stage" for q in state["queue"]))
        self.assert_children(self, world, adjudicator, FINANCE, "i5-interrupt-departure", travel)
        self.material_conservation(world)


class RegisteredCrossChainBoundaryTests(unittest.TestCase):
    def test_registered_effect_contracts_compile_without_parallel_authority(self):
        from app.coordinator_scheduler import DOMAIN_ACTIONS

        config = synthetic_cross_chain_scenario()
        config["geography_sha256"] = source_digest(
            (Path(__file__).parents[1] / "data/geography.json").read_bytes()
        )
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        scenario = root / "scenario.json"
        scenario.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
        world = WorldStore(root / "world.sqlite", scenario)
        world.initialize()
        adjudicator = Adjudicator(world)
        effects = [
            start_research_effect(),
            {"action": "start_production", "recipe_id": "forge_agricultural_tool", "quantity": 1},
            ship_manufactured_tool_effect(),
            {"action": "military_supply", "army_id": ARMY, "quantity": 1},
            {"action": "military_move", "army_id": ARMY, "to": TARGET},
            battle_effect(),
        ]
        state = world.snapshot()
        if state is None:
            self.fail("compile-only contract requires an initialized snapshot")
        decision = dict(
            world_id=state["world_id"],
            base_revision=state["revision"],
            ruling="成功",
            reason="compile-only contract",
            goal="I5",
            costs=[],
            benefits=[],
            effects=effects,
        )
        self.assertEqual(adjudicator._compile(decision), effects)
        self.assertTrue(all(action["action"] in {a for values in DOMAIN_ACTIONS.values() for a in values}
                            for action in effects))
        self.assertIn("INSUFFICIENT_MATERIALS", DOMAIN_ACTIONS)
        self.assertIn("INSUFFICIENT_LABOR", DOMAIN_ACTIONS)
        self.assertIn("INSUFFICIENT_GRAIN", DOMAIN_ACTIONS)
        self.assertIn("HOSTILE_PRESENT", DOMAIN_ACTIONS)


if __name__ == "__main__":
    unittest.main()
