# sqlcheck-cli - SQL Validator & Analyzer

SQL validation, formatting, analysis, and linting CLI tool.

## Installation

```bash
pip install sqlcheck-cli
```

## Quick Reference

| Command | Purpose | JSON Output |
|---------|---------|-------------|
| `sqlcheck validate <sql>` | Check SQL syntax | ✅ |
| `sqlcheck format <sql>` | Format/prettify SQL | ✅ |
| `sqlcheck analyze <sql>` | Query structure analysis | ✅ |
| `sqlcheck lint <sql>` | Check for anti-patterns | ✅ |
| `sqlcheck explain <sql>` | Plain English explanation | ✅ |

## Common Tasks

### Validate SQL syntax
```bash
# From file
sqlcheck validate query.sql

# From stdin
cat query.sql | sqlcheck validate -

# From string
sqlcheck validate "SELECT * FROM users"

# JSON output
sqlcheck validate query.sql --json
```

**Exit codes:**
- `0` = valid SQL
- `1` = invalid SQL or error

**JSON schema:**
```json
{
  "valid": true,
  "statements": 1,
  "errors": [],
  "source": "query.sql"
}
```

### Format SQL
```bash
# Basic formatting
sqlcheck format query.sql

# With indentation
sqlcheck format query.sql --indent

# Change keyword case
sqlcheck format query.sql --keyword-case upper

# Save to file
sqlcheck format query.sql -o formatted.sql

# Strip comments
sqlcheck format query.sql --strip-comments

# JSON output
sqlcheck format query.sql --json
```

**Options:**
- `--indent` - Add indentation
- `--keyword-case` - `upper`/`lower`/`capitalize` (default: upper)
- `--identifier-case` - `upper`/`lower`/`keep` (default: keep)
- `--strip-comments` - Remove comments
- `-o FILE` - Output to file

**JSON schema:**
```json
{
  "formatted": "SELECT id, name\nFROM users\nWHERE active = 1",
  "source": "query.sql",
  "options": {
    "indent": true,
    "keyword_case": "upper",
    "identifier_case": "keep",
    "strip_comments": false
  }
}
```

### Analyze query structure
```bash
# Analyze SQL
sqlcheck analyze query.sql

# JSON output
sqlcheck analyze query.sql --json
```

**Reports:**
- Statement type (SELECT, INSERT, UPDATE, DELETE)
- Tables referenced
- Columns referenced
- JOIN count and types
- WHERE clause complexity
- Token count
- Complexity rating (low/medium/high)

**JSON schema:**
```json
{
  "source": "query.sql",
  "statements": [
    {
      "type": "SELECT",
      "tables": ["users", "orders"],
      "columns": ["id", "name", "total"],
      "joins": {
        "count": 1,
        "types": ["JOIN"]
      },
      "where_complexity": 2,
      "token_count": 45,
      "complexity": "medium"
    }
  ]
}
```

### Lint for anti-patterns
```bash
# Lint SQL
sqlcheck lint query.sql

# JSON output
sqlcheck lint query.sql --json
```

**Checks:**
- `select-star` - Avoid SELECT *
- `missing-where` - DELETE/UPDATE without WHERE
- `like-no-wildcard` - LIKE without % or _
- `too-many-joins` - More than 5 JOINs

**Exit codes:**
- `0` = no issues found
- `1` = issues found or error

**JSON schema:**
```json
{
  "source": "query.sql",
  "issues": [
    {
      "statement": 1,
      "severity": "warning",
      "rule": "select-star",
      "message": "Avoid SELECT *, specify columns explicitly"
    }
  ],
  "count": 1
}
```

### Explain query in plain English
```bash
# Explain SQL
sqlcheck explain query.sql

# JSON output
sqlcheck explain query.sql --json
```

**JSON schema:**
```json
{
  "source": "query.sql",
  "explanations": [
    "This query retrieves data from table(s): users, orders using 1 join(s) with filtering conditions sorted by specific columns."
  ]
}
```

## Input Methods

All commands accept input from:
1. **File path:** `sqlcheck validate query.sql`
2. **Stdin:** `cat query.sql | sqlcheck validate -`
3. **Raw string:** `sqlcheck validate "SELECT * FROM users"`

## Multi-file Processing

Process multiple files with shell globbing:
```bash
# Validate all SQL files
sqlcheck validate *.sql --json

# Lint all files
sqlcheck lint **/*.sql --json
```

## JSON Output

All commands support `--json` flag for machine-readable output with consistent schemas.

## Exit Codes

- `0` - Success (or no issues for lint)
- `1` - Error or issues found

## Dependencies

- `click` - CLI framework
- `sqlparse` - SQL parsing and formatting

## Error Handling

All errors output to stderr with structured error messages:
- File not found
- Invalid SQL syntax
- Parse errors
- Permission errors

JSON output always includes `"error"` field on failure.

## Integration Examples

### CI/CD validation
```bash
# Validate all migrations
sqlcheck validate migrations/*.sql --json || exit 1
```

### Pre-commit hook
```bash
#!/bin/bash
for file in $(git diff --cached --name-only --diff-filter=ACM | grep '\.sql$'); do
    sqlcheck lint "$file" || exit 1
done
```

### Pipeline with jq
```bash
# Get complexity of all queries
sqlcheck analyze *.sql --json | jq '.statements[].complexity'
```

## Limitations

- Does not validate database-specific syntax beyond standard SQL
- Table/column name extraction is heuristic-based
- No schema validation (doesn't check if tables/columns exist)
- Linting rules are basic common patterns

## Performance

- Fast: uses `sqlparse` (pure Python, no external DB connection)
- Handles large SQL files efficiently
- No network dependencies

## Use Cases

- SQL syntax validation in CI/CD
- Code review automation
- Query analysis and optimization
- Educational tool for SQL learning
- Pre-commit hooks for SQL files
- Bulk SQL formatting/standardization

---

**For humans:** See [README.md](./README.md)  
**CLI help:** `sqlcheck --help`, `sqlcheck <command> --help`
