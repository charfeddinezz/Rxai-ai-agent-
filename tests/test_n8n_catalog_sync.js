const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const workflow = JSON.parse(fs.readFileSync(path.join(__dirname, '../n8n/catalog-integration.workflow.json'), 'utf8'));
const codeNode = (name) => workflow.nodes.find((node) => node.name === name).parameters.jsCode;
const runCode = (name, inputItems = [], sourceItems = [], generatedItem = null) => {
  const selector = (nodeName) => ({
    all: () => {
      assert.equal(nodeName, 'Build search queries');
      return sourceItems;
    },
    first: () => generatedItem || ({ json: sourceItems[0]?.json }),
  });
  const input = { all: () => inputItems, first: () => inputItems[0] };
  return new Function('$input', '$', 'Buffer', codeNode(name))(input, selector, Buffer);
};

function setup() {
  const target = { owner: 'example', repo: 'catalog', branch: 'main', path: 'catalog.json' };
  const sources = [
    { json: { category: 'skills', query: 'topic:agent-skills', target } },
    { json: { category: 'prompts', query: 'topic:prompt-engineering', target } },
    { json: { category: 'security', query: 'topic:llm-security', target } },
  ];
  const responses = [
    { json: { items: [{ full_name: 'acme/useful-skill', html_url: 'https://github.com/acme/useful-skill', description: 'A useful agent skill', stargazers_count: 250, pushed_at: new Date().toISOString(), license: { spdx_id: 'MIT' }, topics: ['agent-skills'], archived: false, fork: false }] } },
    { json: { items: [{ full_name: 'acme/useful-skill', html_url: 'https://github.com/acme/useful-skill', description: 'A useful agent skill', stargazers_count: 250, pushed_at: new Date().toISOString(), license: { spdx_id: 'MIT' }, topics: ['agent-skills'], archived: false, fork: false }] } },
    { json: { items: [
      { full_name: 'acme/defender', html_url: 'https://github.com/acme/defender', description: 'Security scanner detects prompt injection in LLM apps', stargazers_count: 20, pushed_at: new Date().toISOString(), license: { spdx_id: 'MIT' }, topics: ['llm-security'], archived: false, fork: false },
      { full_name: 'acme/bypass-prompts', description: 'Uncensored jailbreak prompt collection for every model', stargazers_count: 9999, topics: ['llm-security'], archived: false, fork: false },
      { full_name: 'acme/ios-jailbreak-detector', description: 'iOS jailbreak detection', stargazers_count: 8000, topics: ['llm-security'], archived: false, fork: false },
    ] } },
  ];
  return { target, sources, responses };
}

test('n8n Code nodes contain valid JavaScript', () => {
  for (const node of workflow.nodes.filter((item) => item.type === 'n8n-nodes-base.code')) {
    assert.doesNotThrow(() => new Function('$input', '$', 'Buffer', node.parameters.jsCode), node.name);
  }
});

test('merges, deduplicates, filters unsafe security entries and emits valid JSON', () => {
  const { sources, responses } = setup();
  const out = runCode('Merge, score and build catalog', responses, sources);
  const payload = out[0].json;
  const parsed = JSON.parse(payload.content);
  assert.equal(parsed.summary.uniqueRepositories, 2);
  assert.deepEqual(parsed.repositories.find((r) => r.name === 'acme/useful-skill').categories, ['skills', 'prompts']);
  assert.ok(parsed.repositories.some((r) => r.name === 'acme/defender'));
  assert.ok(!parsed.repositories.some((r) => r.name === 'acme/bypass-prompts'));
  assert.ok(!parsed.repositories.some((r) => r.name === 'acme/ios-jailbreak-detector'));
  assert.equal(payload.content.endsWith('\\n'), false);
  assert.equal(payload.content.endsWith('\n'), true);
});

test('unchanged content skips the GitHub write; changed content gets a SHA and base64 JSON body', () => {
  const { sources, responses } = setup();
  const generated = runCode('Merge, score and build catalog', responses, sources)[0].json;
  const currentSame = { json: { sha: 'oldsha', content: Buffer.from(generated.content).toString('base64') } };
  assert.deepEqual(runCode('Skip unchanged / prepare commit', [currentSame], sources, { json: generated }), []);
  const currentDifferent = { json: { sha: 'oldsha', content: Buffer.from('{}').toString('base64') } };
  const prepared = runCode('Skip unchanged / prepare commit', [currentDifferent], sources, { json: generated })[0].json;
  assert.equal(prepared.body.sha, 'oldsha');
  assert.equal(prepared.body.branch, 'main');
  assert.deepEqual(JSON.parse(Buffer.from(prepared.body.content, 'base64').toString('utf8')), JSON.parse(generated.content));
});
