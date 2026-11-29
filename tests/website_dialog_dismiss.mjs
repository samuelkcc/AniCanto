// Verify dismissal boundaries without a browser or owner data.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const source = readFileSync(new URL('../website/dialog-dismiss.js', import.meta.url), 'utf8');
let cases = 0;
function fixture(native = false) {
  const dialogs = Array.from({length: 2}, () => ({
    listeners: {}, closed: 0,
    getBoundingClientRect: () => ({left: 100, top: 100, right: 500, bottom: 400}),
    addEventListener(type, handler) { (this.listeners[type] ||= []).push(handler); },
    close() { this.closed++; this.emit('close'); },
    emit(type, changes = {}) {
      const event = {pointerId: 1, isPrimary: true, button: 0, clientX: 50, clientY: 50, ...changes};
      for (const handler of this.listeners[type] || []) handler(event);
    }
  }));
  class Dialog {}
  if (native) Dialog.prototype.closedBy = 'any';
  vm.runInNewContext(source, {HTMLDialogElement: Dialog, document: {querySelectorAll: () => dialogs}});
  return dialogs;
}
function test(name, action) { action(); cases++; }
test('Native closedby needs no fallback handlers', () => {
  assert.deepEqual(fixture(true).map(d => Object.keys(d.listeners)), [[], []]);
});
for (const pointerType of ['mouse', 'touch']) {
  const press = (d, changes) => d.emit('pointerdown', {pointerType, ...changes});
  const release = (d, changes) => d.emit('pointerup', {pointerType, ...changes});
  test(`${pointerType}: outside gesture closes only its own dialog`, () => {
    const [a, b] = fixture(); press(a); release(a); assert.equal(a.closed, 1); assert.equal(b.closed, 0);
  });
  test(`${pointerType}: dialog padding stays open`, () => {
    const [d] = fixture(); press(d, {clientX: 105, clientY: 105}); release(d, {clientX: 105, clientY: 105}); assert.equal(d.closed, 0);
  });
  test(`${pointerType}: selection drag out stays open`, () => {
    const [d] = fixture(); press(d, {clientX: 200, clientY: 200}); release(d); assert.equal(d.closed, 0);
  });
  test(`${pointerType}: drag in stays open`, () => {
    const [d] = fixture(); press(d); release(d, {clientX: 200, clientY: 200}); assert.equal(d.closed, 0);
  });
  test(`${pointerType}: cancelled pointer stays open`, () => {
    const [d] = fixture(); press(d); d.emit('pointercancel'); release(d); assert.equal(d.closed, 0);
  });
  test(`${pointerType}: another pointer cannot complete the gesture`, () => {
    const [d] = fixture(); press(d); release(d, {pointerId: 2}); assert.equal(d.closed, 0);
  });
  test(`${pointerType}: secondary press does not close`, () => {
    const [d] = fixture(); press(d, {isPrimary: false}); release(d); assert.equal(d.closed, 0);
  });
  test(`${pointerType}: close clears a pending press`, () => {
    const [d] = fixture(); press(d); d.emit('close'); release(d); assert.equal(d.closed, 0);
  });
}
test('Right mouse press does not close', () => {
  const [d] = fixture(); d.emit('pointerdown', {button: 2}); d.emit('pointerup', {button: 2}); assert.equal(d.closed, 0);
});
console.log(JSON.stringify({passed: true, cases}));
