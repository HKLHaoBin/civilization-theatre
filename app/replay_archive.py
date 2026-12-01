"""Immutable, read-only replay archive admission.

The archive is an attested world snapshot plus the exact browser assets needed
for replay. Admission never initializes a world, creates a table, or opens a
write connection. The replay server keeps the admitted world file fingerprint
and refuses to serve after an external change.
"""
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
from contextlib import closing
import uuid


ARCHIVE_SCHEMA = 'replay-archive-v1'
ASSET_NAMES = frozenset(('world.sqlite', 'index.html', 'app.js', 'app.css'))
_REQUIRED_TABLES = frozenset(('snapshots', 'intents'))
_REQUIRED_STATE_KEYS = frozenset({
    'world_id', 'revision', 'time', 'horizon', 'status', 'mode',
    'countries', 'places', 'persons', 'events', 'queue', 'in_transit',
    'ledger', 'pathology', '_config', '_observations', '_messages',
})
_CARD_KEYS = frozenset(('values', 'interests', 'risk', 'mission'))
_SIDECAR_SUFFIXES = ('-wal', '-shm', '-journal')
_PERSON_OBSERVE_KEYS = frozenset(('name', 'country_id', 'office', 'location'))
_OBSERVATION_KEYS = frozenset(('id', 'time', 'text', 'source'))
_MESSAGE_KEYS = frozenset(('id', 'time', 'from', 'text'))
_PUBLIC_COUNTRY_KEYS = frozenset(('id', 'name', 'color'))
_PUBLIC_PLACE_KEYS = frozenset((
    'id', 'name', 'country_id', 'population', 'grain', 'x', 'y', 'neighbors'))
_ROUTE_STATE_KEYS = frozenset((
    'time', 'status', 'countries', 'places', 'persons', 'events',
    '_config', '_observations', '_messages'))
_EVENT_KEYS = frozenset(('id', 'time', 'kind', 'text'))
_TRACE_TABLES = frozenset(('dm_proposals', 'dm_decisions', 'dm_timeline'))
_TRACE_COLUMNS = {
    'snapshots': frozenset(('seq', 'state')),
    'intents': frozenset(('id', 'person', 'payload', 'receipt')),
    'dm_proposals': frozenset(('intent_id', 'world_id', 'person_id', 'text')),
    'dm_decisions': frozenset(('intent_id', 'version', 'data')),
    'dm_timeline': frozenset(('intent_id', 'kind', 'version', 'visible_from')),
}
_TRACE_DECISION_KEYS = frozenset((
    'world_id', 'base_revision', 'ruling', 'reason', 'goal',
    'costs', 'benefits', 'effects'))
_QUEUE_KEYS = frozenset(('id', 'seq', 'at', 'kind'))
_TRACE_RECEIPT_KEYS = frozenset((
    'world_id', 'person_id', 'intent_id', 'status', 'decision_version',
    'time', 'effect'))
_CRISIS_MESSAGE_KEYS = frozenset((
    'id', 'stimulus_id', 'intent_id', 'sender_person_id',
    'recipient_person_id', 'sender_country_id', 'recipient_country_id',
    'visibility', 'status', 'message_time', 'due_at', 'destination',
    'command_id', 'response_id', 'delivered_at', 'decision_due_at',
    'terminal_reason', 'resolved_revision', 'cause_ref'))
_CRISIS_MESSAGE_STATUSES = frozenset((
    'scheduled', 'sent', 'delivered', 'responded',
    'delivery_refused', 'cancelled_by_death'))
_ECONOMY_MAX = 2**63 - 1


class ReplayArchiveError(ValueError):
    """Stable admission/read error surfaced by the replay boundary."""

    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('DUPLICATE_JSON_KEY')
            result[key] = value
        return result

    def constant(_value):
        raise ValueError('NON_FINITE_JSON')

    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def _sha256_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        while True:
            chunk = stream.read(65536)
            if not chunk:
                return digest.hexdigest()
            digest.update(chunk)


def _sidecar_fingerprint(world_path):
    fingerprints = []
    for suffix in _SIDECAR_SUFFIXES:
        sidecar = Path(str(world_path) + suffix)
        try:
            if sidecar.is_symlink():
                fingerprints.append((suffix, 'symlink', None))
            elif not sidecar.exists():
                fingerprints.append((suffix, 'absent', None))
            elif not sidecar.is_file():
                fingerprints.append((suffix, 'other', None))
            else:
                fingerprints.append((suffix, 'file', _sha256_file(sidecar)))
        except OSError:
            fingerprints.append((suffix, 'unreadable', None))
    return tuple(fingerprints)


def _uses_wal_header(path):
    try:
        with path.open('rb') as stream:
            header = stream.read(20)
    except OSError:
        raise ReplayArchiveError('INVALID_FILE') from None
    return len(header) >= 20 and header[18:20] == b'\x02\x02'


def _canonical_world_id(value):
    if type(value) is not str:
        raise ReplayArchiveError('INVALID_WORLD_ID')
    try:
        parsed = uuid.UUID(value)
    except (ValueError, AttributeError, TypeError):
        raise ReplayArchiveError('INVALID_WORLD_ID') from None
    if str(parsed) != value:
        raise ReplayArchiveError('INVALID_WORLD_ID')
    return value


