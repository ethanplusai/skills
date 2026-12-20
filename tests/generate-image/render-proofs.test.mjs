import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const tool = fileURLToPath(new URL('../../skills/blender-loops/scripts/render_proofs.py', import.meta.url));
const haveBlender = spawnSync('blender', ['--version']).status === 0;

test('measures the evaluated mesh, handles near clipping and protects earlier proofs',
  { skip: !haveBlender }, t => {
    const dir = mkdtempSync(join(tmpdir(), 'blender-proof-'));
    t.after(() => rmSync(dir, { recursive: true, force: true }));
    const run = (...args) => spawnSync('blender', [
      '--factory-startup', '-b', '--disable-autoexec', '-t', '2', '--python-exit-code', '1', ...args,
    ], { cwd: dir, encoding: 'utf8', timeout: 60000 });
    const setup = run('--python-expr', [
      'import bpy as b, os',
      's=b.context.scene',
      's.render.engine="CYCLES"',
      's.cycles.use_denoising=False',
      's.render.resolution_x=s.render.resolution_y=64',
      's.camera.location=(0,0,5)',
      's.camera.rotation_euler=(0,0,0)',
      's.camera.data.type="ORTHO"',
      's.camera.data.ortho_scale=4',
      'o=b.data.objects["Cube"]',
      'o.scale.x=.5',
      'o.keyframe_insert("location",frame=1)',
      'o.location.z=5',
      'o.keyframe_insert("location",frame=2)',
      'b.ops.wm.save_as_mainfile(filepath=os.path.abspath("test.blend"))',
    ].join('\n'));
    assert.equal(setup.status, 0, setup.stdout + setup.stderr);
    const original = readFileSync(join(dir, 'test.blend'));
    const render = () => run('test.blend', '-P', tool, '--', '--out', 'test-proof', '--frames',
      '1', '2', '--track', 'Cube', '--samples', '1', '--percent', '50');
    const result = render();
    assert.equal(result.status, 0, result.stdout + result.stderr);
    const path = join(dir, 'test-proof', 'proofs.json');
    const { frames } = JSON.parse(readFileSync(path, 'utf8'));
    assert.equal(frames[0].width, 32);
    assert.equal(frames[0].height, 32);
    assert.deepEqual(frames[0].track.mesh_box, { left: .375, top: .25, width: .25, height: .5 });
    assert.equal(frames[1].track.mesh_box, null);
    const second = render();
    assert.ok(second.status > 0);
    assert.match(second.stdout + second.stderr, /File exists|already exists/i);
    assert.deepEqual(JSON.parse(readFileSync(path, 'utf8')).frames, frames);
    assert.deepEqual(readFileSync(join(dir, 'test.blend')), original);
  });
