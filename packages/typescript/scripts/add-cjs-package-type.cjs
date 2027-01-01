// Writes per-directory package.json markers so Node resolves both builds correctly:
// dist/cjs -> commonjs, dist/esm -> module. tsc does not emit these.
const fs = require('fs');
const path = require('path');
const dist = path.join(__dirname, '..', 'dist');
for (const [dir, type] of [['cjs', 'commonjs'], ['esm', 'module']]) {
  const d = path.join(dist, dir);
  fs.mkdirSync(d, { recursive: true });
  fs.writeFileSync(path.join(d, 'package.json'), JSON.stringify({ type }, null, 2) + '\n');
}
