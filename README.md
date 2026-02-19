# sqlcheck-cli

SQL query validator, formatter, and analyzer CLI. Validate syntax, check for security issues, format queries, and analyze SQL structure from the command line.

## Installation

```bash
pip install sqlcheck-cli
```

## Quick Start

```bash
# Validate a query
sqlcheck validate "SELECT * FROM users WHERE id = 1"

# Format messy SQL
sqlcheck format "select*from users where id=1"

# Analyze query structure
sqlcheck analyze "SELECT COUNT(*) FROM orders GROUP BY status"

# Get plain English explanation
sqlcheck explain "UPDATE users SET active = 0 WHERE last_login < '2023-01-01'"
```

## Features

### 🔍 **Query Validation**
- Syntax error detection
- SQL injection pattern detection
- Dangerous operation warnings
- Missing WHERE clause detection
- Quote balance checking
- Parentheses balance checking

### 🎨 **Code Formatting**
- Consistent keyword casing
- Proper indentation
- Line length management
- Comment handling
- Comma positioning

### 📊 **Query Analysis**
- Query type detection
- Keyword extraction
- Complexity assessment
- Structure breakdown
- Statistics reporting

### 🛡️ **Security Checks**
- SQL injection pattern detection
- Dangerous operation warnings
- Unfiltered UPDATE/DELETE detection
- Comment-based attack patterns

### 🤖 **AI Agent Friendly**
- JSON output on all commands
- Consistent CLI patterns
- Predictable exit codes
- Structured error reporting
- Comprehensive SKILL.md

## Commands

### validate
Validate SQL query syntax and check for issues.

```bash
sqlcheck validate "SELECT * FROM users"
sqlcheck validate -f query.sql
echo "SELECT 1" | sqlcheck validate
sqlcheck validate "SELECT * FROM users" --json
```

**Checks performed:**
- Syntax errors (unclosed quotes, unmatched parentheses)
- Security risks (SQL injection patterns, dangerous operations)
- Style issues (SELECT *, inconsistent casing, long lines)
- Missing WHERE clauses in UPDATE/DELETE

**Exit codes:**
- `0`: Valid SQL
- `1`: Validation errors found

### format
Format SQL query with consistent style.

```bash
sqlcheck format "select * from users where id=1"
sqlcheck format -f messy.sql -o clean.sql
echo "SELECT*FROM users" | sqlcheck format

# Formatting options
sqlcheck format "select * from users" --keyword-case upper --indent-width 4
sqlcheck format query.sql --strip-comments --comma-first
```

**Options:**
- `--indent-width`: Spaces for indentation (default: 2)
- `--keyword-case`: upper/lower/capitalize (default: upper)  
- `--identifier-case`: upper/lower/capitalize (default: lower)
- `--strip-comments`: Remove comments from output
- `--comma-first`: Put commas at line beginnings

### analyze
Analyze SQL query structure and extract information.

```bash
sqlcheck analyze "SELECT name, age FROM users WHERE active = 1"
sqlcheck analyze -f complex.sql --json
```

**Returns:**
- Query type (SELECT, INSERT, UPDATE, etc.)
- Keywords used
- Complexity assessment (simple/moderate/complex)
- Token and character statistics

### explain
Explain SQL query structure in plain English.

```bash
sqlcheck explain "SELECT COUNT(*) FROM orders WHERE status = 'pending'"
sqlcheck explain -f report.sql
```

**Explains:**
- Query purpose and operation
- Clauses used (WHERE, ORDER BY, GROUP BY, etc.)
- JOIN operations
- Filtering and sorting

### keywords
List SQL keywords and reserved words.

```bash
sqlcheck keywords
sqlcheck keywords --json
```

## Input Methods

All commands support multiple input methods:

```bash
# Direct argument
sqlcheck validate "SELECT 1"

# From file
sqlcheck validate -f query.sql

# From stdin (pipe)
echo "SELECT 1" | sqlcheck validate
cat query.sql | sqlcheck format
```

## Output Formats

### Human-readable (default)
```
✅ SQL is valid
📊 Statistics: 1 lines, 8 characters

💡 Info (1):
  Line 1: SELECT * can be inefficient and fragile
```

