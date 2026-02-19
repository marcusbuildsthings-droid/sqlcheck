# SKILL.md - sqlcheck-cli for AI Agents

SQL query validator, formatter, and analyzer CLI designed for AI agent integration.

## Installation

```bash
pip install sqlcheck-cli
```

## Command Reference

| Command | Purpose | JSON Support |
|---------|---------|-------------|
| `validate` | Validate SQL syntax and security | ✅ |
| `format` | Format SQL with consistent style | ❌ |
| `analyze` | Analyze query structure | ✅ |
| `explain` | Plain English explanation | ❌ |
| `keywords` | List SQL keywords | ✅ |

## Input Methods

All commands accept input via:
- **Direct argument:** `sqlcheck validate "SELECT 1"`
- **File:** `sqlcheck validate -f query.sql`
- **Stdin:** `echo "SELECT 1" | sqlcheck validate`

## validate - SQL Validation

Validates SQL queries for syntax errors, security issues, and style problems.

### Usage
```bash
sqlcheck validate [QUERY] [-f FILE] [--json]
```

### Options
- `-f, --file FILE`: Read query from file
- `--json`: Output results as JSON

### Exit Codes
- `0`: Valid SQL
- `1`: Validation errors found

### JSON Schema (--json)
```json
{
  "valid": boolean,
  "errors": [
    {
      "type": string,
      "message": string,
      "line": number,
      "column": number
    }
  ],
  "warnings": [
    {
      "type": string,
      "message": string,
      "line": number,
      "column": number,
      "keyword"?: string,
      "pattern"?: string
    }
  ],
  "info": [
    {
      "type": string,
      "message": string,
      "line": number,
      "column": number
    }
  ],
  "statistics": {
    "lines": number,
    "characters": number,
    "error_count": number,
    "warning_count": number,
    "info_count": number
  }
}
```

### Error Types
- `empty`: Empty query
- `parse_error`: SQL parsing failed
- `unclosed_quote`: Unclosed quote in query
- `unmatched_parentheses`: Unmatched parentheses

### Warning Types
- `dangerous_operation`: Potentially dangerous operation (DROP, DELETE, etc.)
- `injection_risk`: Potential SQL injection pattern
- `missing_where`: UPDATE/DELETE without WHERE clause
- `select_star`: SELECT * usage

### Info Types
- `inconsistent_case`: Inconsistent keyword casing
- `long_line`: Line exceeds 120 characters

### Examples

**Basic validation:**
```bash
sqlcheck validate "SELECT * FROM users WHERE id = 1" --json
```

**File validation:**
```bash
sqlcheck validate -f migration.sql --json
```

**Stdin validation:**
```bash
echo "SELECT COUNT(*) FROM orders" | sqlcheck validate --json
```

## format - SQL Formatting

Formats SQL queries with consistent style and indentation.

### Usage
```bash
sqlcheck format [QUERY] [-f FILE] [OPTIONS] [-o OUTPUT]
```

### Options
- `-f, --file FILE`: Read query from file
- `--indent-width NUMBER`: Indentation width (default: 2)
- `--keyword-case CASE`: upper/lower/capitalize (default: upper)
- `--identifier-case CASE`: upper/lower/capitalize (default: lower)
- `--strip-comments`: Remove comments
- `--comma-first`: Put commas at line beginnings
- `-o, --output FILE`: Write to file

### Examples

**Basic formatting:**
```bash
sqlcheck format "select*from users where id=1"
# Output: SELECT *\nFROM users\nWHERE id = 1
```

**Custom options:**
```bash
sqlcheck format "SELECT * FROM users" --keyword-case lower --indent-width 4
```

**File formatting:**
```bash
sqlcheck format -f messy.sql -o clean.sql
```

## analyze - Query Analysis

Analyzes SQL query structure and extracts metadata.

### Usage
```bash
sqlcheck analyze [QUERY] [-f FILE] [--json]
```

