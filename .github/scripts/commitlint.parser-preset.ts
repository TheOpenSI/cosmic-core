import type { ParserPreset } from '@commitlint/types';

/**
 * Splits conventional headers ("<type>(<scope>)!: <description>") into type, scope and subject so
 * the stock type and scope rules can run on them. Headers in the merged Jira formats are left
 * unsplit; the "cosmic-header-format" rule in .github/scripts/commitlint.plugin.ts validates every
 * header in full, whichever format it uses.
 */
const parserPreset: ParserPreset = {
    parserOpts: {
        headerPattern: /^([a-z]+)(?:\(([^)]*)\))?!?: (.+)$/,
        headerCorrespondence: ['type', 'scope', 'subject'],
        breakingHeaderPattern: /^([a-z]+)(?:\(([^)]*)\))?!: (.+)$/,
    },
};

export default parserPreset;