def _safe_file(path, code):
    try:
        candidate = Path(path)
        if candidate.is_symlink():
            raise ReplayArchiveError(code)
        resolved = candidate.resolve(strict=True)
    except (OSError, RuntimeError):
        raise ReplayArchiveError(code) from None
    except ReplayArchiveError:
        raise
    if resolved.is_symlink() or not resolved.is_file():
        raise ReplayArchiveError(code)
    return resolved


def _safe_directory(path, code):
    try:
        candidate = Path(path)
        if candidate.is_symlink():
            raise ReplayArchiveError(code)
        resolved = candidate.resolve(strict=True)
    except ReplayArchiveError:
        raise
    except (OSError, RuntimeError):
        raise ReplayArchiveError(code) from None
    if not resolved.is_dir() or resolved.is_symlink():
        raise ReplayArchiveError(code)
    return resolved


def _validate_card(person):
    card = person.get('card')
    if type(card) is not dict or set(card) != _CARD_KEYS:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if any(type(value) is not str for value in card.values()):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')


def _validate_person_observe_fields(person):
    if type(person) is not dict or not _PERSON_OBSERVE_KEYS <= set(person):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if (any(type(person[key]) is not str or not person[key].strip()
            for key in ('name', 'country_id', 'office'))
            or (person['location'] is not None
                and (type(person['location']) is not str or not person['location'].strip()))):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')


def _validate_persons(persons):
    person_ids = set()
    if type(persons) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    for person in persons:
        if (type(person) is not dict or type(person.get('id')) is not str
                or not person['id'] or person['id'] in person_ids):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        _validate_person_observe_fields(person)
        _validate_card(person)
        person_ids.add(person['id'])
    return person_ids


def _nonempty_text(value):
    return type(value) is str and bool(value.strip())


def _finite_number(value):
    if type(value) not in (int, float) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _economy_quantity(value):
    """Match the producer's bounded non-negative integer material contract."""
    return type(value) is int and 0 <= value <= _ECONOMY_MAX


def _validate_events(events):
    if type(events) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    event_ids = set()
    for event in events:
        if (type(event) is not dict or not _EVENT_KEYS <= set(event)
                or not _nonempty_text(event['id'])
                or event['id'] in event_ids
                or type(event['time']) is not int or event['time'] < 0
                or not _nonempty_text(event['kind'])
                or not _nonempty_text(event['text'])):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        event_ids.add(event['id'])


def _validate_edges(state, place_ids):
    if 'edges' not in state:
        return
    edges = state['edges']
    if type(edges) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    for edge in edges:
        if type(edge) is list:
            endpoints = edge if len(edge) == 2 else ()
        elif type(edge) is dict:
            endpoints = (edge.get('from'), edge.get('to'))
        else:
            endpoints = ()
        if (len(endpoints) != 2
                or any(not _nonempty_text(endpoint) or endpoint not in place_ids
                       for endpoint in endpoints)):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')


def _validate_queue(state):
    """Validate the common queue node shape consumed by Adjudicator.trace."""
    queue = state.get('queue')
    if type(queue) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    counter = state.get('_queue_seq') if '_queue_seq' in state else None
    if counter is not None and (type(counter) is not int or counter < 0):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    ids = set()
    sequences = set()
    for node in queue:
        if (type(node) is not dict or not _QUEUE_KEYS <= set(node)
                or type(node['seq']) is not int or node['seq'] < 1
                or (counter is not None and node['seq'] > counter)
                or not _nonempty_text(node['id'])
                or node['id'] != 'q-' + str(node['seq'])
                or node['id'] in ids or node['seq'] in sequences
                or type(node['at']) is not int or node['at'] < 0
                or not _nonempty_text(node['kind'])
                or ('cause_id' in node and not _nonempty_text(node['cause_id']))):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        ids.add(node['id'])
        sequences.add(node['seq'])


def _validate_public_state(state, persons, canonical_place_ids=None):
    countries = state.get('countries')
    places = state.get('places')
    if type(countries) is not list or type(places) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')

    country_ids = set()
    for country in countries:
        if (type(country) is not dict
                or not _PUBLIC_COUNTRY_KEYS <= set(country)
                or not _nonempty_text(country['id'])
                or country['id'] in country_ids
                or not _nonempty_text(country['name'])
                or not _nonempty_text(country['color'])):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        country_ids.add(country['id'])

    place_ids = set()
    for place in places:
        if (type(place) is not dict
                or not _PUBLIC_PLACE_KEYS <= set(place)
                or not _nonempty_text(place['id'])
                or place['id'] in place_ids
                or not _nonempty_text(place['name'])
                or not _nonempty_text(place['country_id'])
                or place['country_id'] not in country_ids
                or not _finite_number(place['population'])
                or place['population'] < 0
                or not _finite_number(place['grain'])
                or place['grain'] < 0
                or not _finite_number(place['x'])
                or not _finite_number(place['y'])
                or type(place['neighbors']) is not list):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        place_ids.add(place['id'])

    if (canonical_place_ids is not None
            and not place_ids <= canonical_place_ids):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    neighbor_ids = place_ids if canonical_place_ids is None else canonical_place_ids
    for place in places:
        for neighbor in place['neighbors']:
            if type(neighbor) is str:
                reference = neighbor
            elif type(neighbor) is dict:
                reference = neighbor.get('to')
            else:
                reference = None
            if not _nonempty_text(reference) or reference not in neighbor_ids:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')

    for person in persons:
        if person['country_id'] not in country_ids:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        if person['location'] is not None and person['location'] not in place_ids:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    return place_ids


