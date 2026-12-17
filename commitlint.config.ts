import type { UserConfig } from '@commitlint/types';
import { RuleConfigSeverity } from '@commitlint/types';

const Configuration: UserConfig = {
    extends: ['@commitlint/config-conventional'],
    parserPreset: './.github/scripts/commitlint.parser-preset.ts',
    formatter: './.github/scripts/commitlint.formatter.ts',
    helpUrl: 'https://github.com/TheOpenSI/cosmic-core/blob/dev/docs/conventions/GIT.md',
    rules: {
        'type-empty': [RuleConfigSeverity.Disabled],
        'header-max-length': [RuleConfigSeverity.Disabled],
        'body-max-length': [RuleConfigSeverity.Disabled],
        'body-max-line-length': [RuleConfigSeverity.Disabled],
        'footer-max-length': [RuleConfigSeverity.Disabled],
        'footer-max-line-length': [RuleConfigSeverity.Disabled],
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
    },
};

export default Configuration;