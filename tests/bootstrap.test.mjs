import assert from "node:assert/strict"
import fs from "node:fs"
import os from "node:os"
import path from "node:path"
import test from "node:test"
import { execFileSync, spawnSync } from "node:child_process"

const repo = path.resolve(".")
const script = path.join(repo, "bootstrap.sh")

function run(target, ...args) {
  return execFileSync("/bin/bash", [script, "--target-root", target, ...args], {
    cwd: repo,
    encoding: "utf8",
    env: { ...process.env, NO_COLOR: "1" },
  })
}

function memoryPath(target) {
  const slug = target.replaceAll("/", "-")
  return path.join(target, ".claude", "projects", slug, "memory")
}

function assertRenderedCodexPolicy(target) {
  const file = path.join(target, ".codex", "AGENTS.md")
  assert.equal(fs.lstatSync(file).isSymbolicLink(), false)
  const text = fs.readFileSync(file, "utf8")
  assert.ok(text.includes(fs.readFileSync(path.join(repo, "global", "CLAUDE.md"), "utf8").trimEnd()))
  assert.match(text, /^<!-- BEGIN AI-WORKING GLOBAL \(auto/)
  return text
}

function hookCommands(config) {
  const result = []
  const walk = value => {
    if (Array.isArray(value)) value.forEach(walk)
    else if (value && typeof value === "object") {
      for (const [key, child] of Object.entries(value)) {
        if (key === "command" && typeof child === "string") result.push(child)
        else walk(child)
      }
    }
  }
  walk(config)
  return result
}

test("empty home supports dry-run and the full idempotent lifecycle", () => {
  const target = fs.mkdtempSync(path.join(os.tmpdir(), "ai-working-empty-"))

  const dry = run(target, "--dry-run")
  assert.match(dry, /DRY-RUN 완료/)
  assert.equal(fs.readdirSync(target).length, 0)

  run(target)
  run(target, "--status")
  assert.match(run(target), /변경 0개/)
  assertRenderedCodexPolicy(target)
  assert.equal(fs.lstatSync(memoryPath(target)).isDirectory(), true)
  const claude = JSON.parse(fs.readFileSync(path.join(target, '.claude/settings.json')))
  const codex = JSON.parse(fs.readFileSync(path.join(target, '.codex/hooks.json')))
  assert.deepEqual(hookCommands(claude).sort(), hookCommands(codex).sort())
  for (const command of hookCommands(claude)) {
    assert.doesNotMatch(command, /handoff-sync|post-edit-context|post-tool\.sh/)
  }
  assert.equal(claude.hooks.SessionStart.length, 1)
  assert.equal(codex.hooks.SessionEnd[0].matcher, 'other')
  assert.equal(codex.hooks.SessionEnd[0].hooks[0].timeout, 3)

  fs.rmSync(target, { recursive: true, force: true })
})

test("public-only bootstrap migrates legacy managed state and is idempotent", () => {
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), "ai-working-bootstrap-"))
  const target = path.join(temp, "target root")
  const legacy = path.join(temp, "ai-working-private")
  const marketplace = path.join(temp, "marketplace", "external-skill")
  fs.mkdirSync(path.join(target, ".claude", "skills"), { recursive: true })
  fs.mkdirSync(path.join(target, ".agents", "skills"), { recursive: true })
  fs.mkdirSync(path.join(target, ".codex"), { recursive: true })
  fs.mkdirSync(path.join(legacy, "skills", "dev-protocol"), { recursive: true })
  fs.mkdirSync(path.join(legacy, "skills", "stale-skill"), { recursive: true })
  fs.mkdirSync(path.join(legacy, "global"), { recursive: true })
  fs.mkdirSync(path.join(legacy, "memory"), { recursive: true })
  fs.mkdirSync(marketplace, { recursive: true })
  fs.writeFileSync(path.join(legacy, "global", "AI-WORKING.md"), "legacy\n")
  fs.writeFileSync(path.join(legacy, "memory", "kept.md"), "preserve me\n")

  fs.symlinkSync(path.join(legacy, "global", "AI-WORKING.md"), path.join(target, ".codex", "AGENTS.md"))
  for (const root of [path.join(target, ".claude", "skills"), path.join(target, ".agents", "skills")]) {
    fs.symlinkSync(path.join(legacy, "skills", "dev-protocol"), path.join(root, "dev-protocol"))
    fs.symlinkSync(path.join(legacy, "skills", "stale-skill"), path.join(root, "stale-skill"))
  }
  fs.symlinkSync(marketplace, path.join(target, ".agents", "skills", "external-skill"))
  fs.mkdirSync(path.dirname(memoryPath(target)), { recursive: true })
  fs.symlinkSync(path.relative(path.dirname(memoryPath(target)), path.join(legacy, "memory")), memoryPath(target))

  const claudeFile = path.join(target, ".claude", "CLAUDE.md")
  fs.writeFileSync(
    claudeFile,
    [
      "# existing",
      "<!-- BEGIN AGENT-DEV-CONSORTIUM (auto) -->",
      `@${legacy}/global/AI-WORKING.md`,
      "<!-- END AGENT-DEV-CONSORTIUM (auto) -->",
      "<!-- BEGIN AI-WORKING (auto) -->",
      `@${legacy}/global/AI-WORKING.md`,
      "<!-- END AI-WORKING (auto) -->",
      "",
    ].join("\n"),
  )
  const externalHook = "$HOME/.local/hooks/external.sh"
  const oldManagedHook = "node $HOME/.claude/hooks/preview-db-guard.mjs"
  const settings = {
    theme: "dark",
    hooks: {
      PreToolUse: [
        { matcher: "Bash", hooks: [{ type: "command", command: externalHook }] },
        { matcher: "Bash", hooks: [{ type: "command", command: oldManagedHook, timeout: 99 }] },
      ],
    },
  }
  fs.writeFileSync(path.join(target, ".claude", "settings.json"), JSON.stringify(settings))
  fs.writeFileSync(
    path.join(target, ".codex", "hooks.json"),
    JSON.stringify({ hooks: { PreToolUse: [{ hooks: [{ type: "command", command: oldManagedHook }] }] } }),
  )

  const beforeDevProtocol = fs.readlinkSync(path.join(target, ".claude", "skills", "dev-protocol"))
  const beforeMemory = fs.readlinkSync(memoryPath(target))
  const dry = run(target, "--dry-run")
  assert.match(dry, /DRY-RUN/)
  assert.equal(fs.readlinkSync(path.join(target, ".claude", "skills", "dev-protocol")), beforeDevProtocol)
  assert.equal(fs.readlinkSync(memoryPath(target)), beforeMemory)
  assert.match(fs.readFileSync(claudeFile, "utf8"), /AGENT-DEV-CONSORTIUM/)

  run(target)

  assertRenderedCodexPolicy(target)
  assert.equal(fs.readFileSync(path.join(legacy, "global", "AI-WORKING.md"), "utf8"), "legacy\n")
  assert.equal(fs.readlinkSync(path.join(target, ".claude", "skills", "dev-protocol")), path.join(repo, "skills", "dev-protocol"))
  assert.equal(fs.readlinkSync(path.join(target, ".agents", "skills", "dev-protocol")), path.join(repo, "skills", "dev-protocol"))
  assert.equal(fs.existsSync(path.join(target, ".claude", "skills", "stale-skill")), false)
  assert.equal(fs.existsSync(path.join(target, ".agents", "skills", "stale-skill")), false)
  assert.equal(fs.readlinkSync(path.join(target, ".agents", "skills", "external-skill")), marketplace)

  const migratedMemory = memoryPath(target)
  assert.equal(fs.lstatSync(migratedMemory).isDirectory(), true)
  assert.equal(fs.lstatSync(migratedMemory).isSymbolicLink(), false)
  assert.equal(fs.readFileSync(path.join(migratedMemory, "kept.md"), "utf8"), "preserve me\n")

  const claudeText = fs.readFileSync(claudeFile, "utf8")
  assert.doesNotMatch(claudeText, /AGENT-DEV-CONSORTIUM/)
  assert.ok(claudeText.includes(path.join(repo, "global", "CLAUDE.md")))

  const installedSettings = JSON.parse(fs.readFileSync(path.join(target, ".claude", "settings.json"), "utf8"))
  assert.equal(installedSettings.theme, "dark")
  assert.ok(hookCommands(installedSettings).includes(externalHook))
  assert.equal(hookCommands(installedSettings).filter(command => command === oldManagedHook).length, 2)
  const codexSettings = JSON.parse(fs.readFileSync(path.join(target, ".codex", "hooks.json"), "utf8"))
  assert.equal(hookCommands(codexSettings).filter(command => command === oldManagedHook).length, 2)

  run(target, "--status")
  const second = run(target)
  assert.match(second, /변경 0개/)

  fs.rmSync(temp, { recursive: true, force: true })
})