def _validate_economy_state(state, place_ids):
    """Validate the economy fields consumed by committed trace rendering."""
    if 'economy' not in state:
        return
    economy = state['economy']
    if (type(economy) is not dict
            or not {'units', 'materials', 'tasks'} <= set(economy)):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')

    units = economy['units']
    if (type(units) is not dict or len(units) < 2 or 'grain' not in units
            or any(not _nonempty_text(resource) or not _nonempty_text(unit)
                   for resource, unit in units.items())):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    resources = set(units) - {'grain'}

    materials = economy['materials']
    if type(materials) is not dict or set(materials) != place_ids:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    for values in materials.values():
        if (type(values) is not dict or set(values) != resources
                or any(not _economy_quantity(value)
                       for value in values.values())):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')

    tasks = economy['tasks']
    if type(tasks) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    for task in tasks:
        if (type(task) is not dict
                or not {'status', 'place_id', 'reserved_inputs'} <= set(task)
                or task['status'] not in ('pending', 'completed')
                or not _nonempty_text(task['place_id'])
                or task['place_id'] not in place_ids
                or type(task['reserved_inputs']) is not dict
                or any(type(resource) is not str or resource not in resources
                       or not _economy_quantity(value)
                       for resource, value in task['reserved_inputs'].items())):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')


def _validate_economy_history(states):
    """Keep economy resource keys stable across the complete snapshot history."""
    expected = None
    for _sequence, state in states:
        economy = state.get('economy')
        if economy is None:
            continue
        schema = (
            frozenset(economy['units']),
            frozenset((place_id, frozenset(values))
                      for place_id, values in economy['materials'].items()),
        )
        if expected is None:
            expected = schema
        elif schema != expected:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')


def _validate_place_history(states):
    """Keep place identity and route references stable across snapshots."""
    if not states:
        return
    genesis_ids = {place['id'] for place in states[0][1]['places']}
    for _sequence, state in states:
        place_ids = {place['id'] for place in state['places']}
        if place_ids != genesis_ids:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        for node in state.get('queue', []):
            if type(node) is not dict:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            for key in ('place_id', 'destination', 'from', 'to'):
                value = node.get(key)
                if value is not None and (type(value) is not str or value not in place_ids):
                    raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            route = node.get('route')
            if route is not None and (
                    type(route) is not list
                    or any(type(place_id) is not str or place_id not in place_ids
                           for place_id in route)):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        for shipment in state.get('in_transit', []):
            if type(shipment) is not dict:
                continue
            for key in ('place_id', 'destination', 'from', 'to'):
                value = shipment.get(key)
                if value is not None and (type(value) is not str or value not in place_ids):
                    raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            route = shipment.get('route')
            if route is not None and (
                    type(route) is not list
                    or any(type(place_id) is not str or place_id not in place_ids
                           for place_id in route)):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')


def _validate_private_state(state, person_ids):
    # Replay observation projects these exact fields into the /api/person
    # response; validate them before WorldStore can receive malformed JSON.
    for key in ('_observations', '_messages'):
        records = state.get(key)
        if type(records) is not dict or set(records) != person_ids:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        required = _OBSERVATION_KEYS if key == '_observations' else _MESSAGE_KEYS
        for owner, entries in records.items():
            if type(entries) is not list:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            for entry in entries:
                if (type(entry) is not dict or not required <= set(entry)
                        or not _nonempty_text(entry['id'])
                        or type(entry['time']) is not int or entry['time'] < 0
                        or not _nonempty_text(entry['text'])):
                    raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
                if key == '_observations':
                    if not _nonempty_text(entry['source']):
                        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
                elif not _nonempty_text(entry['from']) or entry['from'] not in person_ids:
                    raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')


