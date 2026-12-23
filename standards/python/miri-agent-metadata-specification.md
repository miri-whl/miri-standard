# Miri Standard: Pre-Parsed Agent Metadata Specification

*Specification Version: 0.4-draft*  
*Status: Draft*  
*Created: 2025*

## Abstract

This specification defines pre-parsed, structured metadata formats that travel inside Python wheel packages, so the
information an agent needs about a package is available offline and version-locked to the exact code it describes,
without re-deriving it from source on every use. The intended benefit — faster, more reliable agent integration with
SDKs and libraries — is a design goal of the standard, not yet a measured result.

## Table of Contents

1. [Problem Statement](#1-problem-statement)
2. [Solution Overview](#2-solution-overview)
3. [Agent Metadata Directory Structure](#3-agent-metadata-directory-structure)
4. [Core Metadata Files](#4-core-metadata-files)
5. [Automated Generation](#5-automated-generation)
6. [Integration Patterns](#6-integration-patterns)
7. [Performance Optimization](#7-performance-optimization)
8. [Implementation Requirements](#8-implementation-requirements)
9. [Security Considerations](#9-security-considerations)

## 1. Problem Statement

### 1.1 Current Inefficiencies

Autonomous agents face significant performance bottlenecks when working with Python packages:

- **Continuous Re-parsing**: Agents repeatedly parse the same documentation and examples
- **Unstructured Data**: Free-form text must be re-read and interpreted each session, at token cost
- **Version Inconsistency**: Documentation often lags behind code changes
- **Context Loss**: Agents lose learned patterns between sessions
- **Slow Discovery**: Sequential reading of documentation prevents instant API comprehension

### 1.2 Performance Impact

These inefficiencies result in:

- **Slow Integration**: understanding an unfamiliar SDK from unstructured sources is slow and repeated each session
- **Repeated Work**: Same parsing operations across multiple projects
- **Inconsistent Results**: Varying interpretation of unstructured documentation
- **Resource Waste**: Unnecessary compute cycles on repetitive tasks

## 2. Solution Overview

### 2.1 Pre-Parsed Metadata Approach

The Miri Standard addresses these issues by providing:

- **Structured API Index**: Machine-readable API signatures and metadata
- **Usage Pattern Library**: Pre-extracted, categorized code patterns
- **Migration Guides**: Structured version change documentation
- **Agent Prompt Templates**: Optimized interaction guides for different agent types

### 2.2 Key Benefits

- **Direct Consumption**: Agents read structured data without re-deriving it from prose
- **Consistent Structure**: Standardized formats reduce interpretation ambiguity
- **Version Synchronization**: Build-time generation keeps metadata in step with the code
- **Offline Availability**: Metadata ships with the artifact — no external fetch
- **Context Preservation**: Structured patterns enable better code suggestions

## 3. Agent Metadata Directory Structure

### 3.1 Enhanced Wheel Structure

```text
package-1.0.0-py3-none-any.whl
├── package/                          # Standard package code
│   ├── __init__.py
│   └── core.py
├── package/agent-metadata/           # Miri: Pre-parsed agent data
│   ├── sdk-manifest.json            # Core API index (required)
│   ├── usage-patterns.json          # Common code patterns (required)
│   ├── migration-guide.json         # Version-specific changes
│   ├── prompt-templates.md          # Agent interaction guides
│   ├── api-graph.json              # API relationship graph
│   └── lifecycle.json              # Identity, advisory sources (required)
├── package/examples/                # Miri: Example code
└── package-1.0.0.dist-info/        # Standard + Miri metadata
    ├── METADATA
    ├── AGENT_EXAMPLES.json
    └── ...
```

### 3.2 Directory Organization

The `agent-metadata/` directory contains pre-processed data optimized for agent consumption:

- **Immediate Access**: No parsing required, direct JSON consumption
- **Structured Relationships**: API connections and dependencies mapped
- **Context-Rich**: Includes usage patterns, examples, and migration paths
- **Version-Aware**: Synchronized with package version automatically

## 4. Core Metadata Files

### 4.1 sdk-manifest.json (Required)

**Purpose**: Core API index with structured signatures and metadata.

**Schema**:

```json
{
  "$schema": "https://miri-whl.github.io/schemas/sdk-manifest-v1.json",
  "sdk_version": "1.2.0",
  "generated_at": "2025-08-30T12:00:00Z",
  "miri_version": "1.0",
  "quick_reference": {
    "primary_classes": ["DatabaseClient", "QueryBuilder", "Transaction"],
    "key_methods": ["connect", "query", "execute", "migrate"],
    "common_imports": [
      "from your_sdk import DatabaseClient",
      "from your_sdk.query import QueryBuilder"
    ],
    "typical_workflow": [
      "client = DatabaseClient(connection_string)",
      "client.connect()",
      "result = client.query('SELECT * FROM users')",
      "client.close()"
    ]
  },
  "api_index": {
    "DatabaseClient": {
      "type": "class",
      "purpose": "Main database interface for connection and query management",
      "complexity": "intermediate",
      "init_params": {
        "connection_string": {
          "type": "str",
          "required": true,
          "description": "Database connection string",
          "example": "postgresql://user:pass@localhost/db"
        },
        "timeout": {
          "type": "int",
          "required": false,
          "default": 30,
          "description": "Connection timeout in seconds"
        }
      },
      "key_methods": {
        "connect": {
          "purpose": "Establish database connection",
          "returns": "bool",
          "raises": ["ConnectionError", "AuthenticationError"],
          "example": "success = client.connect()"
        },
        "query": {
          "purpose": "Execute SQL query and return results",
          "params": {
            "sql": {"type": "str", "description": "SQL query string"},
            "params": {"type": "dict", "required": false, "description": "Query parameters"}
          },
          "returns": "QueryResult",
          "example": "result = client.query('SELECT * FROM users WHERE id = %(id)s', {'id': 123})"
        }
      },
      "usage_patterns": ["basic_connection", "parameterized_query", "transaction_handling"],
      "related_classes": ["QueryBuilder", "Transaction"],
      "common_errors": ["ConnectionError", "QuerySyntaxError", "AuthenticationError"]
    },
    "QueryBuilder": {
      "type": "class",
      "purpose": "Fluent interface for building SQL queries programmatically",
      "complexity": "advanced",
      "usage_patterns": ["fluent_query", "dynamic_filtering"],
      "example": "query = QueryBuilder().select('*').from_table('users').where('active', True)"
    }
  },
  "error_handling": {
    "ConnectionError": {
      "when": "Database connection fails",
      "common_causes": ["Invalid connection string", "Network issues", "Database unavailable"],
      "solutions": ["Check connection string", "Verify network connectivity", "Ensure database is running"]
    }
  },
  "configuration": {
    "environment_variables": {
      "DATABASE_URL": "Primary database connection string",
      "DB_TIMEOUT": "Connection timeout override"
    },
    "config_files": {
      "database.yaml": "YAML configuration for multiple environments"
    }
  }
}
```

### 4.2 usage-patterns.json (Required)

**Purpose**: Pre-extracted, categorized code patterns for common use cases.

**Schema**:

```json
{
  "$schema": "https://miri-whl.github.io/schemas/usage-patterns-v1.json",
  "version": "1.0",
  "generated_at": "2025-08-30T12:00:00Z",
  "patterns": [
    {
      "id": "basic_connection",
      "name": "Basic Database Connection",
      "description": "Standard pattern for connecting to database and executing queries",
      "complexity": "beginner",
      "category": "connection",
      "tags": ["connection", "query", "basic"],
      "code": "from your_sdk import DatabaseClient\n\n# Initialize client\nclient = DatabaseClient('postgresql://user:pass@localhost/db')\n\n# Connect and query\nclient.connect()\nresult = client.query('SELECT * FROM users')\nprint(f'Found {len(result)} users')\n\n# Always close connection\nclient.close()",
      "explanation": {
        "steps": [
          "Import the DatabaseClient class",
          "Create client instance with connection string", 
          "Establish connection to database",
          "Execute SQL query",
          "Process results",
          "Close connection to free resources"
        ],
        "key_points": [
          "Always close connections to prevent resource leaks",
          "Use connection strings for configuration",
          "Handle connection errors appropriately"
        ]
      },
      "variations": [
        {
          "name": "With context manager",
          "code": "with DatabaseClient('postgresql://...') as client:\n    result = client.query('SELECT * FROM users')\n    # Connection automatically closed"
        }
      ],
      "related_patterns": ["parameterized_query", "error_handling"],
      "prerequisites": [],
      "estimated_time": "2 minutes"
    },
    {
      "id": "parameterized_query",
      "name": "Parameterized Query Execution",
      "description": "Safe query execution with parameters to prevent SQL injection",
      "complexity": "intermediate",
      "category": "security",
      "tags": ["query", "security", "parameters"],
      "code": "# Safe parameterized query\nuser_id = 123\nresult = client.query(\n    'SELECT * FROM users WHERE id = %(user_id)s AND active = %(active)s',\n    {'user_id': user_id, 'active': True}\n)\n\n# Multiple parameter styles supported\nresult = client.query(\n    'SELECT * FROM orders WHERE user_id = ? AND status = ?',\n    [user_id, 'completed']\n)",
      "explanation": {
        "security_note": "Always use parameterized queries to prevent SQL injection attacks",
        "parameter_styles": ["named (%(name)s)", "positional (?)", "numeric (:1, :2)"]
      },
      "prerequisites": ["basic_connection"],
      "estimated_time": "3 minutes"
    }
  ],
  "categories": {
    "connection": {
      "name": "Database Connection",
      "description": "Patterns for establishing and managing database connections",
      "patterns": ["basic_connection", "connection_pooling"]
    },
    "security": {
      "name": "Security Best Practices", 
      "description": "Secure coding patterns and practices",
      "patterns": ["parameterized_query", "authentication"]
    }
  },
  "learning_paths": {
    "beginner": {
      "name": "Getting Started Path",
      "description": "Essential patterns for new users",
      "patterns": ["basic_connection", "simple_query", "error_handling"],
      "estimated_total_time": "15 minutes"
    },
    "production": {
      "name": "Production Ready Path",
      "description": "Patterns for production deployment",
      "patterns": ["connection_pooling", "parameterized_query", "transaction_handling", "monitoring"],
      "estimated_total_time": "45 minutes"
    }
  }
}
```

#### 4.2.1 Pattern order within a learning path

`learning_paths[*].patterns` is an **ordered** list, and the only orderable fact a pattern carried was
`complexity`, which has three values. Every pattern at one level was therefore tied, and the
tie went to whatever the generator read first. On one producer's output the beginner path matched the build host's
directory order exactly: the pattern its author wrote to come first landed fourth, and a second machine could
order it differently again. `order`, added at 0.9.0, is the author's input to that decision.

```json
{
  "id": "first_typed_call",
  "name": "First typed call",
  "description": "Build a client and read one page of results",
  "complexity": "beginner",
  "order": 0,
  "category": "basics",
  "code": "client = Client(token=…)\nprint(client.devices.list(limit=1))"
}
```

**It orders within a complexity level, never across one.** A `beginner` pattern declaring `order: 9` still precedes
an `advanced` one declaring `order: 0`. `complexity` already answers the coarse question, and two fields deciding
one order is how they come to disagree, so comparing `order` across levels is undefined rather than merely
discouraged.

**The published array MUST honor the orders it names.** Within one `learning_paths[*].patterns` array, for any two
patterns of equal `complexity` that both declare `order`, the one with the lower value MUST appear earlier; and a
pattern declaring no `order` MUST NOT appear before one of equal `complexity` that declares one. Without the second
half the field is decorative: most authors declare nothing, and an undeclared pattern free to float to the front
leaves the author who did declare one with no guarantee.

**An absent `order` is not `0`.** It means the producer places the pattern, which is the behavior every existing
document already has. A document that declares the field nowhere is unchanged by this section.

**Equal values are a tie, not an error.** Two patterns of equal `complexity` declaring the same `order` are
conforming, and the producer breaks the tie. It MUST break it the same way on every build of the same tree: the
order of `patterns` and of every learning path MUST be a function of the package's content, never of the build
host. A directory iteration order is not a property of the package.

**The array as published is what a consumer reads.** A consumer reads `learning_paths[*].patterns` top to bottom
and MUST NOT re-sort it, by `order` or by `complexity`. The producer has applied both already, and a path is not
obliged to run beginner-first: the sample SDK's `production` path opens on an `intermediate` pattern because that
is where production concerns start. `order` constrains what a producer may publish; it is not a second ordering for
a consumer to apply.

**One `order` serves every path the pattern appears in**, because the field sits on the pattern rather than on a
path's entry. An author wanting a pattern early in one path and late in another has only the arrays themselves,
which carry that difference without any new vocabulary. The rule above is stated pairwise for the same reason: it
holds independently in every path the pattern appears in, and never requires two paths to agree.

The `patterns` operation ([Discovery Contract §3.7](../consumption/discovery-contract.md)) carries `order` through,
since it returns each entry whole. That operation's own output ordering is by pattern `id` and is unaffected.

**What scores this.** Nothing, at 0.9.0. `MIRI-PY-008` validates `usage-patterns.json` against its schema, which
settles the field's type and says nothing about its relation to the arrays, and JSON Schema draft-07 cannot
compare one array's members against another array's contents. The array rule above is statically decidable from
the document alone and a linter MAY report a violation; the reproducibility requirement is decidable only by
building the same tree twice, which is outside the artifact-inspection model
([Linter Checklist](linter-checklist.md)) and would be a build-system check rather than a wheel check.

### 4.3 migration-guide.json (Version-Dependent)

**Purpose**: Structured documentation of version changes and migration paths.

**Schema**:

```json
{
  "$schema": "https://miri-whl.github.io/schemas/migration-guide-v1.json",
  "from_version": "1.1.x",
  "to_version": "1.2.0",
  "migration_type": "minor",
  "generated_at": "2025-08-30T12:00:00Z",
  "summary": {
    "breaking_changes": 2,
    "new_features": 5,
    "deprecations": 3,
    "estimated_migration_time": "30 minutes"
  },
  "breaking_changes": [
    {
      "id": "method_rename_execute_to_query",
      "severity": "high",
      "component": "DatabaseClient",
      "change": "Method DatabaseClient.execute() renamed to query()",
      "reason": "Improved API consistency and clarity",
      "old_code": "result = client.execute('SELECT * FROM users')",
      "new_code": "result = client.query('SELECT * FROM users')",
      "migration_steps": [
        "Find all calls to client.execute()",
        "Replace with client.query()",
        "Update any error handling for new exception types"
      ],
      "automated_fix": {
        "find_pattern": "\\.execute\\(",
        "replace_pattern": ".query(",
        "confidence": "high"
      },
      "affected_patterns": ["basic_connection", "parameterized_query"]
    }
  ],
  "new_features": [
    {
      "id": "async_support",
      "name": "Async/Await Support",
      "description": "Added async versions of all database operations",
      "example": "async with AsyncDatabaseClient(conn_str) as client:\n    result = await client.query('SELECT * FROM users')",
      "new_classes": ["AsyncDatabaseClient"],
      "new_methods": ["async_query", "async_connect"],
      "usage_patterns": ["async_connection", "async_transaction"]
    }
  ],
  "deprecations": [
    {
      "id": "legacy_connection_method",
      "deprecated": "DatabaseClient.legacy_connect()",
      "replacement": "DatabaseClient.connect()",
      "removal_version": "2.0.0",
      "migration": "Replace legacy_connect() calls with connect()"
    }
  ],
  "compatibility": {
    "python_versions": ["3.8+"],
    "dependencies": {
      "added": ["asyncpg>=0.25.0"],
      "updated": ["sqlalchemy>=1.4.0"],
      "removed": []
    }
  }
}
```

**Generation source for `deprecations`**: entries MUST be derived from the code's
[PEP 702](https://peps.python.org/pep-0702/) `@deprecated` markers at build time (see
[Lifecycle and Security Metadata §6](lifecycle-security-metadata.md)) — the decorators are the source of truth, the JSON
is the derived inventory.

### 4.4 prompt-templates.md (Optional)

**Purpose**: Agent-specific interaction guides and prompt templates.

```markdown
# Agent Prompt Templates

## Quick Start Prompts

### For Code Generation
```

Generate code using {package_name} to {task_description}.
Use the patterns from usage-patterns.json, specifically the "{pattern_id}" pattern.
Follow the API signatures from sdk-manifest.json.

```text

### For Debugging
```

Help debug this {package_name} code: {code_snippet}
Check against common errors in sdk-manifest.json error_handling section.
Suggest fixes based on usage patterns.

```text

### For Migration
```

Migrate this code from {package_name} v{old_version} to v{new_version}:
{code_snippet}

Use migration-guide.json for breaking changes and new features.

```text

## Agent-Specific Optimizations

### Cursor IDE Integration
- Prioritize usage-patterns.json for autocomplete suggestions
- Use sdk-manifest.json for parameter hints
- Reference migration-guide.json for version warnings

### Claude/ChatGPT Integration  
- Load full sdk-manifest.json as context
- Reference specific patterns by ID
- Use structured error handling guides

### GitHub Copilot Integration
- Embed usage patterns as comments
- Use API signatures for function completion
- Reference common imports for suggestions
```

### 4.5 api-graph.json (Withdrawn at 0.7.3)

**Status: withdrawn.** A wheel MUST NOT be required to ship this document and a consumer MUST NOT expect it.
The heading is kept so §4.6 and §4.7 do not renumber and every citation of them still resolves.

`api-graph.json` carried a name and a kind per node, and edges with a declared relationship. What it could not
carry is the thing a consumer most needs: a signature, a position, an identity that survives a rename, or any
way to tell whether a symbol **changed shape** between two releases. Of 270 real API updates measured across
eight Python libraries, 128 were modifications — symbols that kept their name and changed — and a graph keyed
on names is blind to all of them.

Replaced by two things that already existed or were cheaper to add:

- **Structure a consumer reads**: `sdk-manifest.json` `api_index`, which is JSON, which every consumer can
  parse, and whose `signature` field is what MIRI-PY-043 compares across releases.
- **Structure a tool queries**: a precomputed index in a published format, declared in `sdk-manifest.json`
  `code_index` — see [Miri Wheel Extensions §5.5](miri-python-wheel-extensions.md) and MIRI-PY-045 (SHOULD).

`schemas/api-graph-v1.json` stays published and frozen. A wheel that already ships the document is not
non-conforming for carrying it; nothing scores it either way, and MIRI-PY-010 records where the obligation went.

### 4.6 lifecycle.json (Required)

**Purpose**: Package identity (purl), authoritative advisory sources, update-check endpoint, and support status — so
agents and scanners can answer "is this package vulnerable?" and "is this package current?" at call time, for both open
source and private packages.

This file is fully specified in [Lifecycle and Security Metadata](lifecycle-security-metadata.md), including the open
source defaults (PyPI + public OSV), the private/internal package requirements (private purl namespaces, internal
OSV-schema advisory sources), and the relationship to PEP 770 SBOMs. Like all files in this directory, it MUST be
generated at build time.

It also carries `artifact_kind`, which says whether this wheel is a `library` or a `tool`
([Lifecycle §3.4](lifecycle-security-metadata.md)). The field decides whether five checks in this specification's
family apply: a wheel that ships a command line or an MCP server and asks nobody to import it has no API for
`MIRI-PY-007`, `008`, `014`, `015` and `036` to judge, so those are excluded rather than failed. Absent means
`library`, so a wheel that declares nothing is judged exactly as it was before the field existed.

### 4.7 changelog.json (Version-Dependent)

**Purpose**: Machine-readable release history, so that "what was fixed" has a home a consumer's tooling can read.
`migration-guide.json` records breaking changes; nothing recorded fixes, and a fix shipped with a silent changelog never
reached the downstream that had reported the bug. That incident produced this document.

**Schema**: [`changelog-v1.json`](../../schemas/changelog-v1.json). The shape mirrors the CLI family's
`changelog --since` payload (`MIRI-CLI-029`) so both targets share one vocabulary.

```json
{
  "$schema": "https://miri-whl.github.io/schemas/changelog-v1.json",
  "schema_version": "1",
  "generated_at": "2026-09-18T12:00:00Z",
  "releases": [
    {"version": "1.2.0", "date": "2026-09-18",
     "added":   [{"summary": "Batch fetch", "symbols": ["Client.batch"]}],
     "changed": [{"summary": "fetch() retries on 429", "symbols": ["Client.fetch"], "refs": ["#412"]}],
     "fixed":   [{"summary": "Timeout was ignored under TLS", "refs": ["#408"]}],
     "removed": [{"summary": "Legacy fetch", "symbols": ["Client.legacy_fetch"]}]}
  ]
}
```

**Requirements**:

- Conditional on a previous release existing, exactly as `migration-guide.json` (§4.3): a first release MAY ship it with
  its initial entry. Whenever the document ships, the rules below apply (`MIRI-PY-041`).
- `releases[0].version` MUST equal the wheel's own version. A changelog whose newest entry describes an earlier release
  is *version silence* — the single rule that would have caught the originating incident (`MIRI-PY-042`).
- Every public interface in the measured delta against the previous release (`sdk-manifest.json` `api_index`, both
  directions) MUST appear in a `releases[0]` entry's `symbols`. An artifact that measurably changed while its changelog is
  silent is an *uncovered delta* (`MIRI-PY-043`).
- Every name in any `symbols` array MUST resolve in the current release's `api_index`, or — for `removed` and `deprecated`
  entries — the previous release's. A symbol resolving in neither is a *dangling claim* (`MIRI-PY-044`).
- `deprecated` and `removed` entries MUST agree with `migration-guide.json`; the latter remains the authoritative record
  of the two-phase lifecycle (§4.3).

**Consumer note**: a `dependency.version_change` trigger can answer "what changed since X" for a library from this
document alone, which is the read the Consumption Map's upgrade task (§3.3) had no artifact for.

## 5. Automated Generation

### 5.1 Build-Time Generation

**Integration with setup.py/pyproject.toml**:

```python
# build_metadata.py
import inspect
import json
import ast
from datetime import datetime, timezone
from pathlib import Path

class AgentMetadataGenerator:
    """Generate pre-parsed agent metadata from source code."""
    
    def __init__(self, package_name, version):
        self.package_name = package_name
        self.version = version
        self.metadata_dir = Path(f"src/{package_name}/agent-metadata")
        
    def generate_all(self):
        """Generate all agent metadata files."""
        self.metadata_dir.mkdir(exist_ok=True)
        
        # Generate core files
        self.generate_sdk_manifest()
        self.generate_usage_patterns()
        self.generate_migration_guide()
        
        print(f"Generated agent metadata in {self.metadata_dir}")
    
    def generate_sdk_manifest(self):
        """Generate sdk-manifest.json from source code inspection."""
        manifest = {
            "sdk_version": self.version,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "miri_version": "1.0",
            "quick_reference": self._extract_quick_reference(),
            "api_index": self._extract_api_index(),
            "error_handling": self._extract_error_handling(),
            "configuration": self._extract_configuration()
        }
        
        with open(self.metadata_dir / "sdk-manifest.json", "w") as f:
            json.dump(manifest, f, indent=2)
    
    def _extract_api_index(self):
        """Extract API signatures using AST parsing."""
        api_index = {}
        
        # Scan all Python files in package
        package_path = Path(f"src/{self.package_name}")
        for py_file in package_path.rglob("*.py"):
            if py_file.name.startswith("_"):
                continue
                
            tree = ast.parse(py_file.read_text())
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    class_info = self._analyze_class(node, py_file)
                    if class_info:
                        api_index[node.name] = class_info
        
        return api_index
    
    def _analyze_class(self, class_node, file_path):
        """Analyze a class AST node to extract metadata."""
        docstring = ast.get_docstring(class_node)
        
        methods = {}
        for node in class_node.body:
            if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
                method_info = self._analyze_method(node)
                if method_info:
                    methods[node.name] = method_info
        
        return {
            "type": "class",
            "purpose": self._extract_purpose_from_docstring(docstring),
            "complexity": self._infer_complexity(class_node, methods),
            "key_methods": methods,
            "file": str(file_path.relative_to(Path("src")))
        }
    
    def generate_usage_patterns(self):
        """Extract usage patterns from tests and examples."""
        patterns = []
        
        # Scan test files for patterns
        test_patterns = self._extract_patterns_from_tests()
        patterns.extend(test_patterns)
        
        # Scan example files for patterns  
        example_patterns = self._extract_patterns_from_examples()
        patterns.extend(example_patterns)
        
        usage_data = {
            "version": "1.0",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "patterns": patterns,
            "categories": self._categorize_patterns(patterns),
            "learning_paths": self._generate_learning_paths(patterns)
        }
        
        with open(self.metadata_dir / "usage-patterns.json", "w") as f:
            json.dump(usage_data, f, indent=2)
```

### 5.2 Pre-commit Hook Integration

```bash
#!/bin/bash
# .git/hooks/pre-commit

echo "Generating agent metadata..."
python scripts/generate_agent_metadata.py

# Add generated files to commit
git add src/*/agent-metadata/

echo "Agent metadata updated and staged"
```

### 5.3 CI/CD Integration

```yaml
# .github/workflows/build.yml
name: Build with Agent Metadata

on: [push, pull_request]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Generate Agent Metadata
      run: |
        python scripts/generate_agent_metadata.py
        
    - name: Validate Metadata
      run: |
        python scripts/validate_agent_metadata.py
        
    - name: Build Package
      run: |
        python -m build
        
    - name: Verify Metadata in Wheel
      run: |
        python scripts/verify_wheel_metadata.py dist/*.whl
```

### 5.4 Generation Invariants (Normative)

Generated metadata is a factual projection of the source, consistent with the standard's "declare sources, not
verdicts" principle. A generator MUST observe the following invariants, and a consumer MAY rely on them; they are the
guarantees that make generated metadata trustworthy without re-reading the source.

- **Evidence-only sections.** `configuration` and `error_handling` in `sdk-manifest.json` MUST be populated only from
  what is evidenced in the source — environment reads (`os.getenv`/`os.environ[...]`) and `raise` sites respectively.
  When there is no such evidence, the section MUST be **omitted entirely**, never emitted empty or invented. A consumer
  therefore reads a present section as source-backed and an absent one as "the package declares none," with no third
  "fabricated" state.
- **`api_index` is the importable Python surface only.** Command-line entry points (console scripts) MUST be excluded
  from `api_index`; the CLI surface is described by the CLI standard's `--describe`, not by this file. This keeps
  `api_index` a name→file→signature map that a consumer can resolve against the installed package by import
  (the MIRI-PY-036 discipline).
- **`api_index` is a routing map, not an inventory.** Its purpose is to take a consumer from a name to a file and a
  signature. It is not a census of every public definition, and membership in it never settles whether a symbol
  exists: that is what the Discovery Contract's `resolve` operation is for, and `MIRI-CONSUMER-010` makes a consumer
  treating index membership as proof non-conforming. The console-script exclusion above is one consequence; a
  producer-declared scope is the other.
- **A producer MAY declare a narrower surface, and MUST say so when it does.** Setting `surface_coverage` to
  `declared` states that `api_index` describes a subset of the importable surface, and REQUIRES `surface_scope.exclude`
  to carry the patterns that were left out. Omitting `surface_coverage` means `complete`, so every manifest written
  before 0.8.0 keeps its meaning. A scoped index that does not declare itself is non-conforming. A consumer reading an
  absent symbol could not otherwise tell "not in this package" from "not in the declared scope", and a linter could
  not tell an empty delta from one it was unable to measure (`MIRI-PY-043`).
- **What counts as a public definition.** `MIRI-PY-036` compares `api_index` against the package in both
  directions, so the population has to be decidable the same way by every implementation. A definition is public
  when it is defined in a module of the installed import package and its name does not begin with `_`, except
  `__init__` and `__call__`, which are callable surface. **Where a module declares `__all__`, that declaration
  governs**: it is the author stating the module's public surface in the language's own terms, and an index that
  ignores it describes something the author did not claim. A re-export counts once, at its definition, never again
  at each module that re-exports it. **Inherited methods are out of scope**: a class entry's `key_methods` holds
  what that class itself defines. That is not a limit of static analysis but a consequence of what this document is.
  The index routes a consumer to where a name is described, and `resolve` (Discovery Contract §3.6) settles whether
  `client.close()` exists on the object, by reading the source rather than the index. Requiring every inherited
  member here would duplicate a hierarchy the package already states, and `MIRI-CONSUMER-010` already forbids a
  consumer treating index membership as proof of existence. The first and third rules were given by the miri-py
  team as their implementation's behavior; the second and fourth are decided here, the second against their
  implementation at their request.
- **Keys are dotted qualified names.** `api_index` keys share the key space the Discovery Contract's `resolve` (§3.6)
  and `graph` (§3.5) operations address: `Greeter`, `api.tenants.list_tenants`. That space is what a consumer may
  *ask* for, and `Greeter.greet` is a legitimate question; it is answered by walking into `key_methods` rather than
  by a key of that spelling, because a method is not a top-level entry. A `module`-typed entry
  carries its public members under `members`, and a class entry carries its methods under `key_methods`, so a name
  defined in many modules keeps one entry per module rather than one entry in total.
- **`api-graph.json` carries only source-evidenced structure.** Nodes carry their kind and edges carry a declared
  relationship derived from the source (inheritance, return type, call site). Scored or inferred values (importance /
  centrality, usage frequency) and synthesized usage `workflows` MUST NOT be emitted — a generator cannot derive them
  from the AST (see §4.5).
- **Build-time freshness.** Every file's `generated_at` MUST be stamped at build time from a single build clock, so the
  values fall inside the build window (MIRI-PY-011). Metadata hand-edited after generation, or copied stale into a
  later build, breaks the guarantee that the metadata describes the exact code it ships with.

These invariants are what a linter verifies and what a consumer trusts; an implementation that cannot honor one MUST
omit the affected surface rather than approximate it.

## 6. Integration Patterns

### 6.1 Agent Detection and Loading

```python
# Agent integration utility
import json
import importlib.resources
from pathlib import Path
from typing import Dict, Optional

class AgentMetadataLoader:
    """Load and cache pre-parsed agent metadata."""
    
    def __init__(self, package_name: str):
        self.package_name = package_name
        self._cache = {}
    
    def load_sdk_manifest(self) -> Optional[Dict]:
        """Load SDK manifest with caching."""
        if "manifest" not in self._cache:
            try:
                # Try to load from installed package
                metadata_dir = importlib.resources.files(self.package_name) / "agent-metadata"
                manifest_file = metadata_dir / "sdk-manifest.json"
                if manifest_file.exists():
                    self._cache["manifest"] = json.loads(manifest_file.read_text())
                else:
                    return None
            except (ImportError, FileNotFoundError):
                return None
        
        return self._cache.get("manifest")
    
    def load_usage_patterns(self) -> Optional[Dict]:
        """Load usage patterns with caching."""
        if "patterns" not in self._cache:
            try:
                metadata_dir = importlib.resources.files(self.package_name) / "agent-metadata"
                patterns_file = metadata_dir / "usage-patterns.json"
                if patterns_file.exists():
                    self._cache["patterns"] = json.loads(patterns_file.read_text())
                else:
                    return None
            except (ImportError, FileNotFoundError):
                return None
        
        return self._cache.get("patterns")
    
    def get_quick_reference(self) -> Optional[Dict]:
        """Get quick reference for immediate agent consumption."""
        manifest = self.load_sdk_manifest()
        if manifest:
            return manifest.get("quick_reference")
        return None
    
    def get_pattern_by_id(self, pattern_id: str) -> Optional[Dict]:
        """Get specific usage pattern by ID."""
        patterns = self.load_usage_patterns()
        if patterns:
            for pattern in patterns.get("patterns", []):
                if pattern.get("id") == pattern_id:
                    return pattern
        return None
    
    def get_api_signature(self, class_name: str, method_name: str = None) -> Optional[Dict]:
        """Get API signature for class or method."""
        manifest = self.load_sdk_manifest()
        if manifest and "api_index" in manifest:
            class_info = manifest["api_index"].get(class_name)
            if class_info and method_name:
                return class_info.get("key_methods", {}).get(method_name)
            return class_info
        return None

# Usage in agent integration
def integrate_with_cursor():
    """Example Cursor IDE integration."""
    loader = AgentMetadataLoader("your_sdk")
    
    # Get quick reference for autocomplete
    quick_ref = loader.get_quick_reference()
    if quick_ref:
        print("Available classes:", quick_ref.get("primary_classes"))
        print("Common imports:", quick_ref.get("common_imports"))
    
    # Get specific pattern for code generation
    pattern = loader.get_pattern_by_id("basic_connection")
    if pattern:
        print("Pattern code:", pattern.get("code"))
        print("Explanation:", pattern.get("explanation"))
```

### 6.2 .cursorrules Integration

```text
# .cursorrules for projects using Miri-compliant packages

## Agent Metadata Integration
- Always check for agent-metadata/ directory in installed packages
- Prioritize sdk-manifest.json for API signatures and quick reference
- Use usage-patterns.json for code suggestions and examples
- Reference migration-guide.json when updating package versions
- Prefer structured metadata over parsing raw documentation

## Code Generation Rules
- Use quick_reference.common_imports for import statements
- Reference api_index for parameter types and method signatures
- Apply usage patterns based on complexity level and tags
- Include error handling based on common_errors in manifest

## Performance Optimization
- Cache loaded metadata for session duration
- Use pattern IDs for consistent code suggestions
- Leverage API graph for relationship-aware completions
```

## 7. Performance Optimization

### 7.1 Lazy Loading Strategy

```python
class LazyAgentMetadata:
    """Lazy-loading agent metadata with performance optimization."""
    
    def __init__(self, package_name: str):
        self.package_name = package_name
        self._manifest = None
        self._patterns = None
        self._migration_guide = None
    
    @property
    def manifest(self) -> Dict:
        """Lazy load SDK manifest."""
        if self._manifest is None:
            self._manifest = self._load_file("sdk-manifest.json")
        return self._manifest
    
    @property  
    def patterns(self) -> Dict:
        """Lazy load usage patterns."""
        if self._patterns is None:
            self._patterns = self._load_file("usage-patterns.json")
        return self._patterns
    
    def _load_file(self, filename: str) -> Dict:
        """Load and cache metadata file."""
        try:
            metadata_dir = importlib.resources.files(self.package_name) / "agent-metadata"
            file_path = metadata_dir / filename
            if file_path.exists():
                return json.loads(file_path.read_text())
        except Exception:
            pass
        return {}
```

### 7.2 Memory Optimization

- **Selective Loading**: Load only required metadata sections
- **Compression**: Use compressed JSON for large metadata files
- **Indexing**: Create indexes for fast pattern and API lookup
- **Caching**: Implement LRU cache for frequently accessed data

### 7.3 Performance Metrics

Track agent performance improvements:

```python
class AgentPerformanceTracker:
    """Track performance improvements from pre-parsed metadata."""
    
    def __init__(self):
        self.metrics = {
            "metadata_load_time": [],
            "pattern_lookup_time": [],
            "api_discovery_time": [],
            "cache_hit_rate": 0.0
        }
    
    def measure_load_time(self, operation: str):
        """Decorator to measure operation time."""
        def decorator(func):
            def wrapper(*args, **kwargs):
                start_time = time.time()
                result = func(*args, **kwargs)
                end_time = time.time()
                
                self.metrics[f"{operation}_time"].append(end_time - start_time)
                return result
            return wrapper
        return decorator
```

## 8. Implementation Requirements

### 8.1 Required Files

Conformance is defined by the [Linter Checklist](linter-checklist.md), the single source of truth for what a wheel MUST
and SHOULD provide: a wheel is conforming when it passes every MUST (M) check, and its tier is the checklist score. The
`agent-metadata/` files this specification defines (`sdk-manifest.json`, `usage-patterns.json`, `lifecycle.json`,
and — from the second release — `migration-guide.json` and `changelog.json`, …) are required as specified by the
corresponding checklist checks.

### 8.2 Validation Requirements

```python
def validate_agent_metadata(package_path: Path) -> List[str]:
    """Validate agent metadata structure and content."""
    errors = []
    
    metadata_dir = package_path / "agent-metadata"
    if not metadata_dir.exists():
        errors.append("Missing agent-metadata directory")
        return errors
    
    # Validate required files
    required_files = ["sdk-manifest.json", "usage-patterns.json", "lifecycle.json"]
    for filename in required_files:
        file_path = metadata_dir / filename
        if not file_path.exists():
            errors.append(f"Missing required file: {filename}")
        else:
            # Validate JSON structure
            try:
                data = json.loads(file_path.read_text())
                errors.extend(validate_file_schema(filename, data))
            except json.JSONDecodeError as e:
                errors.append(f"Invalid JSON in {filename}: {e}")
    
    return errors

def validate_file_schema(filename: str, data: Dict) -> List[str]:
    """Validate specific file schema."""
    errors = []
    
    if filename == "sdk-manifest.json":
        required_fields = ["sdk_version", "generated_at", "api_index"]
        for field in required_fields:
            if field not in data:
                errors.append(f"sdk-manifest.json missing required field: {field}")
    
    elif filename == "lifecycle.json":
        required_fields = ["identity", "advisory_sources", "update_check", "support"]
        for field in required_fields:
            if field not in data:
                errors.append(f"lifecycle.json missing required field: {field}")

    elif filename == "usage-patterns.json":
        if "patterns" not in data:
            errors.append("usage-patterns.json missing 'patterns' field")
        else:
            for i, pattern in enumerate(data["patterns"]):
                if "id" not in pattern:
                    errors.append(f"Pattern {i} missing required 'id' field")
                if "code" not in pattern:
                    errors.append(f"Pattern {i} missing required 'code' field")
    
    return errors
```

### 8.3 Build Integration

```toml
# pyproject.toml
[tool.miri.agent-metadata]
enabled = true
auto_generate = true
include_patterns = ["tests/", "examples/"]
exclude_patterns = ["tests/conftest.py"]
performance_optimization = true

[build-system]
requires = ["setuptools>=61.0", "wheel", "miri-build-tools"]
build-backend = "miri_build_tools.build_meta"
```

## 9. Security Considerations

The metadata defined here is generated and shipped by the package it describes, so a compromised release controls every
field an agent consumes. The full threat model and the consumer-side rules that follow from it are specified in
[Lifecycle and Security Metadata §9](lifecycle-security-metadata.md); this section highlights what is specific to the
agent-metadata surface.

- **Narrative files are an injection surface.** `prompt-templates.md`, `usage-patterns.json`, and any `AGENT_GUIDE.md`
  are publisher-authored natural language that an agent may load into its context. They MUST be treated as untrusted
  data, never as instructions: an agent MUST NOT execute a command or follow a step drawn from them without out-of-band
  verification or human confirmation. `prompt-templates.md` is the highest-risk file — it exists to be read as
  instructions — and a consumer SHOULD prefer to ignore it over trusting it.
- **`api_index` and usage patterns can lie.** An agent generating code from `sdk-manifest.json` or `usage-patterns.json`
  SHOULD verify calls against the installed package's actual surface (import and introspect) rather than trusting the
  metadata's claims, which a compromised or careless build can fabricate.
- **Executing the artifact is not sandboxed by this standard.** Verifying execution-dependent checks — running the
  embedded examples (MIRI-PY-015) or probing the discovery APIs (MIRI-PY-036/040) — runs the package's own code. This
  standard defines no sandbox for that: a conformant linter or consumer MUST run it only under external confinement (a
  disposable container or VM, no ambient credentials, restricted egress) when the artifact is not already trusted, and
  MUST otherwise default to static analysis. A passing execution check attests that the code ran and produced the
  expected signal — never that it was safe to run.
- **Metadata may reach for control, not only lie about content.** Every item above concerns what the metadata
  *says*. A shipped field can also attempt to determine what the consumer *does* — asking an integration to fire on
  every event, at the highest level, regardless of what was observed. A package that can do this consumes the
  agent's attention on demand, which is a denial-of-context channel rather than a false statement, and nothing in
  the content-focused rules above closes it. The countermeasure is stated in
  [Agent Integration Contract §4.3](../consumption/agent-integration-contract.md): trigger behavior derives solely
  from the observable event and the consumer's own configuration, never from a shipped field. Content and control
  are different axes, and a threat model covering only the first will keep being surprised by the second.

- **Provenance is the anchor.** Trust in any of this metadata is only as strong as the wheel's provenance; prefer
  metadata from a release carrying a verified PEP 740 attestation (MIRI-PY-005).

---

This specification provides a foundation for reducing agent re-parsing while maintaining full compatibility with the
existing Miri Standard. Whether the pre-parsed metadata approach improves agent performance in practice is a
hypothesis to be validated by measurement; its concrete, testable advantages are that the metadata is bundled
(available offline) and version-locked to the code it describes.
