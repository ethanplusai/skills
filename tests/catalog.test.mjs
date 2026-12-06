import { test } from "node:test";
import assert from "node:assert/strict";
import { readFile, readdir, stat } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const readJson = async (p) => JSON.parse(await readFile(join(root, p), "utf8"));
const exists = (p) => stat(p).then(() => true, () => false);

// One catalog serves both `npx skills add ethanplusai/skills` (it reads each entry's skills
// list) and the Claude Code marketplace (it reads each plugin's own folder). They must agree.
test("every plugin folder is in the catalog, and every entry is valid", async () => {
  const catalog = await readJson(".claude-plugin/marketplace.json");
  assert.equal(catalog.name, "ethanplus");
  // A plugin is any top-level folder with a Claude Code manifest.
  const folders = [];
  for (const d of await readdir(root)) {
    if (await exists(join(root, d, ".claude-plugin", "plugin.json"))) folders.push(d);
  }
  folders.sort();
  // Skills that live in the repo of the tool they belong to (Anywhere's) are linked, not copied.
  const linked = catalog.plugins.filter((p) => typeof p.source === "object");
  const local = catalog.plugins.filter((p) => typeof p.source === "string");
  assert.deepEqual(local.map((p) => p.name).sort(), folders, "the catalog and the plugin folders must list the same plugins");
  for (const entry of linked) {
    assert.equal(entry.source.source, "git-subdir", `${entry.name}: linked plugins use a git-subdir source`);
    assert.match(entry.source.url, /^ethanplusai\//, `${entry.name}: linked plugins come from ethanplusai repos`);
    assert.ok(entry.strict === false && entry.skills?.length, `${entry.name}: a linked plugin lists its skills`);
    assert.ok(entry.description && entry.category, `${entry.name} needs a description and a category`);
  }

  const seen = new Set();
  for (const entry of local) {
    assert.equal(entry.source, `./${entry.name}`);
    assert.ok(entry.description && entry.category, `${entry.name} needs a description and a category`);
    const manifest = await readJson(join(entry.source, ".claude-plugin/plugin.json"));
    assert.equal(manifest.name, entry.name, `${entry.name}: plugin.json name must match`);

    const pluginDir = join(root, entry.source);
    const onDisk = (await readdir(join(pluginDir, "skills"))).map((d) => `./skills/${d}`).sort();
    assert.deepEqual([...entry.skills].sort(), onDisk, `${entry.name}: catalog skills must match skills/ on disk`);

    for (const skillPath of entry.skills) {
      const skillDir = join(pluginDir, skillPath);
      const md = await readFile(join(skillDir, "SKILL.md"), "utf8");
      const front = md.match(/^---\n([\s\S]*?)\n---\n/);
      assert.ok(front, `${skillPath}/SKILL.md needs YAML frontmatter`);
      const name = front[1].match(/^name:\s*(.+)$/m)?.[1].trim();
      const description = front[1].match(/^description:\s*(.+)$/m)?.[1].trim();
      assert.equal(name, skillDir.split("/").pop(), `${skillPath}: name must match its folder`);
      assert.match(name, /^[a-z0-9]+(-[a-z0-9]+)*$/);
      assert.ok(!seen.has(name), `skill name ${name} is used twice`);
      seen.add(name);
      assert.ok(description && description.length <= 1024, `${name}: description is required, 1024 characters at most`);

      for (const [, link] of md.matchAll(/\]\(((?!https?:|#|mailto:|\/)[^)\s]+)\)/g)) {
        assert.ok(await exists(join(skillDir, link)), `broken link in ${name}/SKILL.md: ${link}`);
      }
    }
  }
});

test("the README lists every skill", async () => {
  const catalog = await readJson(".claude-plugin/marketplace.json");
  const readme = await readFile(join(root, "README.md"), "utf8");
  for (const entry of catalog.plugins) {
    for (const s of entry.skills) {
      const name = typeof entry.source === "object" ? entry.name : s.split("/").pop();
      assert.ok(readme.includes(`\`${name}\``), `README.md doesn't mention \`${name}\``);
    }
  }
});
