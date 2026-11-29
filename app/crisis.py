"""Opt-in crisis episode contracts and public projections.

Crisis data is a versioned extension of the local fictional world.  The
provider and actor stores never become crisis authority: WorldStore records
only durable, redacted references and recipient-local messages.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any

CRISIS_VERSION = 'p10-crisis-episode-v1'
CRISIS_MAX = 2**63 - 1
CRISIS_OUTCOMES = ('accepted', 'refused', 'unknown', 'concealed', 'uncertain')
CRISIS_VISIBILITIES = ('recipient', 'public')
CRISIS_PUBLIC_KEYS = (
    'version', 'episode_id', 'seed', 'rules_sha256', 'country_ids',
    'country_status', 'messages', 'commands',
    'responses', 'failures', 'artifacts', 'inheritances', 'transitions',
)


class CrisisSchemaError(ValueError):
    """Raised when an authored crisis extension is not exact and bounded."""


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False)


def crisis_digest(value):
    return hashlib.sha256(_canonical(value).encode('utf-8')).hexdigest()


def _text(value, maximum=2000):
    return type(value) is str and bool(value.strip()) and len(value) <= maximum


def _identifier(value, maximum=128):
    return type(value) is str and re.fullmatch(r'[a-z][a-z0-9_-]{0,127}', value) is not None and len(value) <= maximum


def _integer(value, minimum=0):
    return type(value) is int and minimum <= value <= CRISIS_MAX


def _require(condition, message):
    if not condition:
        raise CrisisSchemaError(message)


def validate_crisis_episode(declaration, countries):
    """Validate an authored, opt-in crisis declaration and return a copy."""
    _require(type(declaration) is dict, '危机声明必须为对象')
    fields = {
        'version', 'assumptions', 'episode_id', 'seed', 'country_ids',
        'decision_timeout_seconds', 'extinction_policy', 'stimuli',
    }
    _require(set(declaration) == fields, '危机声明字段必须精确完整')
    _require(declaration['version'] == CRISIS_VERSION, '未知危机版本')
    _require(_text(declaration['assumptions']), '危机假设必须为有界文字')
    _require(_identifier(declaration['episode_id'], 64), '危机episode_id非法')
    _require(_integer(declaration['seed']), '危机seed必须为有界非负整数')
    country_ids = [country.get('id') for country in countries]
    declared = declaration['country_ids']
    _require(type(declared) is list and declared == country_ids and len(declared) == len(set(declared)),
             '危机国家集合必须与开局国家按顺序一致')
    _require(_integer(declaration['decision_timeout_seconds'], 1)
             and declaration['decision_timeout_seconds'] <= 30 * 86400,
             '危机决定期限必须为有界正整数')
    _require(declaration['extinction_policy'] == 'all-offices-vacant',
             '当前危机版本仅支持所有职位空缺即国家灭绝')

    people: dict[str, dict[str, Any]] = {
        position['person_id']: dict(position, country_id=country['id'])
        for country in countries for position in country['positions']
    }
    stimuli = declaration['stimuli']
    _require(type(stimuli) is list and len(stimuli) <= 32, '危机stimuli必须为有界列表')
    seen = set()
    for stimulus in stimuli:
        _require(type(stimulus) is dict and set(stimulus) == {
            'id', 'at', 'sender_person_id', 'recipient_person_id', 'text', 'visibility'},
            '危机stimulus字段非法')
        _require(_identifier(stimulus['id'], 64) and stimulus['id'] not in seen,
                 '危机stimulus标识重复或非法')
        seen.add(stimulus['id'])
        _require(_integer(stimulus['at']) and stimulus['sender_person_id'] in people
                 and stimulus['recipient_person_id'] in people
                 and stimulus['sender_person_id'] != stimulus['recipient_person_id'],
                 '危机stimulus人物或时刻非法')
        _require(_text(stimulus['text']) and stimulus['visibility'] in CRISIS_VISIBILITIES,
                 '危机stimulus文字或可见性非法')
    try:
        return json.loads(_canonical(declaration))
    except (TypeError, ValueError, RecursionError):
        raise CrisisSchemaError('危机声明不是有限JSON') from None


def public_projection(ledger):
    """Return only redacted, durable crisis facts suitable for public state."""
    return {
        key: json.loads(_canonical(ledger[key]))
        for key in CRISIS_PUBLIC_KEYS
    }


def public_record(record):
    """Copy a record after rejecting accidental raw message payload fields."""
    forbidden = {'text', 'raw', 'secret', 'session', 'candidate', 'private_state'}

    def contains_forbidden(value):
        if type(value) is dict:
            return bool(forbidden & set(value)) or any(contains_forbidden(child) for child in value.values())
        if type(value) is list:
            return any(contains_forbidden(child) for child in value)
        return False

    if type(record) is not dict or contains_forbidden(record):
        raise CrisisSchemaError('危机公共记录不得携带私密载荷')
    return json.loads(_canonical(record))
