import { test } from "node:test";
import assert from "node:assert/strict";
import { readFile, readdir, stat } from "node:fs/promises";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const readJson = async (p) => JSON.parse(await readFile(join(root, p), "utf8"));
const exists = (p) => stat(p).then(() => true, () => false);

// One catalog serves both `npx skills add ethanplusai/skills` (it reads skills/) and the Claude Code
// marketplace (it reads each entry's skills list). They must agree.
test("every skill is in exactly one plugin, and every entry is valid", async () => {
  const catalog = await readJson(".claude-plugin/marketplace.json");
  assert.equal(catalog.name, "ethanplus");
  const onDisk = (await readdir(join(root, "skills"))).sort();
  const linked = catalog.plugins.filter((p) => typeof p.source === "object");
  const local = catalog.plugins.filter((p) => typeof p.source === "string");
  for (const entry of linked) {
    assert.equal(entry.source.source, "git-subdir", `${entry.name}: linked plugins use a git-subdir source`);
    assert.match(entry.source.url, /^ethanplusai\//, `${entry.name}: linked plugins come from ethanplusai repos`);
    assert.ok(entry.strict === false && entry.skills?.length, `${entry.name}: a linked plugin lists its skills`);
    assert.ok(entry.description && entry.category, `${entry.name} needs a description and a category`);
  }

  const listed = [];
  for (const entry of local) {
    assert.equal(entry.source, "./", `${entry.name}: plugins in this repo use the repo root as source`);
    assert.equal(entry.strict, false, `${entry.name}: the catalog entry defines the plugin`);
    assert.ok(entry.description && entry.category, `${entry.name} needs a description and a category`);
    assert.ok(!("version" in entry), `${entry.name}: plugins carry no version`);
    for (const skillPath of entry.skills) {
      assert.match(skillPath, /^\.\/skills\/[^/]+$/, `${entry.name}: skills are listed as ./skills/<name>`);
      listed.push(skillPath.split("/").pop());
    }
  }
  assert.deepEqual([...listed].sort(), onDisk, "every folder in skills/ belongs to exactly one plugin");

  for (const name of onDisk) {
    const skillDir = join(root, "skills", name);
    const md = await readFile(join(skillDir, "SKILL.md"), "utf8");
    const front = md.match(/^---\n([\s\S]*?)\n---\n/);
    assert.ok(front, `${name}/SKILL.md needs YAML frontmatter`);
    const fmName = front[1].match(/^name:\s*(.+)$/m)?.[1].trim();
    const description = front[1].match(/^description:\s*(.+)$/m)?.[1].trim();
    assert.equal(fmName, name, `${name}: name must match its folder`);
    assert.match(name, /^[a-z0-9]+(-[a-z0-9]+)*$/);
    assert.ok(description && description.length <= 1024, `${name}: description is required, 1024 characters at most`);
    for (const [, link] of md.matchAll(/\]\(((?!https?:|#|mailto:|\/)[^)\s]+)\)/g)) {
      assert.ok(await exists(join(skillDir, link)), `broken link in ${name}/SKILL.md: ${link}`);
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