### JSON (--json flag)
```json
{
  "valid": true,
  "errors": [],
  "warnings": [],
  "info": [
    {
      "type": "select_star",
      "message": "SELECT * can be inefficient and fragile",
      "line": 1,
      "column": 1
    }
  ],
  "statistics": {
    "lines": 1,
    "characters": 14,
    "error_count": 0,
    "warning_count": 0,
    "info_count": 1
  }
}
```

## Security Checks

### Dangerous Operations
Warns about potentially destructive operations:
- `DROP` (tables, databases)
- `DELETE` (data removal)
- `TRUNCATE` (table clearing)
- `ALTER` (schema changes)
- `GRANT`/`REVOKE` (permission changes)

### SQL Injection Patterns
Detects common injection patterns:
- `'; DROP TABLE` attacks
- `' OR 1=1` conditions
- `' UNION` injections
- Comment-based bypasses (`--`, `/* */`)
- Command execution functions (`xp_cmdshell`)

### Missing WHERE Clauses
Warns about UPDATE/DELETE without WHERE clauses that would affect all rows.

## Use Cases

### Development Workflow
```bash
# Validate before executing
sqlcheck validate -f migration.sql && mysql < migration.sql

# Format code before commit
sqlcheck format -f queries.sql -o queries.sql
```

### CI/CD Integration
```bash
#!/bin/bash
# Validate all SQL files
for file in sql/*.sql; do
    if ! sqlcheck validate -f "$file"; then
        echo "❌ $file failed validation"
        exit 1
    fi
done
echo "✅ All SQL files are valid"
```

### Code Review
```bash
# Check for dangerous operations
sqlcheck validate -f production.sql --json | jq '.warnings[] | select(.type == "dangerous_operation")'

# Analyze query complexity
sqlcheck analyze -f complex-report.sql --json | jq '.complexity'
```

### Learning SQL
```bash
# Understand what a query does
sqlcheck explain "SELECT u.name, COUNT(o.id) FROM users u LEFT JOIN orders o ON u.id = o.user_id GROUP BY u.id"

# Learn SQL keywords
sqlcheck keywords | grep -i join
```

## Exit Codes

- `0`: Success (valid SQL, operation completed)
- `1`: Validation errors, parse errors, or invalid input

## Dependencies

- **click** (>=8.0.0): CLI framework
- **sqlparse** (>=0.4.0): SQL parsing and formatting

No external databases or network connections required.

## For AI Agents

This tool is designed with AI agents in mind:

- **Consistent JSON output** on all commands with `--json` flag
- **Predictable CLI patterns** and argument handling
- **Structured error messages** with line/column information
- **Exit codes** for automation and scripting
- **Comprehensive SKILL.md** with command reference and schemas

See `SKILL.md` for detailed AI agent integration guide.

## Examples

### Basic Validation
```bash
$ sqlcheck validate "SELECT * FROM users WHERE id = ?"
✅ SQL is valid
📊 Statistics: 1 lines, 32 characters

⚠️  Warnings (1):
  Line 1: SELECT * can be inefficient and fragile
```

### Security Check
```bash
$ sqlcheck validate "DELETE FROM users; DROP TABLE sessions;"
❌ SQL has errors
📊 Statistics: 1 lines, 38 characters

⚠️  Warnings (2):
  Line 1: Potentially dangerous operation: DELETE
  Line 1: Potentially dangerous operation: DROP
```

### Query Formatting
```bash
$ sqlcheck format "select u.name,count(*)from users u join orders o on u.id=o.user_id group by u.id"

SELECT u.name,
       count(*)
FROM users u
JOIN orders o ON u.id = o.user_id
GROUP BY u.id
```

### Complex Analysis
```bash
$ sqlcheck analyze "WITH RECURSIVE category_tree AS (...) SELECT * FROM category_tree" --json
{
  "query_type": "WITH",
  "keywords": ["AS", "FROM", "RECURSIVE", "SELECT", "WITH"],
  "complexity": "complex",
  "statistics": {
    "tokens": 89,
    "statements": 1,
    "lines": 5,
    "characters": 234
  }
}
```

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions welcome! Please read the contributing guidelines and submit pull requests to the GitHub repository.

## Changelog

### v0.1.0 (2026-02-18)
- Initial release
- SQL validation with syntax and security checks
- Query formatting with customizable options
- Structure analysis and plain English explanations
- JSON output support for automation
- Comprehensive CLI with stdin/file input support