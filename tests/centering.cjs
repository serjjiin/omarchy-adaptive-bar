const fs = require('fs');
const path = require('path');
const vm = require('vm');
const assert = require('node:assert/strict');
const api = {};
vm.createContext(api);
vm.runInContext(fs.readFileSync(path.join(__dirname, '../plugins/serjin.auto-bar/CenterMath.js'), 'utf8'), api);
const center = (leading, middle, trailing) => api.boxPosition(1536, leading, middle, trailing, 8, 1528);
function midpoint(leading, middle, trailing) {
    const middleStart = center(leading, middle, trailing);
    return middleStart - leading + (leading + middle + trailing) / 2;
}
assert.ok(Math.abs(midpoint(192, 53, 42) - 768) <= 0.5);
assert.ok(Math.abs(midpoint(0, 53, 42) - 768) <= 0.5);
assert.equal(midpoint(192, 0, 42), 768);
assert.equal(midpoint(42, 192, 0), 768);
assert.equal(midpoint(100, 100, 100), 768);
assert.equal(api.boxPosition(1536, 0, 200, 0, 700, 1400), 700);
assert.equal(api.boxPosition(1536, 0, 200, 0, 8, 800), 600);
assert.equal(api.boxPosition(864, 30, 26, 80, 8, 856), 394);
assert.equal(api.boxPosition(300, 0, 400, 0, 8, 292), 0);
assert.equal(center(0, 0, 0), 768);
console.log('10 centering assertions passed.');
