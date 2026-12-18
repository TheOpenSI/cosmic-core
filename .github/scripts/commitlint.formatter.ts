import format from '@commitlint/format';
import type { FormatOptions, FormattableReport, Formatter } from '@commitlint/types';

const friendlyMessages: Record<string, string> = {
    'type-enum':
        'Use one of the allowed commit types: build, chore, ci, docs, feat, fix, init, perf, refactor, revert, style or test.',
    'type-empty':
        'Add a commit type before the description, for example "feat: add login".',
    'subject-empty':
        'Add a description by starting with a type (for example "feat: add login") or use the merged-commit format "<JIRA ticket title> [COSMIC-NNN] (#PR)".',
    'subject-case':
        'Start the description in lowercase, for example "feat: add login".',
    'subject-full-stop':
        'Remove the trailing period from the description.',
    'scope-case':
        'Use a lowercase scope, for example "feat(api): add login".',
    'body-leading-blank':
        'Add a blank line between the description and the body.',
    'footer-leading-blank':
        'Add a blank line between the body and the footers.',
};

const formatter: Formatter = (report: FormattableReport = {}, options: FormatOptions = {}) => {
    const results = report.results?.map((result) => ({
        ...result,
        errors: result.errors?.map((error) => ({
            ...error,
            message: friendlyMessages[error.name] ?? error.message,
        })),
        warnings: result.warnings?.map((warning) => ({
            ...warning,
            message: friendlyMessages[warning.name] ?? warning.message,
        })),
    }));
    const output = format({ ...report, results }, options);
    return output
        ? `${output}\n\nSee docs/conventions/GIT.md for the Git commit conventions.`
        : output;
};

export default formatter;