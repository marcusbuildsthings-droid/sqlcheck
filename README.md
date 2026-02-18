# sqlcheck-cli

SQL validator, formatter, and analyzer CLI. Check syntax, format queries, analyze performance issues, and lint for common anti-patterns.

## Installation

```bash
pip install sqlcheck-cli
```

## Commands

```bash
# Validate SQL syntax
sqlcheck validate query.sql

# Format SQL
sqlcheck format query.sql

# Analyze query (tables, columns, joins, complexity)
sqlcheck analyze query.sql

# Lint for anti-patterns
sqlcheck lint query.sql

# Explain query structure
sqlcheck explain query.sql

# Check multiple files
sqlcheck validate *.sql --json
```

## Features

- **Syntax validation** - Check SQL for errors
- **Pretty formatting** - Standardize SQL style
- **Query analysis** - Tables, columns, joins, complexity metrics
- **Linting** - Detect anti-patterns (SELECT *, missing indexes hints, etc.)
- **JSON output** - Machine-readable results (`--json`)
- **Stdin support** - Pipe SQL directly
- **Multi-file** - Process multiple files at once

## For AI Agents

See [SKILL.md](./SKILL.md) for structured documentation designed for AI agent consumption.

## Examples

```bash
# Validate from file
sqlcheck validate query.sql

# Format and output
sqlcheck format messy.sql -o clean.sql

# Analyze with JSON output
sqlcheck analyze query.sql --json

# Lint all SQL files in directory
sqlcheck lint *.sql --json
```

## License

MIT
