# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| Latest `main` | ✅ |
| Older commits | ❌ |

## Scope

This repository contains:
- **`tracker.html`** — a static single-page app served via GitHub Pages
- **Jupyter notebooks** (`.ipynb`) — solution notebooks, C#/Python/Go/Rust
- **GitHub Actions workflows** — CI, deployment, and release automation

## Reporting a Vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

Please report security issues privately via [GitHub's private vulnerability reporting](https://github.com/sanjay-bhat/ProgrammingConcepts/security/advisories/new).

Include:
- A clear description of the vulnerability
- Steps to reproduce (or a proof-of-concept)
- Impact assessment (what an attacker could do)
- Any suggested mitigations

You will receive a response within **7 days**. If the issue is confirmed, a fix will be released as soon as practical.

## Security Measures in Place

### tracker.html (client-side app)
| Measure | Implementation |
|---------|----------------|
| Content Security Policy | `<meta http-equiv="Content-Security-Policy">` restricts script/style/connect sources |
| Subresource Integrity | All 6 CDN scripts carry `integrity=` SHA-384 hashes |
| Referrer Policy | `strict-origin-when-cross-origin` — no full URL leaked to external sites |
| XSS hardening | All user-controlled strings (playlist names) are HTML-escaped before DOM insertion |
| Upgrade insecure requests | `upgrade-insecure-requests` in CSP |
| External link safety | `rel="noopener"` on all `target="_blank"` links |

### walkthroughs/ (interactive pages)
The same Content Security Policy approach as the home page. Their one external script, Motion, carries an `integrity=` hash.

### GitHub Actions
| Measure | Implementation |
|---------|----------------|
| Principle of least privilege | Each workflow declares only the permissions it needs |
| Secret scanning | Gitleaks runs on every PR, on every push to `main` and once a week |
| Dependency updates | Dependabot monitors GitHub Actions weekly |
| SRI validation in CI | `scripts/check_site.py` confirms that all CDN scripts, on the home page and the walkthroughs, have `integrity=` attributes that match the files |
| Pinned actions | Every action is pinned to a commit, not to a tag that can move |
| No secrets in code | All sensitive values use `${{ secrets.* }}` references |

## Known Limitations

- `'unsafe-inline'` is required in the script-src CSP directive because the tracker embeds ~2000 lines of JS inline. Moving to an external file (enabling a strict CSP hash or nonce) is a future improvement.
- There is no clickjacking protection: browsers accept `frame-ancestors` only as an HTTP header, and GitHub Pages can't send one. The site has no accounts and nothing to steal a click for.
- The notebook viewer fetches content from `raw.githubusercontent.com` over HTTPS. Fetched content is rendered via `marked.js` (markdown → HTML); rendered output is set as `innerHTML` without sanitizing it. The source is this repository's own `main` branch, so changing it takes a merged pull request. This is an accepted risk for a personal tool.
