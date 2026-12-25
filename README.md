# Litmiq security scan for GitLab CI/CD

Grade the MCP server or AI agent code in a GitLab project from A+ to F, see findings in merge requests, and stop a pipeline when the score is too low. Same scanner as the [Litmiq GitHub Action](https://github.com/litmiq/mcp-security-scanner).

## Add it

In `.gitlab-ci.yml`:

```yaml
include:
  - remote: https://raw.githubusercontent.com/litmiq/gitlab-ci-litmiq/v1.0.0/templates/scan.yml
```

With settings:

```yaml
include:
  - remote: https://raw.githubusercontent.com/litmiq/gitlab-ci-litmiq/v1.0.0/templates/scan.yml
    inputs:
      path: packages/my-mcp-server
      threshold: 88        # grade A
      allow-failure: true  # warn, do not block
```

| Input | Default | |
| --- | --- | --- |
| `stage` | `test` | Pipeline stage |
| `path` | `.` | Folder to scan |
| `threshold` | `70` | Lowest passing score. 88 is grade A, 95 is A+ |
| `allow-critical` | `false` | Pass even with critical findings |
| `allow-failure` | `false` | Turn a failed scan into a warning |

The job needs a runner that can pull `python:3.12-alpine` and reach `raw.githubusercontent.com`. Inputs need GitLab 17.0 or newer.

## What you get

| Report | Where it shows |
| --- | --- |
| Code Quality | Merge request widget, on every GitLab tier |
| SAST | Merge request security widget and vulnerability report on Ultimate. A downloadable artifact on other tiers |
| `litmiq-report.md`, `litmiq-report.json`, `litmiq-results.sarif` | Job artifacts |

The merge request widget compares against the target branch, so run the scan on your default branch too.

Findings about the whole repository, such as a missing security policy, have no file to point at. They are in the Markdown and JSON reports only.

Example job log:

```text
Litmiq score 94/100  grade A  critical=0 high=0 medium=1 low=2  files=1
  [medium  ] EXEC-002 src/server.ts:1  Uses child_process (command execution surface)
  [low     ] GOV-001  repository  No SECURITY.md vulnerability disclosure policy
  [low     ] GOV-002  repository  No license detected
PASS
```

## How it runs

The job downloads the scanner from a fixed release, checks it against checksums in the template, and reads your files on your own runner. It does not run your code or send it anywhere.

Findings are pattern-based signals for review, not proof of a vulnerability.

## As a CI/CD component

The repository follows GitLab's component layout. If you mirror it to a project on your GitLab instance and tag a release, you can include it as a component:

```yaml
include:
  - component: $CI_SERVER_FQDN/my-group/gitlab-ci-litmiq/scan@1.0.0
```

## License

MIT
