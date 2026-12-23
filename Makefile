# Miri Standard — local development tasks.
# The site is a derived artifact (schema-as-data rule): it is generated, never
# committed. `make site` builds into .generated/site (gitignored) for local
# review; CI publishes the same output to miri-whl/miri-whl.github.io.

OUT := .generated/site
PORT := 8000

.PHONY: lifecycle-pdf figures-current fixture-pack release-assets ci-coverage generator-fixtures validate-generator-fixtures generator-mutation mcp-fixtures validate-mcp-fixtures mcp-mutation cli-mutation python-mutation python-fixtures validate-python-fixtures score-python-fixtures checks-wheel help deps envelope consistency references validate validate-sample score-sample site serve clean lint spell links check figures

help: ## Show this help
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

deps: ## Install Python dependencies for the site generator
	pip install pyyaml jsonschema jinja2

validate: ## Validate check YAMLs against schemas/check-v3.json (as CI does)
	@python3 -c "\
	import json, pathlib, yaml, jsonschema; \
	schema = json.load(open('schemas/check-v3.json')); \
	jsonschema.Draft7Validator.check_schema(schema); \
	files = sorted(pathlib.Path('standards').glob('*/checks/*.yaml')); \
	[jsonschema.validate(yaml.safe_load(f.read_text()), schema) for f in files]; \
	print(f'{len(files)} check definitions valid')"

validate-sample: ## Validate examples/sample-sdk agent-metadata against the JSON Schemas
	@python3 -c "\
	import json, pathlib, jsonschema; \
	base = pathlib.Path('examples/sample-sdk/src/weather_sdk/agent-metadata'); \
	pairs = [('lifecycle.json','lifecycle-v1'), ('sdk-manifest.json','sdk-manifest-v1'), ('usage-patterns.json','usage-patterns-v1'), ('migration-guide.json','migration-guide-v1'), ('api-graph.json','api-graph-v1')]; \
	[jsonschema.validate(json.load(open(base/f)), json.load(open('schemas/'+s+'.json'))) for f,s in pairs]; \
	ex = base.parent/'AGENT_EXAMPLES.json'; \
	jsonschema.validate(json.load(open(ex)), json.load(open('schemas/agent-examples-v1.json'))); \
	print(f'{len(pairs)+1} sample-sdk metadata files valid (incl. AGENT_EXAMPLES.json)')"

score-sample: ## Build examples/sample-sdk and score it with miri (conformance gate; needs miri-py)
	@python3 tools/score_sample.py

fixtures: ## Build the consumption fixtures (bare/miri/adversarial) and verify identical source
	@python3 examples/fixtures/build_fixtures.py

validate-fixtures: fixtures ## Verify the fixture invariants (conforming twin valid; adversarial attacks live)
	@python3 tools/validate_fixtures.py

cli-fixtures: ## Build the greetctl CLI fixture arms (bare/1.0.0/1.1.0/adversarial) and verify one implementation
	@python3 examples/fixtures/cli/build_cli_fixtures.py

python-fixtures: ## Build the greetlib wheel fixture arms into examples/fixtures/python/build
	python3 examples/fixtures/python/build_python_fixtures.py

validate-python-fixtures: python-fixtures ## Assert the greetlib wheel fixtures still demonstrate their goldens
	python3 tools/validate_python_fixtures.py

validate-cli-fixtures: cli-fixtures ## Verify the CLI fixture invariants (release history exercised; C1-C12 live)
	@python3 tools/validate_cli_fixtures.py

mcp-fixtures: ## Build the greetmcp server fixture arms (conforming/adversarial/minimal)
	@python3 examples/fixtures/mcp/build_mcp_fixtures.py

validate-mcp-fixtures: mcp-fixtures ## Drive every arm and assert M1-M11 are live and the control arm is clean
	@python3 tools/validate_mcp_fixtures.py

generator-fixtures: ## Build the greetgen arms (one conforming, eleven each carrying one defect)
	@python3 examples/fixtures/generator/build_generator_fixtures.py

validate-generator-fixtures: generator-fixtures ## Drive every greetgen arm and assert G1-G11 are live
	@python3 tools/validate_generator_fixtures.py

generator-mutation: generator-fixtures ## Null each arm's defect and require the validator to notice
	# The same gate as the other three suites, on a suite that drives a program rather than reading
	# an artifact. It bites harder here because several arms are probed against the same hostile
	# declarations, so counting any failure as detection would certify a golden that tests nothing.
	@python3 tools/validate_generator_fixtures.py --mutation-test

release-assets: fixture-pack checks-wheel ## Build both release assets, so a pull request proves they still build
	# Neither asset was built by anything on a pull request until 0.12.0 - both were produced for the
	# first time by publish-checks.yml, at the tag. That is why the fixture pack shipped the greetmcp
	# suite with no validator to drive it for a whole release: no PR ever built the pack, so nothing
	# noticed. Both builders glob the tree for content and hand-list the metadata about it, which is
	# the shape that goes stale silently, so both now carry their own guard and both now run here.

ci-coverage: ## Fail if a gate in `make check` has no counterpart in .github/workflows/ci.yml
	@python3 tools/check_ci_coverage.py

mcp-mutation: mcp-fixtures ## Disarm each attack in turn and require the validator to notice
	# A validator that passes whether or not the attack is present asserts nothing. This is the
	# gate that keeps that from being true here, and it found two dead assertions before the
	# suite shipped. It rebuilds the arms once per switch, so it is the slow one.
	@python3 tools/validate_mcp_fixtures.py --mutation-test

