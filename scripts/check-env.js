#!/usr/bin/env node
// Checks that everything GitSkin needs is installed and set up.
// Run with:  npm run check
// It only READS information; it never changes anything on your machine or GitHub.

const { spawnSync } = require('child_process');

// Run a command and capture its output. shell:true lets Windows find .cmd/.exe tools.
// Arguments are fixed strings from this file (never user input), so the shell is safe here.
function run(cmd) {
  const r = spawnSync(cmd, { shell: true, encoding: 'utf8' });
  return { ok: r.status === 0, out: `${r.stdout || ''}${r.stderr || ''}`.trim() };
}

const results = [];
function report(level, name, detail, fix) {
  results.push(level);
  const icon = { ok: '✔', warn: '!', fail: '✖' }[level];
  console.log(`${icon} ${name}${detail ? ' — ' + detail : ''}`);
  if (fix && level !== 'ok') console.log(`    how to fix: ${fix}`);
}

console.log('\nGitSkin environment check\n');

// 1. Node.js 20+
const major = Number(process.versions.node.split('.')[0]);
major >= 20
  ? report('ok', 'Node.js', `v${process.versions.node}`)
  : report('fail', 'Node.js', `v${process.versions.node} (need 20+)`, 'install the LTS version from https://nodejs.org');

// 2. Git
const git = run('git --version');
git.ok ? report('ok', 'Git', git.out) : report('fail', 'Git', 'not found', 'install from https://git-scm.com');

// 3. GitHub CLI
const gh = run('gh --version');
if (!gh.ok) {
  report('fail', 'GitHub CLI (gh)', 'not found', 'winget install --id GitHub.cli   (then open a NEW terminal)');
} else {
  report('ok', 'GitHub CLI (gh)', gh.out.split('\n')[0]);

  // 4. Logged in?
  const auth = run('gh auth status');
  if (!auth.ok) {
    report('fail', 'GitHub login', 'not logged in', 'gh auth login   (choose GitHub.com → HTTPS → login with browser)');
  } else {
    const login = run('gh api user --jq .login').out;
    report('ok', 'GitHub login', `@${login}`);

    // 5. Token scopes: "repo" to push the README, "user" to update bio (later phases)
    const m = auth.out.match(/Token scopes:\s*(.*)/i);
    const scopes = m ? m[1].replace(/'/g, '').split(',').map((s) => s.trim()) : [];
    scopes.includes('repo')
      ? report('ok', 'Scope "repo"', 'can push your profile README')
      : report('fail', 'Scope "repo"', 'missing', 'gh auth refresh -s repo');
    scopes.includes('user')
      ? report('ok', 'Scope "user"', 'can update bio/status')
      : report('warn', 'Scope "user"', 'missing (needed from Phase 4)', 'gh auth refresh -s user');

    // 6. Profile repo <login>/<login>
    const repo = run(`gh api repos/${login}/${login} --jq .full_name`);
    repo.ok
      ? report('ok', 'Profile repo', repo.out)
      : report('warn', 'Profile repo', `${login}/${login} not found (needed from Phase 4)`,
          `create a PUBLIC repo named exactly "${login}" with a README: gh repo create ${login} --public --add-readme`);
  }
}

// 7. Claude Code (CLI is optional — the desktop app works too)
const claude = run('claude --version');
claude.ok
  ? report('ok', 'Claude Code CLI', claude.out.split('\n')[0])
  : report('warn', 'Claude Code CLI', 'not on PATH (fine if you use the Claude desktop app)', 'optional: npm install -g @anthropic-ai/claude-code');

const fails = results.filter((r) => r === 'fail').length;
const warns = results.filter((r) => r === 'warn').length;
console.log(`\n${fails ? '✖' : '✔'} ${fails} problem(s), ${warns} warning(s)\n`);
process.exit(fails ? 1 : 0);
