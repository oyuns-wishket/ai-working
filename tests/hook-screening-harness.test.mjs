import assert from "node:assert/strict"
import fs from "node:fs"
import os from "node:os"
import path from "node:path"
import test from "node:test"
import { spawnSync } from "node:child_process"

const run = (home, payload) => spawnSync("/bin/sh", ["hooks/screening-harness.sh"], {
  encoding: "utf8", env: { PATH: process.env.PATH, HOME: home }, input: JSON.stringify(payload),
})
const call = (event, command, extra = {}) => ({
  hook_event_name: event, tool_name: "Bash", tool_input: { command }, session_id: "session-1", ...extra,
})

test("screening hook is a no-op on a machine without the shared skill", t => {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), "screening-hook-"))
  t.after(() => fs.rmSync(home, { recursive: true, force: true }))
  for (const event of ["PreToolUse", "PostToolUse", "Stop", "SubagentStop"]) {
    const result = run(home, call(event, "git status --short"))
    assert.equal(result.status, 0, event)
    assert.equal(result.stdout, "", event)
    assert.equal(result.stderr, "", event)
  }
})

test("screening hook ignores unrelated work and denies an adapter call without a registered bundle", t => {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), "screening-hook-"))
  t.after(() => fs.rmSync(home, { recursive: true, force: true }))
  // Only the Claude catalog exists: the dispatcher must fall back to it.
  const skills = path.join(home, ".claude", "skills")
  fs.mkdirSync(skills, { recursive: true })
  fs.symlinkSync(path.resolve("skills/fde-screening"), path.join(skills, "fde-screening"))
  for (const event of ["PreToolUse", "PostToolUse", "Stop", "SubagentStop"]) {
    const result = run(home, call(event, "git status --short"))
    assert.equal(result.status, 0, event)
    assert.equal(result.stdout, "", event)
  }
  const adapter = path.join(skills, "fde-screening", "scripts", "screening.py")
  const denied = run(home, call("PreToolUse", `python3 "${adapter}" resume start /tmp/example`, { tool_use_id: "tool-1" }))
  assert.equal(denied.status, 0)
  assert.equal(JSON.parse(denied.stdout).hookSpecificOutput.permissionDecision, "deny")
})