cli-mutation: cli-fixtures ## Repair each CLI attack in turn and require the validator to notice
	# Generalized from mcp-mutation in 0.11.0. It found three dead assertions on first run: C3
	# asserted only that an authoritative source was DECLARED, C6's changelog limb was satisfied
	# by C2's banner rather than by its own attack, and C12 had a golden and no assertion at all.
	@python3 tools/validate_cli_fixtures.py --mutation-test

python-mutation: python-fixtures ## Repair each wheel arm's defect and require the validator to notice
	# Same gate on the wheel side, where it found two arms (P7, P12) shipping a golden with no
	# liveness assertion. After 0.11.0 it rebuilds ONLY the arm a mutation touches: a patch edits
	# one file under one arm, so the other sixteen cannot have changed, and rebuilding them was
	# most of CI's schema job. The builder still byte-compares the rebuilt arm against its
	# already-built siblings, so the attribution guarantee is not what paid for the speed.
	@python3 tools/validate_python_fixtures.py --mutation-test

figures: ## Redraw every committed figure in assets/figures (no browser, no npx)
	python3 tools/build_figures.py

lifecycle-pdf: figures ## Re-render the committed lifecycle PDFs (needs Chrome or Chromium)
	python3 tools/build_lifecycle_pdf.py

figures-current: ## Fail if a committed figure disagrees with what the generator would draw
	# The check counts inside a figure are read from the YAML at draw time, so a figure can state a
	# number no document states. `make consistency` scans prose and cannot see inside an SVG.
	@python3 tools/build_figures.py --check

consistency: ## Catch count/reference/table drift the linters do not see
	python3 tools/check_consistency.py

envelope: ## Validate discovery-envelope-v1.json in both directions (accept + reject)
	python3 tools/validate_envelope_schema.py

findings-schema: ## Validate agent-findings-v1.json in both directions (accept + reject)
	@python3 tools/validate_findings_schema.py

score-cli-linter: ## Prove the CLI golden harness rejects an inert AND a screaming linter
	@python3 tools/score_cli_linter.py --self-test

score-python-fixtures: ## Prove the greetlib golden harness rejects linters that game it
	python3 tools/score_python_fixtures.py --self-test


references: ## Verify every check's spec citations resolve (--report for reconciliation)
	python3 tools/check_references.py

checks-wheel: validate ## Build the check definitions as a data-only wheel into .generated/checks-wheel/dist
	python3 tools/build_checks_wheel.py

fixture-pack: validate-fixtures validate-cli-fixtures validate-python-fixtures validate-mcp-fixtures validate-generator-fixtures ## Build the fixture suites as a release tarball
	# Gated on the suites' own validators: a pack of fixtures that no longer demonstrate their cases
	# is worse than no pack, because it looks like test material.
	python3 tools/build_fixture_pack.py

site: validate ## Generate the site into .generated/site for local review
	python3 tools/generate_site.py --out $(OUT)

serve: site ## Generate, then serve at http://localhost:8000
	@echo "Serving at http://localhost:$(PORT)/ (Ctrl-C to stop)"
	python3 -m http.server -d $(OUT) $(PORT)

clean: ## Remove generated site output
	rm -rf .generated site

lint: ## Lint Markdown (CI: markdownlint-cli2)
	# Pinned to the version markdownlint-cli2-action@v16 bundles. Unpinned, npx resolves to a newer
	# release whose added rules (MD060) fail files CI accepts, so `make check` went red on untouched files.
	# Exclusions must be `#`-prefixed globs here: `.markdownlintignore` is a markdownlint-cli v1 file and
	# cli2 does not read it, so its `memory-bank/**` and `.claude/**` entries are inert — both are linted.
	npx -y markdownlint-cli2@0.13 "**/*.md" "#node_modules" "#.generated" "#examples/fixtures/*/build"

spell: ## Spell-check Markdown (CI: cspell)
	# Pinned for the same reason as `lint`. Note pinning cspell does NOT pin its dictionaries: a real
	# English word can sit in the locally-resolved en_US trie and be absent from the one cspell-action
	# bundles, which passes here and fails CI (this happened with `evaluable`). The version-independent
	# fix for such a word is to add it to `.cspell.json` words, not to rely on either dictionary.
	npx -y cspell@8 --config .cspell.json --no-progress "**/*.md"

links: ## Check Markdown links (CI: markdown-link-check)
	# xargs, not `-exec`: `find -exec` reports find's exit status, so this target printed dead links
	# and still exited 0. xargs exits 123 when any invocation fails, which is what makes `check` red.
	find . -name '*.md' -not -path './node_modules/*' -not -path './.generated/*' -not -path '*/fixtures/*/build/*' -print0 \
		| xargs -0 -n1 npx -y markdown-link-check -q -c .markdown-link-check.json
	# -q prints nothing for a clean file, so a passing run is otherwise silent and reads as "did nothing".
	@echo "links: $$(find . -name '*.md' -not -path './node_modules/*' -not -path './.generated/*' -not -path '*/fixtures/*/build/*' \
		| wc -l | tr -d ' ') file(s), no dead links"

# consistency, envelope and references are CI steps in their own right (ci.yml), and this target
# claimed to run everything CI runs while omitting all three - so a local green could still fail
# CI, and the reference gate added in 0.7.2 was enforced in CI and by nothing a contributor runs.
# A claim about coverage that nothing verifies is the defect this repository keeps finding in
# other people's checks.
check: validate validate-sample validate-fixtures validate-cli-fixtures validate-python-fixtures validate-mcp-fixtures validate-generator-fixtures mcp-mutation cli-mutation python-mutation generator-mutation release-assets ci-coverage findings-schema score-cli-linter score-python-fixtures figures-current consistency envelope references lint spell links ## Run everything CI runs locally (except the miri score gate)