def _validate_crisis_state(state, person_ids):
    """Validate crisis records and their private-message identity joins."""
    crisis = state.get('_crisis')
    tagged_messages = [
        entry
        for entries in state['_messages'].values()
        for entry in entries
        if type(entry) is dict and 'crisis_message_id' in entry
    ]
    if crisis is None:
        if tagged_messages:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        return
    if type(crisis) is not dict or type(crisis.get('messages')) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    country_ids = {country['id'] for country in state['countries']}
    place_ids = {place['id'] for place in state['places']}
    messages = {}
    for message in crisis['messages']:
        if (type(message) is not dict or not _CRISIS_MESSAGE_KEYS <= set(message)
                or not _nonempty_text(message['id'])
                or message['id'] in messages
                or (message['stimulus_id'] is not None
                    and not _nonempty_text(message['stimulus_id']))
                or (message['intent_id'] is not None
                    and not _nonempty_text(message['intent_id']))
                or message['sender_person_id'] not in person_ids
                or message['recipient_person_id'] not in person_ids
                or message['sender_person_id'] == message['recipient_person_id']
                or message['sender_country_id'] not in country_ids
                or message['recipient_country_id'] not in country_ids
                or message['visibility'] not in ('recipient', 'public')
                or message['status'] not in _CRISIS_MESSAGE_STATUSES
                or type(message['message_time']) is not int
                or message['message_time'] < 0
                or type(message['due_at']) is not int
                or message['due_at'] < message['message_time']
                or not _nonempty_text(message['destination'])
                or message['destination'] not in place_ids
                or (message['command_id'] is not None
                    and not _nonempty_text(message['command_id']))
                or (message['response_id'] is not None
                    and not _nonempty_text(message['response_id']))
                or (message['delivered_at'] is not None
                    and (type(message['delivered_at']) is not int
                         or message['delivered_at'] < 0))
                or (message['decision_due_at'] is not None
                    and (type(message['decision_due_at']) is not int
                         or message['decision_due_at'] < message['due_at']))
                or (message['resolved_revision'] is not None
                    and (type(message['resolved_revision']) is not int
                         or message['resolved_revision'] < 1))
                or type(message['cause_ref']) is not dict):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        messages[message['id']] = message

    command_ids = {
        record['id'] for record in crisis.get('commands', [])
        if type(record) is dict and _nonempty_text(record.get('id'))
    }
    response_records = crisis.get('responses')
    if type(response_records) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    responses = {}
    for response in response_records:
        response_id = response.get('id') if type(response) is dict else None
        message_id = response.get('message_id') if type(response) is dict else None
        if (type(response) is not dict
                or not _nonempty_text(response_id)
                or response_id in responses
                or not _nonempty_text(message_id)
                or message_id not in messages):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        responses[response_id] = response
    for message in messages.values():
        if (message['command_id'] is not None
                and message['command_id'] not in command_ids):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')

    private_by_crisis = {}
    for owner, entries in state['_messages'].items():
        for entry in entries:
            if 'crisis_message_id' in entry:
                reference = entry['crisis_message_id']
            elif entry.get('id') in messages:
                # Crisis identity is carried by the private row id as well as
                # the optional tag. Never let an untagged scheduled/sent row
                # masquerade as a delivered message.
                reference = entry['id']
            else:
                continue
            if type(reference) is not str or not reference or reference not in messages:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            message = messages[reference]
            if reference in private_by_crisis:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            if (entry.get('id') != reference
                    or owner != message['recipient_person_id']
                    or entry.get('from') != message['sender_person_id']
                    or entry.get('command_id') != message['command_id']):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            if not (message['status'] in ('delivered', 'responded')
                    or (message['status'] == 'cancelled_by_death'
                        and message['delivered_at'] is not None)):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            private_by_crisis[reference] = entry

    for response_id, response in responses.items():
        message = messages[response['message_id']]
        if (message['status'] != 'responded'
                or message['response_id'] != response_id):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')

    for message_id, message in messages.items():
        status = message['status']
        response_id = message['response_id']
        if status == 'responded':
            if (not _nonempty_text(response_id)
                    or response_id not in responses
                    or responses[response_id]['message_id'] != message_id):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        elif response_id is not None:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        if status in ('scheduled', 'sent'):
            if (message['delivered_at'] is not None
                    or message['decision_due_at'] is not None):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        elif status in ('delivered', 'responded'):
            if (type(message['delivered_at']) is not int
                    or type(message['decision_due_at']) is not int
                    or message_id not in private_by_crisis):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        elif status == 'cancelled_by_death' and message['delivered_at'] is not None:
            if message_id not in private_by_crisis:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')