test("status is read-only and fails when installation is missing", () => {
  const target = fs.mkdtempSync(path.join(os.tmpdir(), "ai-working-status-"))
  const result = spawnSync("/bin/bash", [script, "--target-root", target, "--status"], {
    cwd: repo,
    encoding: "utf8",
  })
  assert.notEqual(result.status, 0)
  assert.equal(fs.readdirSync(target).length, 0)
  fs.rmSync(target, { recursive: true, force: true })
})

test('malformed existing configuration aborts before any installation writes', t => {
  const target = fs.mkdtempSync(path.join(os.tmpdir(), 'ai-working-invalid-'))
  t.after(() => fs.rmSync(target, { recursive: true, force: true }))
  fs.mkdirSync(path.join(target, '.claude'))
  const file = path.join(target, '.claude/settings.json')
  fs.writeFileSync(file, '{"env":{"KEEP":"value"}, invalid')
  const result = spawnSync('/bin/bash', [script, '--target-root', target], { cwd: repo, encoding: 'utf8' })
  assert.notEqual(result.status, 0)
  assert.match(result.stderr, /Invalid existing JSON/)
  assert.equal(fs.readFileSync(file, 'utf8'), '{"env":{"KEEP":"value"}, invalid')
  assert.deepEqual(fs.readdirSync(target), ['.claude'])
  assert.deepEqual(fs.readdirSync(path.join(target, '.claude')), ['settings.json'])
})

