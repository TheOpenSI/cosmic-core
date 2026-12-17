import type { ParserPreset } from '@commitlint/types';

const parserPreset: ParserPreset = {
    parserOpts: {
        headerPattern: /^(?=(?:[a-z]+(?:\([^)]+\))?!?:\s*.+)|(?:.*\[[A-Z]+-\d+\](?:\s\(#\d+\))?$))(?:(?:([a-z]+)(?:\(([^)]+)\))?!?:\s*)|(?:.*?\s(?=\[[A-Z]+-\d+\](?:\s\(#\d+\))?$)))?(\[[A-Z]+-\d+\](?:\s\(#\d+\))?|.+)$/,
        headerCorrespondence: ['type', 'scope', 'subject'],
    },
};

export default parserPreset;