### JSON Schema (--json)
```json
{
  "query_type": string,
  "tables": string[],
  "keywords": string[],
  "complexity": "simple" | "moderate" | "complex",
  "statistics": {
    "tokens": number,
    "statements": number,
    "lines": number,
    "characters": number
  }
}
```

### Complexity Levels
- **simple**: ≤5 keywords
- **moderate**: 6-10 keywords
- **complex**: >10 keywords

### Examples

**Analyze structure:**
```bash
sqlcheck analyze "SELECT u.name, COUNT(o.id) FROM users u LEFT JOIN orders o ON u.id = o.user_id GROUP BY u.id" --json
```

**File analysis:**
```bash
sqlcheck analyze -f complex-report.sql --json
```

## explain - Plain English Explanation

Provides human-readable explanation of SQL queries.

### Usage
```bash
sqlcheck explain [QUERY] [-f FILE]
```

### Output
Plain text explanation of query purpose and structure.

### Examples

**Explain query:**
```bash
sqlcheck explain "SELECT COUNT(*) FROM orders WHERE status = 'pending'"
# Output: This is a SELECT query that retrieves data from database table(s).
#         • Includes filtering conditions (WHERE clause)
```

## keywords - SQL Keywords Reference

Lists SQL keywords and reserved words.

### Usage
```bash
sqlcheck keywords [--json]
```

### JSON Schema (--json)
```json
{
  "reserved_words": string[],
  "dangerous_keywords": string[],
  "total_count": number
}
```

### Examples

**List keywords:**
```bash
sqlcheck keywords --json | jq '.dangerous_keywords'
```

## Common Patterns

### Validation Pipeline
```bash
# Validate all SQL files
for file in sql/*.sql; do
    if ! sqlcheck validate -f "$file" --json > /dev/null; then
        echo "❌ $file failed validation"
        exit 1
    fi
done
```

### Format Before Save
```bash
# Format and save
sqlcheck format -f query.sql -o query.sql
```

### Security Audit
```bash
# Check for dangerous operations
sqlcheck validate -f production.sql --json | jq '.warnings[] | select(.type == "dangerous_operation")'
```

### Complexity Analysis
```bash
# Find complex queries
find . -name "*.sql" -exec sqlcheck analyze -f {} --json \; | jq 'select(.complexity == "complex")'
```

## Error Handling

### Command Failures
- Commands exit with code `1` on validation errors or invalid input
- JSON output always provided when requested, even on errors
- Error messages written to stderr for logging

### Integration Tips
- Always use `--json` for programmatic usage
- Check exit codes for success/failure detection
- Parse JSON output for structured error information
- Handle both syntax errors and security warnings

### Example Error Handling
```python
import subprocess
import json

def validate_sql(query):
    try:
        result = subprocess.run([
            'sqlcheck', 'validate', query, '--json'
        ], capture_output=True, text=True)
        
        data = json.loads(result.stdout)
        
        if result.returncode != 0:
            print(f"Validation failed: {len(data['errors'])} errors")
            for error in data['errors']:
                print(f"  Line {error['line']}: {error['message']}")
        
        return data['valid']
    
    except json.JSONDecodeError:
        print("Failed to parse sqlcheck output")
        return False
```

## Performance Notes

- **File processing**: Suitable for files up to ~10MB
- **Memory usage**: Minimal, processes queries in memory
- **Speed**: Fast parsing via sqlparse library
- **No network**: All validation happens locally

## Prerequisites

- Python 3.8+
- No database connections required
- Works with any SQL dialect (parsing only)

## Best Practices

1. **Always validate** before executing SQL in production
2. **Use JSON output** for programmatic integration
3. **Check exit codes** for automation pipelines
4. **Format consistently** for code maintenance
5. **Security scan** all user-generated SQL

## Limitations

- **Dialect-specific**: Some validation may miss dialect-specific syntax
- **False positives**: Security warnings may flag legitimate patterns
- **Limited context**: Cannot validate table/column existence
- **Parsing only**: No actual SQL execution or database connection