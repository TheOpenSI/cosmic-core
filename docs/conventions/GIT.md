# Git commit conventions

This repository follows [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
for commit messages, and also accepts Jira-style merged commit titles. The rules are enforced in CI
by commitlint, configured in the root `commitlint.config.ts` file with a local TypeScript parser
preset and formatter, and run by `.github/workflows/commitlint.yaml`.

## Format

```
<type>(<scope>)!: <description>

[optional body]

[optional footer(s)]
```

- **type** (required for conventional commits): one of the allowed types below, always lowercase.
- **scope** (optional): the part of the project the commit touches, such as `api`, `ui` or `docs`,
  always lowercase (letters, digits, `.`, `_`, `/` and `-`).
- **!** (optional): a breaking-change marker, placed before the colon.
- **description** (required): a short summary of the change, after exactly one space following the
  colon. Any case and punctuation are allowed, but it must not contain a Jira ticket such as
  `[COSMIC-411]` or a pull request number such as `(#99)` anywhere; tickets belong in merged Jira
  titles or in a `Refs` footer.

Conventional commits are only for regular commits. Merge and squash commits always use one of the
merged Jira title formats below.
- **body** (optional): extra detail about the change, separated from the header by a blank line.
- **footers** (optional): metadata such as `Refs` or `BREAKING CHANGE`, each on its own line.

A breaking change is marked with `!` after the type or scope, or with a `BREAKING CHANGE:` footer
that explains what changed and how to migrate. There are no character limits for the header, body,
or footer.

## Merged Jira commits

Merged pull request commits use the Jira ticket title instead, in one of two formats. The
` (#PR)` pull request number is required in both, so every merge can be traced back to its PR:

```
<title> [COSMIC-NNN] (#PR)
Sub-ticket [COSMIC-NNN]: <title> [COSMIC-NNN] (#PR)
```

- Only `COSMIC` tickets are accepted, written exactly as `[COSMIC-NNN]`.
- The title is required and may use any case and punctuation, but it must not be only tickets, must
  not end with another ticket, and must not start with a commit-type-like prefix such as `Feat:`
  (that would let a conventional commit skip the type rules).
- Parts are separated by exactly one space, with no leading or trailing spaces.

Valid merged titles:

```
Git commit convention guide on all repos [COSMIC-411] (#81)
Sub-ticket [COSMIC-420]: cosmic-core's CONTRIBUTING file improvement [COSMIC-417] (#202)
```

## Allowed types

| Type | Use for |
| --- | --- |
| `build` | changes to the build system or dependencies |
| `chore` | routine maintenance that is not a feature or a fix |
| `ci` | changes to CI configuration or workflows |
| `docs` | documentation only |
| `feat` | a new feature |
| `fix` | a bug fix |
| `init` | the initial or bootstrap commit of a repository |
| `perf` | a performance improvement |
| `refactor` | a code change that neither fixes a bug nor adds a feature |
| `revert` | reverting an earlier commit |
| `style` | formatting or style changes that do not affect behaviour |
| `test` | adding or updating tests |

`init` is a CoSMIC-specific type, used for the initial or bootstrap commit of a repository. The
allowed type list is the same across all CoSMIC repositories.

## Examples

Valid:

```
feat(api): add token refresh endpoint
fix(ui): correct sidebar spacing on small screens
docs: add git commit convention guide
refactor(api)!: rename model endpoints
init: bootstrap repository

chore(ci): disable build scripts in the commitlint workflow

The lint-only job does not need dependency build scripts.

Refs: COSMIC-411
```

Invalid:

```
added login page                  # missing type
Feat: add login page              # type must be lowercase
feat(UI): add login page          # scope must be lowercase
feat:add login                    # missing space after the colon
feat: add login [COSMIC-411]      # conventional description must not contain a ticket
feat: [COSMIC-411] add login      # ...anywhere in it
feat: add login (#99)             # conventional description must not contain a PR number
feat: add (#99) login             # ...anywhere in it
feature(ui): add login page       # unknown type, not in the allowed list
[COSMIC-411]                      # missing ticket title and PR number
[COSMIC-411] (#99)                # missing ticket title
Add login [COSMIC-411]            # missing PR number
Update readme [ABC-1] (#99)       # only COSMIC tickets are allowed
Feat: add login [COSMIC-411] (#99) # a merged title must not start with a commit type
```

## CI check

Every push and pull request targeting `dev` runs commitlint through
`.github/workflows/commitlint.yaml`, following the official
[commitlint GitHub Actions setup](https://commitlint.js.org/guides/ci-setup.html). The workflow:

- installs the latest Yarn through Corepack (`corepack prepare yarn@stable --activate`);
- sets `YARN_NODE_LINKER=node-modules` so `node_modules` is still created and the config, parser
  preset and formatter imports resolve;
- sets `YARN_ENABLE_SCRIPTS=false` so dependency build scripts do not run in this lint-only job;
- creates a throwaway `package.json` with `yarn init -y` only when the repository has none, then
  installs `@commitlint/cli`, `@commitlint/config-conventional`, `@commitlint/types` and
  `@commitlint/format` as dev dependencies with Yarn (nothing is committed);
- on a push, checks the last commit with `yarn commitlint --last --verbose`;
- on a pull request, checks every commit in the PR range from the base commit to the head commit
  with `yarn commitlint --from <base> --to <head> --verbose`.

It reads `commitlint.config.ts`, which extends `@commitlint/config-conventional`, adds the
`init` type, wires the local TypeScript parser preset `.github/scripts/commitlint.parser-preset.ts`
(splits conventional headers for the stock type and scope rules), the local plugin
`.github/scripts/commitlint.plugin.ts` (the `cosmic-header-format` rule, which checks every header
against the three formats above and explains what is wrong), and the local TypeScript formatter
`.github/scripts/commitlint.formatter.ts` (friendlier messages for common rule failures plus a hint
pointing to this guide), disables `type-empty` and `subject-empty` so merged Jira commits are left to
`cosmic-header-format`, disables `subject-case` and `subject-full-stop` so descriptions may use any
case and punctuation, and disables the
`header-max-length`, `body-max-length`, `body-max-line-length`, `footer-max-length` and
`footer-max-line-length` rules so there are no character limits for the header, body or footer. A
non-conforming commit fails the check with the rule it broke.

Pull request titles are not linted; they follow the ticket title convention instead.

## References

- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
- [commitlint](https://github.com/conventional-changelog/commitlint)
- [commitlint configuration reference](https://commitlint.js.org/reference/configuration.html)
- [commitlint GitHub Actions setup](https://commitlint.js.org/guides/ci-setup.html)