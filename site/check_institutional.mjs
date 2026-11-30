/* Exercise the preview logic with a small local DOM double. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import vm from 'node:vm';

class Control {
  constructor(dataset = {}, text = '') {
    this.dataset = dataset;
    this.textContent = text;
    this.value = '';
    this.hidden = false;
    this.disabled = true;
    this.attributes = new Map();
    this.handlers = {};
  }
  addEventListener(event, fn) { this.handlers[event] = fn; }
  hasAttribute(key) { return this.attributes.has(key); }
  getAttribute(key) { return this.attributes.get(key); }
  setAttribute(key, value) { this.attributes.set(key, value); }
  focus() { this.focused = true; }
}

async function check() {
  const root = fileURLToPath(new URL('./institutional/', import.meta.url));
  const buttons = ['pt-BR', 'en', 'es'].map(language => new Control({language}));
  const title = new Control({t: 'heroTitle'}, 'Um jeito mais leve de trabalhar.');
  const label = new Control({t: 'feedbackArea'}, 'Área');
  const elements = Object.fromEntries(['feedback', 'area', 'message', 'preview', 'preview-text',
    'preview-title', 'feedback-status', 'review', 'copy'].map(id => [id, new Control()]));
  const option = new Control({t: 'feedbackSite'}, 'Site institucional');
  elements.area.selectedOptions = [option];
  const textControls = [title, label, option];
  elements.preview.hidden = true;
  const document = {
    querySelectorAll(selector) {
      if (selector === '[data-language]') return buttons;
      return selector === '[data-a]' ? [] : textControls;
    },
    querySelector(selector) { return elements[selector.slice(1)]; },
    documentElement: {lang: 'pt-BR'},
    title: 'Aeris',
  };
  const location = {href: 'http://preview.test/'};
  const clipboard = [];
  const context = vm.createContext({document, location, URL,
    history: {replaceState(_state, _title, url) { location.href = url.href; }},
    navigator: {clipboard: {writeText: async value => clipboard.push(value)}},
  });
  for (const filename of ['content.js', 'site.js']) {
    vm.runInContext(fs.readFileSync(path.join(root, filename), 'utf8'), context, {filename});
  }
  const submit = elements.feedback.handlers.submit;
  let prevented = false;
  const event = {preventDefault() { prevented = true; }};
  submit(event);
  assert.equal(prevented, true);
  assert.equal(elements.preview.hidden, true);
  assert.equal(elements.message.focused, true);
  buttons[1].handlers.click();
  assert.equal(document.documentElement.lang, 'en');
  assert.equal(title.textContent, 'A lighter way to work.');
  assert.match(location.href, /[?]lang=en$/);
  elements.message.value = '<img src=x onerror=fixture>';
  submit(event);
  assert.equal(elements.preview.hidden, false);
  assert.ok(elements['preview-text'].textContent.includes(elements.message.value));
  assert.equal(clipboard.length, 0);
  buttons[2].handlers.click();
  assert.equal(document.documentElement.lang, 'es');
  assert.equal(buttons[2].getAttribute('aria-pressed'), 'true');
  await elements.copy.handlers.click();
  assert.deepEqual(clipboard, [elements['preview-text'].textContent]);
  assert.ok(!location.href.includes('fixture'));
  elements.feedback.handlers.input();
  assert.equal(elements.preview.hidden, true);
  assert.equal(elements['preview-text'].textContent, '');
  console.log('Interaction OK: language, review, literal text, explicit copy and draft invalidation.');
}

await check();
