const ESCAPE_SEQUENCES = /\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)|[@-Z\\-_])/g;
const OVERWRITTEN = /[^\n]*\r(?!\n|$)/g;

export const readableOutput = (output) => output.replace(ESCAPE_SEQUENCES, "").replace(OVERWRITTEN, "");