def _validate_military_state(state):
    """Validate the military projection used by WorldStore observation reads."""
    config = state['_config']
    declared = config.get('military')
    supplied_present = 'military' in state
    supplied = state.get('military')
    if declared is None:
        if supplied_present:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        return
    if type(declared) is not dict or not supplied_present or supplied is None:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if type(supplied) is not dict or not {
            'version', 'rules', 'control', 'armies', 'records'} <= set(supplied):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if (type(supplied['version']) is not str
            or supplied['version'] != declared.get('version')
            or supplied['rules'] != declared):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    rules = supplied['rules']
    if (type(rules) is not dict or type(rules.get('version')) is not str
            or not _nonempty_text(rules['version'])
            or type(rules.get('armies')) is not list):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    countries = {country['id'] for country in state['countries']}
    places = {place['id'] for place in state['places']}
    initial = {}
    for army in rules['armies']:
        if (type(army) is not dict
                or not {'id', 'name', 'country_id', 'location', 'strength', 'grain'} <= set(army)
                or not _nonempty_text(army['id'])
                or army['id'] in initial
                or not _nonempty_text(army['name'])
                or army['country_id'] not in countries
                or army['location'] not in places
                or any(type(army[key]) is not int or army[key] < 0
                       for key in ('strength', 'grain'))):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        initial[army['id']] = army
    armies = supplied['armies']
    if type(armies) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    seen = set()
    for army in armies:
        if (type(army) is not dict
                or not {'id', 'name', 'country_id', 'location', 'strength', 'grain',
                        'stance', 'journey'} <= set(army)
                or not _nonempty_text(army['id'])
                or army['id'] in seen
                or army['id'] not in initial
                or army['name'] != initial[army['id']]['name']
                or army['country_id'] != initial[army['id']]['country_id']
                or any(type(army[key]) is not int or army[key] < 0
                       for key in ('strength', 'grain'))
                or army['stance'] not in ('field', 'garrison', 'marching')):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        location = army['location']
        journey = army['journey']
        if journey is None:
            if location not in places:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        elif (type(journey) is not dict
              or not {'from', 'to', 'route', 'departed_at', 'due', 'node', 'cause_id'} <= set(journey)
              or location is not None
              or army['stance'] != 'marching'
              or journey['from'] not in places or journey['to'] not in places
              or type(journey['route']) is not list or len(journey['route']) < 2
              or journey['route'][0] != journey['from']
              or journey['route'][-1] != journey['to']
              or any(place_id not in places for place_id in journey['route'])
              or type(journey['departed_at']) is not int
              or type(journey['due']) is not int
              or journey['departed_at'] < 0 or journey['departed_at'] > journey['due']
              or not _nonempty_text(journey['cause_id'])
              or type(journey['node']) is not dict):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        seen.add(army['id'])
    if set(seen) != set(initial):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    control = supplied['control']
    if (type(control) is not dict or set(control) != places
            or any(control[place_id] not in countries for place_id in places)):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    records = supplied['records']
    if type(records) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    record_ids = set()
    event_ids = {event['id'] for event in state['events']}
    for record in records:
        if (type(record) is not dict
                or not {'event_id', 'army_id', 'kind', 'troops', 'grain',
                        'place_id', 'controller'} <= set(record)
                or not _nonempty_text(record['event_id'])
                or record['event_id'] in record_ids
                or record['event_id'] not in event_ids
                or record['army_id'] not in seen
                or record['kind'] not in ('supply', 'rations', 'battle', 'control')
                or record['place_id'] not in places
                or any(type(record[key]) is not int or record[key] < 0
                       for key in ('troops', 'grain'))
                or (record['controller'] is not None
                    and record['controller'] not in countries)):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        record_ids.add(record['event_id'])


def _validate_auxiliary_state(state, person_ids, genesis):
    """Reject raw state that would fail WorldStore observation preparation."""
    if type(state.get('_config')) is not dict:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    _validate_military_state(state)
    try:
        from .world import WorldStore, _crisis_check
        WorldStore._check_frozen_military(state, genesis)
        crisis_state = _strict_json(json.dumps(state, ensure_ascii=False,
                                               allow_nan=False))
        crisis_genesis = _strict_json(json.dumps(genesis, ensure_ascii=False,
                                                  allow_nan=False))
        _crisis_check(crisis_state, crisis_genesis)
        from .world import _lifecycle_shape
        _lifecycle_shape(state, genesis)
    except Exception:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE') from None
    if '_lifecycle' in state and type(state['_lifecycle']) is not dict:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if set(state['_observations']) != person_ids or set(state['_messages']) != person_ids:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    _validate_crisis_state(state, person_ids)


def _validate_route_state(state, *, canonical_place_ids=None):
    """Validate the common state shape consumed by replay read routes."""
    if type(state) is not dict or not _ROUTE_STATE_KEYS <= set(state):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if (type(state['time']) is not int or state['time'] < 0
            or type(state['status']) is not str or not state['status'].strip()
            or type(state['_config']) is not dict):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if any(type(state[key]) is not list
           for key in ('countries', 'places', 'persons', 'events')):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if any(type(state[key]) is not dict for key in ('_observations', '_messages')):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if 'queue' in state:
        _validate_queue(state)
    person_ids = _validate_persons(state['persons'])
    place_ids = _validate_public_state(
        state, state['persons'], canonical_place_ids)
    _validate_economy_state(state, place_ids)
    _validate_events(state['events'])
    _validate_edges(state, place_ids)
    _validate_private_state(state, person_ids)
    return person_ids


def _validate_state(state, sequence, world_id, *, canonical_place_ids=None):
    if type(state) is not dict or not _REQUIRED_STATE_KEYS <= set(state):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if state.get('world_id') != world_id or type(state.get('revision')) is not int:
        raise ReplayArchiveError('WORLD_MISMATCH')
    if state['revision'] != sequence or state['revision'] < 1:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if (type(state['time']) is not int or state['time'] < 0
            or type(state['horizon']) is not int or state['horizon'] < 0
            or type(state['status']) is not str or type(state['mode']) is not str):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    for key in ('countries', 'places', 'persons', 'events', 'queue', 'in_transit'):
        if type(state[key]) is not list:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    for key in ('ledger', 'pathology', '_observations', '_messages'):
        if type(state[key]) is not dict:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    return _validate_route_state(state, canonical_place_ids=canonical_place_ids)