test("codex policy is generated so another installer's block never reaches the canonical file", () => {
  const target = fs.mkdtempSync(path.join(os.tmpdir(), "ai-working-render-"))
  const canonical = path.join(repo, "global", "CLAUDE.md")
  const before = fs.readFileSync(canonical, "utf8")
  fs.mkdirSync(path.join(target, ".codex"), { recursive: true })
  fs.symlinkSync(canonical, path.join(target, ".codex", "AGENTS.md"))
  run(target)
  const file = path.join(target, ".codex", "AGENTS.md")
  assertRenderedCodexPolicy(target)
  // Another installer appends its own marked block the way the Flowpass Codex installer does.
  const flowpass = "<!-- flowpass:start · installer -->\n## Flowpass\n- rule\n<!-- flowpass:end -->\n"
  fs.appendFileSync(file, flowpass)
  assert.match(run(target, "--status"), /점검 완료/)
  assert.match(run(target), /변경 0개/)
  assert.ok(fs.readFileSync(file, "utf8").endsWith(flowpass))
  // A stale managed block is replaced in place; the other block survives once.
  fs.writeFileSync(file, fs.readFileSync(file, "utf8").replace(/sha256:[0-9a-f]+/, "sha256:stale").replace("## ", "## STALE "))
  run(target)
  const text = assertRenderedCodexPolicy(target)
  assert.equal(text.split("flowpass:start").length - 1, 1)
  assert.doesNotMatch(text, /STALE/)
  assert.equal(fs.readFileSync(canonical, "utf8"), before)
  fs.rmSync(target, { recursive: true, force: true })
})

test("another installer's hook record does not make the manifest look stale", () => {
  const target = fs.mkdtempSync(path.join(os.tmpdir(), "ai-working-hook-order-"))
  run(target)
  const file = path.join(target, ".codex", "hooks.json")
  const config = JSON.parse(fs.readFileSync(file, "utf8"))
  const theirs = { matcher: "startup", hooks: [{ type: "command", command: "sh '/opt/other/session-start.sh'", async: true, timeout: 30 }] }
  config.hooks.SessionStart.unshift(theirs)
  fs.writeFileSync(file, JSON.stringify(config, null, 2) + "\n")
  assert.match(run(target, "--status"), /점검 완료/)
  assert.match(run(target), /변경 0개/)
  assert.ok(hookCommands(JSON.parse(fs.readFileSync(file, "utf8"))).includes(theirs.hooks[0].command))
  fs.rmSync(target, { recursive: true, force: true })
})
