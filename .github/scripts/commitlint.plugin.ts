import type { Plugin, Rule } from '@commitlint/types';

/**
 * CoSMIC header rule.
 *
 * Every commit header must match exactly one of these three formats:
 *
 *   1. <type>(<scope>)!: <description>
 *   2. Sub-ticket [COSMIC-NNN]: <title> [COSMIC-NNN] (#PR)
 *   3. <title> [COSMIC-NNN] (#PR)
 *
 * The rule works on the raw header, so it does not depend on how the parser
 * preset split it up.
 */

// Printable text only: no control characters, no leading or trailing space.
const TEXT = String.raw`[^\s\x00-\x1F\x7F](?:[^\x00-\x1F\x7F]*[^\s\x00-\x1F\x7F])?`;
const COSMIC_TICKET = String.raw`\[COSMIC-[1-9]\d*\]`;
const PR = String.raw`\(#[1-9]\d*\)`;

const CONVENTIONAL = new RegExp(
    String.raw`^(?<type>[a-z]+)(?:\((?<scope>[a-z0-9][a-z0-9._/-]*)\))?!?: (?<description>${TEXT})$`,
);
const SUB_TICKET = new RegExp(
    String.raw`^Sub-ticket ${COSMIC_TICKET}: (?<title>${TEXT}) ${COSMIC_TICKET} ${PR}$`,
);
const JIRA = new RegExp(String.raw`^(?<title>${TEXT}) ${COSMIC_TICKET} ${PR}$`);

// Any Jira-style key, of any project, in any case: [COSMIC-411], [abc-1].
const ANY_TICKET = String.raw`\[[A-Za-z][A-Za-z0-9]*-\d+\]`;
// A ticket (optionally followed by a PR number) at the end of a description.
const TRAILING_TICKET = new RegExp(String.raw`${ANY_TICKET}(?:\s*\(#\d+\))?\s*$`);
// A PR number anywhere, with any inner spacing: "(#99)", "( # 99 )".
const PR_ANYWHERE = /\(\s*#\s*\d+\s*\)/;
// A ticket anywhere, of any project, in any case and with any inner spacing: "[COSMIC-411]", "[ abc - 1 ]".
const TICKET_ANYWHERE = /\[\s*[A-Za-z][A-Za-z0-9]*\s*-\s*\d+\s*\]/;
// A title that is nothing but tickets and PR numbers.
const ONLY_TICKETS = new RegExp(String.raw`^(?:(?:${ANY_TICKET}|\(#\d+\))\s*)+$`);
// Something shaped like a conventional prefix, in any case: "Feat:", "feat:", "FIX(ui)!:".
const TYPE_LIKE_PREFIX = /^[A-Za-z]+(?:\([^)]*\))?!?\s*:/;
// A malformed sub-ticket header falling through to the plain Jira format.
const SUB_TICKET_PREFIX = /^sub-ticket\b/i;

const checkTitle = (title: string): string | null => {
    if (ONLY_TICKETS.test(title)) {
        return 'the ticket title is missing; write the Jira ticket title before the ticket';
    }
    if (TYPE_LIKE_PREFIX.test(title)) {
        return 'a Jira merge title must not start with a commit type; use "<type>(<scope>): <description>" for conventional commits, which never carry a ticket';
    }
    if (TRAILING_TICKET.test(title)) {
        return 'the ticket title must not end with another ticket';
    }
    return null;
};

const headerFormat: Rule = (parsed) => {
    const header = parsed.header ?? '';
    const fail = (reason: string): [boolean, string] => [
        false,
        `"${header}": ${reason}. Allowed formats: "<type>(<scope>)!: <description>", ` +
            '"Sub-ticket [COSMIC-NNN]: <title> [COSMIC-NNN] (#PR)" or "<title> [COSMIC-NNN] (#PR)"',
    ];

    const conventional = CONVENTIONAL.exec(header);
    if (conventional) {
        const description = conventional.groups!.description;
        if (TICKET_ANYWHERE.test(description)) {
            return fail(
                'a conventional commit description must not contain a Jira ticket such as [COSMIC-411]; put it in a "Refs: COSMIC-411" footer instead',
            );
        }
        if (PR_ANYWHERE.test(description)) {
            return fail(
                'a conventional commit description must not contain a pull request number such as (#99); merged and squashed commits use "<title> [COSMIC-NNN] (#PR)"',
            );
        }
        return [true];
    }

    const subTicket = SUB_TICKET.exec(header);
    if (subTicket) {
        const problem = checkTitle(subTicket.groups!.title);
        return problem ? fail(problem) : [true];
    }

    if (SUB_TICKET_PREFIX.test(header)) {
        return fail('a sub-ticket header must be "Sub-ticket [COSMIC-NNN]: <title> [COSMIC-NNN] (#PR)"');
    }

    const jira = JIRA.exec(header);
    if (jira) {
        const problem = checkTitle(jira.groups!.title);
        return problem ? fail(problem) : [true];
    }

    // Give a targeted hint for the most common mistakes.
    if (/^[A-Za-z]+(?:\([^)]*\))?!?:/.test(header)) {
        if (!/^[a-z]+(?:\([^)]*\))?!?:/.test(header)) {
            return fail('the type and scope must be lowercase');
        }
        if (/^[a-z]+(?:\([^)]*\))?!?:(?! )/.test(header)) {
            return fail('add exactly one space after the colon');
        }
        return fail('the description is missing, has extra spaces or has an invalid scope');
    }
    if (new RegExp(ANY_TICKET).test(header)) {
        if (!new RegExp(COSMIC_TICKET).test(header)) {
            return fail('only COSMIC tickets ([COSMIC-NNN]) are allowed');
        }
        if (!new RegExp(`${PR}$`).test(header)) {
            return fail('a Jira merge title must end with the pull request number, for example " (#99)"');
        }
        return fail('the ticket title is missing or badly spaced');
    }
    return fail('the header matches none of the allowed formats');
};

const plugin: Plugin = {
    rules: {
        'cosmic-header-format': headerFormat,
    },
};

export default plugin;