def _validate_legacy_state(state, sequence, world_id, *, canonical_place_ids=None):
    """Keep the original four-file manifest compatible with old fixtures."""
    if (type(state) is not dict or state.get('world_id') != world_id
            or type(state.get('revision')) is not int
            or state['revision'] != sequence or state['revision'] < 1):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    persons = state.get('persons')
    if type(persons) is not list:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    return _validate_route_state(state, canonical_place_ids=canonical_place_ids)


def _table_columns(db, table):
    return {row[0] for row in db.execute(
        'SELECT name FROM pragma_table_info(?)', (table,))}


def _canonical_place_ids(db):
    """Load the immutable geography registry written beside snapshots."""
    tables = {row[0] for row in db.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    if 'world_constants' not in tables:
        return None
    if not {'key', 'value', 'sha256'} <= _table_columns(db, 'world_constants'):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    rows = db.execute(
        "SELECT value,sha256 FROM world_constants WHERE key='geography'").fetchall()
    if len(rows) != 1:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    raw, expected = rows[0]
    if (type(raw) is not str or type(expected) is not str
            or re.fullmatch(r'[0-9a-f]{64}', expected) is None
            or hashlib.sha256(raw.encode('utf-8')).hexdigest() != expected):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    try:
        geography = _strict_json(raw)
    except (TypeError, ValueError, UnicodeError, RecursionError, OverflowError):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE') from None
    if type(geography) is not dict or not geography:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    place_ids = set(geography)
    if any(not _nonempty_text(place_id) for place_id in place_ids):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    for place_id, place in geography.items():
        if (type(place) is not dict or place.get('id') != place_id
                or type(place.get('neighbors')) is not list):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        for neighbor in place['neighbors']:
            if (type(neighbor) is not dict
                    or not _nonempty_text(neighbor.get('to'))
                    or neighbor['to'] not in place_ids):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    return place_ids


def _validate_trace_decision(raw):
    try:
        decision = _strict_json(raw)
    except (TypeError, ValueError, UnicodeError, RecursionError, OverflowError):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE') from None
    if (type(decision) is not dict or set(decision) != _TRACE_DECISION_KEYS
            or not _nonempty_text(decision['world_id'])
            or type(decision['base_revision']) is not int
            or decision['base_revision'] < 1
            or not _nonempty_text(decision['reason'])
            or len(decision['reason']) > 8000
            or not _nonempty_text(decision['goal'])
            or len(decision['goal']) > 8000
            or type(decision['costs']) is not list
            or len(decision['costs']) > 8
            or type(decision['benefits']) is not list
            or len(decision['benefits']) > 8
            or type(decision['effects']) is not list
            or not 1 <= len(decision['effects']) <= 8
            or any(type(effect) is not dict for effect in decision['effects'])):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if decision['ruling'] not in ('大失败', '失败', '成功', '大成功'):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if any(not _nonempty_text(text) or len(text) > 8000
           for text in decision['costs'] + decision['benefits']):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    for effect in decision['effects']:
        if ('due' in effect
                and (type(effect['due']) is not int or effect['due'] < 0)):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    return decision


def _validate_trace_receipt(raw, world_id, intent_id, person_id, *, require_effect):
    try:
        receipt = _strict_json(raw)
    except (TypeError, ValueError, UnicodeError, RecursionError, OverflowError):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE') from None
    if (type(receipt) is not dict or not _TRACE_RECEIPT_KEYS <= set(receipt)
            or receipt['world_id'] != world_id
            or receipt['person_id'] != person_id
            or receipt['intent_id'] != intent_id
            or receipt.get('status') != 'committed'
            or type(receipt['decision_version']) is not int
            or receipt['decision_version'] < 1
            or type(receipt['time']) is not int or receipt['time'] < 0
            or type(receipt['effect']) is not dict):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    if require_effect:
        effects = receipt['effect'].get('effects')
        if (type(effects) is not list or not 1 <= len(effects) <= 8
                or any(type(effect) is not dict for effect in effects)):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        if any('due' in effect
               and (type(effect['due']) is not int or effect['due'] < 0)
               for effect in effects):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    return receipt


def _validate_trace_tables(db, states, world_id):
    """Validate optional adjudication tables before replay readiness."""
    tables = {row[0] for row in db.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    if not (_TRACE_TABLES & tables):
        return
    if not _TRACE_TABLES <= tables:
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    for table, required in _TRACE_COLUMNS.items():
        if not required <= _table_columns(db, table):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')

    people_by_revision = {
        sequence: {person['id'] for person in state['persons']}
        for sequence, state in states}
    max_revision = states[-1][0]
    intent_rows = {}
    for intent_id, person_id, payload, raw_receipt in db.execute(
            'SELECT id,person,payload,receipt FROM intents'):
        if not _nonempty_text(intent_id) or intent_id in intent_rows:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        intent_rows[intent_id] = (person_id, payload, raw_receipt)

    proposal_rows = {}
    for intent_id, row_world, person_id, text in db.execute(
            'SELECT intent_id,world_id,person_id,text FROM dm_proposals'):
        if (not _nonempty_text(intent_id) or intent_id in proposal_rows
                or row_world != world_id or not _nonempty_text(person_id)
                or not _nonempty_text(text) or intent_id not in intent_rows
                or intent_rows[intent_id][0] != person_id):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        proposal_rows[intent_id] = (person_id, text)

    decision_rows = {}
    for intent_id, version, raw in db.execute(
            'SELECT intent_id,version,data FROM dm_decisions'):
        key = (intent_id, version)
        if (not _nonempty_text(intent_id) or type(version) is not int or version < 1
                or key in decision_rows or intent_id not in proposal_rows):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        decision = _validate_trace_decision(raw)
        if decision['world_id'] != world_id:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        decision_rows[key] = decision

    timeline_rows = {}
    for intent_id, kind, version, visible_from in db.execute(
            'SELECT intent_id,kind,version,visible_from FROM dm_timeline'):
        key = (intent_id, kind, version)
        if (not _nonempty_text(intent_id) or kind not in ('proposal', 'decision', 'commit')
                or type(version) is not int
                or (kind == 'proposal' and version != 0)
                or (kind in ('decision', 'commit') and version < 1)
                or type(visible_from) is not int or not 1 <= visible_from <= max_revision
                or key in timeline_rows or intent_id not in intent_rows):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        timeline_rows[key] = visible_from

    for intent_id in proposal_rows:
        if (intent_id, 'proposal', 0) not in timeline_rows:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
    for intent_id, version in decision_rows:
        if (intent_id, 'decision', version) not in timeline_rows:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')

    for intent_id in proposal_rows:
        proposal_visible = timeline_rows[(intent_id, 'proposal', 0)]
        decisions = sorted(
            (version, timeline_rows[(intent_id, 'decision', version)])
            for current_intent, version in decision_rows
            if current_intent == intent_id)
        if [version for version, _visible in decisions] != list(
                range(1, len(decisions) + 1)):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        previous_visible = proposal_visible
        for version, visible in decisions:
            if (visible < proposal_visible
                    or (version > 1 and visible <= previous_visible)):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            if decision_rows[(intent_id, version)]['base_revision'] > visible:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            previous_visible = visible
        commits = [
            (version, visible)
            for (current_intent, kind, version), visible in timeline_rows.items()
            if current_intent == intent_id and kind == 'commit'
        ]
        if len(commits) > 1:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        if commits:
            if not decisions:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            commit_version, commit_visible = commits[0]
            if (commit_visible <= proposal_visible
                    or commit_version != decisions[-1][0]
                    or any(visible >= commit_visible
                           for _version, visible in decisions)
                    or (decision_rows[(intent_id, commit_version)]['base_revision'] + 1
                        != commit_visible)):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')

    for (intent_id, kind, version), visible_from in timeline_rows.items():
        if kind == 'proposal':
            proposal = proposal_rows.get(intent_id)
            if proposal is None:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            person_id, _text = proposal
            if any(person_id not in people for seq, people in people_by_revision.items()
                   if seq >= visible_from):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        elif kind == 'decision' and (intent_id, version) not in decision_rows:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        elif kind == 'commit' and (
                intent_id not in proposal_rows
                or (intent_id, version) not in decision_rows):
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')

    decoded_receipts = {}
    queue_required = False
    for intent_id, (person_id, _payload, raw_receipt) in intent_rows.items():
        if intent_id in proposal_rows and raw_receipt is not None:
            receipt = _validate_trace_receipt(
                raw_receipt, world_id, intent_id, person_id,
                require_effect=intent_id in proposal_rows)
            decoded_receipts[intent_id] = receipt
            queue_required = queue_required or any(
                'due' in effect for effect in receipt['effect']['effects'])

    if queue_required:
        for _sequence, state in states:
            if 'queue' not in state:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            _validate_queue(state)

    for intent_id in proposal_rows:
        commits = [key for key in timeline_rows
                   if key[0] == intent_id and key[1] == 'commit']
        if len(commits) > 1:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        receipt = decoded_receipts.get(intent_id)
        if receipt is not None and not commits:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        if commits:
            if receipt is None or receipt['decision_version'] != commits[0][2]:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')


def _validate_database(path, world_id, *, strict, immutable=False):
    uri = path.as_uri() + ('?mode=ro&immutable=1' if immutable else '?mode=ro')
    try:
        with closing(sqlite3.connect(uri, uri=True, timeout=0)) as db:
            tables = {row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")}
            if not _REQUIRED_TABLES <= tables:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            if not _TRACE_COLUMNS['snapshots'] <= _table_columns(db, 'snapshots'):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            if not _TRACE_COLUMNS['intents'] <= _table_columns(db, 'intents'):
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            canonical_place_ids = _canonical_place_ids(db)
            rows = db.execute(
                'SELECT seq,state FROM snapshots ORDER BY seq').fetchall()
            if not rows:
                raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
            expected = 1
            validated_states = []
            genesis = None
            for sequence, raw in rows:
                if type(sequence) is not int or sequence != expected or type(raw) is not str:
                    raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
                try:
                    state = _strict_json(raw)
                except (TypeError, ValueError, UnicodeError, RecursionError, OverflowError):
                    raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE') from None
                if strict:
                    person_ids = _validate_state(
                        state, sequence, world_id,
                        canonical_place_ids=canonical_place_ids)
                else:
                    person_ids = _validate_legacy_state(
                        state, sequence, world_id,
                        canonical_place_ids=canonical_place_ids)
                if genesis is None:
                    genesis = state
                _validate_auxiliary_state(state, person_ids, genesis)
                validated_states.append((sequence, state))
                expected += 1
            _validate_place_history(validated_states)
            _validate_economy_history(validated_states)
            _validate_trace_tables(db, validated_states, world_id)
    except ReplayArchiveError:
        raise
    except (OSError, sqlite3.Error, TypeError, ValueError):
        raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE') from None


@dataclass(frozen=True)
class ReplayArchive:
    manifest_path: Path
    data_dir: Path
    web_root: Path
    world_path: Path
    world_id: str
    schema: str
    web_blobs: dict
    world_sha256: str
    sidecar_fingerprint: tuple = ()
    immutable_readonly: bool = False

    @classmethod
    def open(cls, source_manifest, data_dir, web_root):
        manifest_path = _safe_file(source_manifest, 'INVALID_REPLAY_INPUT')
        if manifest_path.stat().st_size > 16384:
            raise ReplayArchiveError('INVALID_MANIFEST')
        data = _safe_directory(data_dir, 'INVALID_INPUT')
        web = _safe_directory(web_root, 'INVALID_INPUT')
        try:
            manifest = _strict_json(manifest_path.read_text(encoding='utf-8'))
        except (OSError, UnicodeError, TypeError, ValueError, RecursionError, OverflowError):
            raise ReplayArchiveError('INVALID_MANIFEST') from None
        if type(manifest) is not dict:
            raise ReplayArchiveError('INVALID_MANIFEST')
        schema = manifest.get('schema')
        legacy_manifest = schema is None
        if schema is None:
            if set(manifest) != {'world_id', 'files'}:
                raise ReplayArchiveError('INVALID_MANIFEST')
            schema = ARCHIVE_SCHEMA
        elif set(manifest) != {'schema', 'world_id', 'files'} or schema != ARCHIVE_SCHEMA:
            raise ReplayArchiveError('INCOMPATIBLE_ARCHIVE')
        world_id = _canonical_world_id(manifest.get('world_id'))
        files = manifest.get('files')
        if type(files) is not dict or set(files) != ASSET_NAMES:
            raise ReplayArchiveError('INVALID_MANIFEST')
        attested_world_sha256 = files['world.sqlite']
        blobs = {}
        for name, expected in files.items():
            if (type(expected) is not str
                    or re.fullmatch(r'[0-9a-f]{64}', expected) is None):
                raise ReplayArchiveError('INVALID_DIGEST')
            root = data if name == 'world.sqlite' else web
            file = _safe_file(root / name, 'INVALID_FILE')
            try:
                raw = file.read_bytes()
            except OSError:
                raise ReplayArchiveError('INVALID_FILE') from None
            if hashlib.sha256(raw).hexdigest() != expected:
                raise ReplayArchiveError('SOURCE_MISMATCH')
            if name != 'world.sqlite':
                blobs[name] = raw
        world_path = data / 'world.sqlite'
        sidecar_fingerprint = _sidecar_fingerprint(world_path)
        if any(kind != 'absent' for _, kind, _ in sidecar_fingerprint):
            raise ReplayArchiveError('UNSAFE_SIDECAR')
        immutable_readonly = _uses_wal_header(world_path)
        _validate_database(world_path, world_id, strict=not legacy_manifest,
                           immutable=immutable_readonly)
        if _sidecar_fingerprint(world_path) != sidecar_fingerprint:
            raise ReplayArchiveError('UNSAFE_SIDECAR')
        try:
            final_world_sha256 = _sha256_file(world_path)
        except OSError:
            raise ReplayArchiveError('INVALID_FILE') from None
        if final_world_sha256 != attested_world_sha256:
            raise ReplayArchiveError('SOURCE_MISMATCH')
        if _sidecar_fingerprint(world_path) != sidecar_fingerprint:
            raise ReplayArchiveError('UNSAFE_SIDECAR')
        return cls(manifest_path, data, web, world_path, world_id,
                   schema, blobs, attested_world_sha256, sidecar_fingerprint,
                   immutable_readonly)

    def assert_unchanged(self):
        if self.world_path.is_symlink() or not self.world_path.is_file():
            raise ReplayArchiveError('ARCHIVE_CHANGED')
        try:
            current = _sha256_file(self.world_path)
        except OSError:
            raise ReplayArchiveError('ARCHIVE_CHANGED') from None
        if current != self.world_sha256:
            raise ReplayArchiveError('ARCHIVE_CHANGED')
        if _sidecar_fingerprint(self.world_path) != self.sidecar_fingerprint:
            raise ReplayArchiveError('ARCHIVE_CHANGED')
