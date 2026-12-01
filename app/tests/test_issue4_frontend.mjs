import assert from 'node:assert/strict';
import {boot} from '../web/app.js';

class Element {
  constructor(tag) {
    this.tagName = String(tag).toLowerCase();
    this.children = [];
    this.listeners = new Map();
    this.attributes = new Map();
    this._value = '';
    this.disabled = false;
    this.hidden = false;
    this.textContent = '';
    this.className = '';
    this.style = {};
    this.classList = {toggle: (name, enabled) => {
      const names = new Set(this.className.split(/\s+/).filter(Boolean));
      if (enabled) names.add(name); else names.delete(name);
      this.className = [...names].join(' ');
    }};
  }

  get value() {
    if (this.tagName === 'select') {
      return (this.children.find(child => child.selected) || this.children[0])?.value || '';
    }
    return this._value;
  }

  set value(value) {
    if (this.tagName === 'select') {
      let found = false;
      for (const child of this.children) {
        child.selected = child.value === String(value);
        found ||= child.selected;
      }
      if (!found) for (const child of this.children) child.selected = false;
    } else {
      this._value = String(value);
    }
  }

  append(...children) {
    for (const child of children) {
      if (this.tagName === 'select' && child.selected) {
        for (const old of this.children) old.selected = false;
      }
      this.children.push(child);
    }
  }

  replaceChildren(...children) {
    this.children = [];
    this.append(...children);
  }

  setAttribute(name, value) {
    this.attributes.set(name, String(value));
  }

  getAttribute(name) {
    return this.attributes.get(name) ?? null;
  }

  addEventListener(name, handler) {
    const handlers = this.listeners.get(name) || [];
    handlers.push(handler);
    this.listeners.set(name, handlers);
  }

  removeEventListener(name, handler) {
    this.listeners.set(name, (this.listeners.get(name) || []).filter(item => item !== handler));
  }

  querySelectorAll() {
    return [];
  }

  async fire(name) {
    const event = {preventDefault() {}};
    const pending = [];
    for (const handler of this.listeners.get(name) || []) {
      const result = handler(event);
      if (result && typeof result.then === 'function') pending.push(result);
    }
    await Promise.all(pending);
  }
}

class FakeDocument {
  constructor() {
    this.nodes = new Map();
    this.hidden = false;
    this.defaultView = {
      addEventListener() {},
      removeEventListener() {},
    };
  }

  add(id, tag = 'div') {
    const node = new Element(tag);
    node.id = id;
    this.nodes.set(id, node);
    return node;
  }

  getElementById(id) {
    const node = this.nodes.get(id);
    if (!node) throw new Error(`missing element ${id}`);
    return node;
  }

  createElement(tag) {
    return new Element(tag);
  }

  createElementNS(_namespace, tag) {
    return new Element(tag);
  }
}

function makeDocument() {
  const document = new FakeDocument();
  for (const id of [
    'model-mode', 'day-status', 'world-version', 'step', 'run', 'pause', 'app-status', 'retry',
    'workspace', 'country-select', 'person-select', 'map', 'map-legend',
    'place-detail', 'map-status', 'pathology-identity', 'world-metrics', 'person-card',
    'person-identity', 'card-fields', 'card-form', 'save-card', 'reset-card', 'card-feedback',
    'observations', 'person-status', 'events', 'replay', 'latest', 'replay-value',
    'replay-status', 'causality', 'causality-status', 'limitations', 'settings-note',
  ]) document.add(id, id === 'map' ? 'svg' : id === 'card-form' ? 'form' : id.includes('select') ? 'select' : 'div');
  const form = document.getElementById('card-form');
  const fields = new Map();
  for (const key of ['values', 'interests', 'risk', 'mission']) {
    const field = new Element('textarea');
    field.name = key;
    fields.set(key, field);
  }
  form.elements = {namedItem: name => fields.get(name)};
  return {document, fields};
}

function response(value) {
  return {ok: true, status: 200, json: async () => value};
}

const state = {
  world_id: '00000000-0000-4000-8000-000000000004',
  revision: 1,
  time: 0,
  status: 'user_paused',
  countries: [{id: 'country-1', name: '测试国', color: '#245f4c'}],
  places: [{id: 'place-1', name: '测试城', country_id: 'country-1', population: 1, grain: 1, x: 1, y: 1, neighbors: []}],
  persons: [{id: 'person-1', name: '测试君主', country_id: 'country-1', office: 'king', location: 'place-1', card: {values: '价值', interests: '利益', risk: '风险', mission: '使命'}}],
  events: [],
  in_transit: [],
  pathology: {},
};

const {document, fields} = makeDocument();
const writes = [];
const fetcher = async (path, options = {}) => {
  if (options.method === 'POST') writes.push({path, options});
  if (path === '/api/meta') return response({mode: 'scripted-pi', csrf: 'synthetic-csrf', limitations: []});
  if (path === '/api/state') return response(state);
  if (path === '/api/person?id=person-1&seq=1') {
    return response({revision: 1, time: 0, person: state.persons[0], observations: [], messages: [], contacts: []});
  }
  throw new Error(`unexpected request ${path}`);
};

const app = boot(document, fetcher);
await app.ready;
for (const field of fields.values()) field.value = '   ';

let unhandled;
const onUnhandled = reason => { unhandled = reason; };
process.on('unhandledRejection', onUnhandled);
await document.getElementById('card-form').fire('submit');
for (let index = 0; index < 12; index++) await Promise.resolve();
process.off('unhandledRejection', onUnhandled);
app.dispose();

assert.equal(unhandled, undefined, 'blank card submission must not create an unhandled rejection');
assert.match(document.getElementById('card-feedback').textContent, /非空字符串/);
assert.equal(writes.length, 0, 'local validation must reject before POST');
assert.equal(document.getElementById('card-fields').disabled, false, 'local validation must keep the editor enabled');
assert.equal(document.getElementById('save-card').disabled, false, 'local validation must keep the save control enabled');

for (const field of fields.values()) field.value = 'x'.repeat(2001);
await document.getElementById('card-form').fire('submit');
for (let index = 0; index < 12; index++) await Promise.resolve();
assert.match(document.getElementById('card-feedback').textContent, /非空字符串/);
assert.equal(writes.length, 0, 'overlong local validation must reject before POST');
assert.equal(document.getElementById('card-fields').disabled, false, 'overlong validation must keep the editor enabled');
assert.equal(document.getElementById('save-card').disabled, false, 'overlong validation must keep the save control enabled');

for (const field of fields.values()) field.value = '有效修改';
await document.getElementById('card-form').fire('submit');
for (let index = 0; index < 12; index++) await Promise.resolve();
assert.equal(writes.length, 1, 'the genuine request failure must reach the server boundary');
assert.equal(document.getElementById('card-fields').disabled, true, 'server failure must use the generic unhealthy path');
assert.equal(document.getElementById('save-card').disabled, true, 'server failure must disable writes');
console.log('issue4 frontend card-validation regression: 3 passed');
