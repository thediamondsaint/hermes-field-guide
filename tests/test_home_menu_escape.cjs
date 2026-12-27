const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const home = fs.readFileSync('index.html', 'utf8');
const start = home.indexOf('const menuButton=');
const end = home.lastIndexOf('</script>');
assert.notEqual(start, -1, 'homepage menu controller should exist');
assert.notEqual(end, -1, 'homepage script should close');

const documentHandlers = {};
const buttonHandlers = {};
const linkHandlers = {};
let expanded = 'true';
let navOpen = true;
let focused = false;
const menuButton = {
  addEventListener: (event, handler) => { buttonHandlers[event] = handler; },
  getAttribute: (name) => name === 'aria-expanded' ? expanded : null,
  setAttribute: (name, value) => { if (name === 'aria-expanded') expanded = value; },
  focus: () => { focused = true; },
};
const link = { addEventListener: (event, handler) => { linkHandlers[event] = handler; } };
const nav = {
  classList: {
    toggle: (name, value) => { if (name === 'open') navOpen = value; },
    remove: (name) => { if (name === 'open') navOpen = false; },
  },
  querySelectorAll: () => [link],
};
const document = {
  addEventListener: (event, handler) => { documentHandlers[event] = handler; },
  getElementById: (id) => id === 'menuButton' ? menuButton : nav,
};

vm.runInNewContext(home.slice(start, end), { document });
assert.equal(typeof documentHandlers.keydown, 'function', 'Escape handler should be registered');
documentHandlers.keydown({ key: 'x' });
assert.equal(expanded, 'true', 'unrelated keys should leave the menu open');
assert.equal(navOpen, true);
documentHandlers.keydown({ key: 'Escape' });
assert.equal(expanded, 'false', 'Escape should update aria-expanded');
assert.equal(navOpen, false, 'Escape should close the navigation');
assert.equal(focused, true, 'Escape should return focus to the Menu button');
console.log('Homepage Escape-menu behavior: passed');
