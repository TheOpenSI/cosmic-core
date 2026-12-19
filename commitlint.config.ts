import type { UserConfig } from '@commitlint/types';
import { RuleConfigSeverity } from '@commitlint/types';
import cosmicPlugin from './.github/scripts/commitlint.plugin';

const Configuration: UserConfig = {
    extends: ['@commitlint/config-conventional'],
    parserPreset: './.github/scripts/commitlint.parser-preset.ts',
    formatter: './.github/scripts/commitlint.formatter.ts',
    helpUrl: 'https://github.com/TheOpenSI/cosmic-core/blob/dev/docs/conventions/GIT.md',
    plugins: [cosmicPlugin],
    rules: {
        // Validates the whole header against the three allowed formats; see GIT.md.
        'cosmic-header-format': [RuleConfigSeverity.Error, 'always'],
        'type-enum': [
            RuleConfigSeverity.Error,
            'always',
            [
                'build',
                'chore',
                'ci',
                'docs',
                'feat',
                'fix',
                'init',
                'perf',
                'refactor',
                'revert',
                'style',
                'test',
            ],
        ],
        // Merged Jira titles have no type or parsed subject; cosmic-header-format checks them instead.
        'type-empty': [RuleConfigSeverity.Disabled],
        'subject-empty': [RuleConfigSeverity.Disabled],
        // Descriptions and titles may use any case and punctuation.
        'subject-case': [RuleConfigSeverity.Disabled],
        'subject-full-stop': [RuleConfigSeverity.Disabled],
        'header-max-length': [RuleConfigSeverity.Disabled],
        'body-max-length': [RuleConfigSeverity.Disabled],
        'body-max-line-length': [RuleConfigSeverity.Disabled],
        'footer-max-length': [RuleConfigSeverity.Disabled],
        'footer-max-line-length': [RuleConfigSeverity.Disabled],
    },
};

export default Configuration;