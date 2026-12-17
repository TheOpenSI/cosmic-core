import { format } from '@commitlint/format';
import type { Formatter, FormattableProblem } from '@commitlint/types';

const MESSAGES: Record<string, string> = {
    'type-enum': 'Use one of the allowed commit types: build, chore, ci, docs, feat, fix, init, perf, refactor, revert, style, test.',
    'type-empty': 'Start the commit message with a type (for example "feat: add login") or use the merged-commit format "<JIRA ticket title> [COSMIC-NNN] (#PR)".',
    'subject-empty': 'Describe the change: start with a type (for example "feat: add login") or use the merged-commit format "<JIRA ticket title> [COSMIC-NNN] (#PR)".',
    'subject-case': 'Start the description with a lowercase word and avoid sentence, start, Pascal or UPPER case.',
    'subject-full-stop': 'Remove the trailing period from the description.',
    'scope-case': 'Write the scope in lowercase.',
    'body-leading-blank': 'Add a blank line between the header and the body.',
    'footer-leading-blank': 'Add a blank line before the footer.',
};

function explain(problem: FormattableProblem): FormattableProblem {
    const message = MESSAGES[problem.name] ?? problem.message;
    return { ...problem, message };
}

const formatter: Formatter = (report, options) => {
    const results = report.results?.map((result) => ({
        ...result,
        errors: result.errors?.map(explain),
        warnings: result.warnings?.map(explain),
    }));
    const formatted = format({ ...report, results }, options);
    const hasProblems = results?.some(
        (result) => (result.errors?.length ?? 0) + (result.warnings?.length ?? 0) > 0,
    );
    if (!hasProblems) {
        return formatted;
    }
    return `${formatted}\n\nSee docs/conventions/GIT.md for the CoSMIC commit message format.`;
};

export default formatter;