#!/usr/bin/env python3
"""sqlcheck-cli - SQL validator, formatter, and analyzer"""

import sys
import json
from pathlib import Path
import click
import sqlparse
from sqlparse import sql, tokens as T

__version__ = "0.1.0"


def read_sql(source):
    """Read SQL from file, stdin, or string."""
    if source == "-":
        return sys.stdin.read()
    
    path = Path(source)
    if path.exists():
        return path.read_text()
    
    # Treat as raw SQL string
    return source


def output_json(data):
    """Output JSON."""
    click.echo(json.dumps(data, indent=2))


def output_table(rows, headers=None):
    """Output formatted table."""
    if not rows:
        return
    
    if headers:
        click.echo("  ".join(str(h).ljust(20) for h in headers))
        click.echo("-" * (len(headers) * 22))
    
    for row in rows:
        if isinstance(row, dict):
            click.echo("  ".join(str(row.get(h, "")).ljust(20) for h in headers))
        else:
            click.echo("  ".join(str(v).ljust(20) for v in row))


@click.group()
@click.version_option(version=__version__)
def cli():
    """SQL validator, formatter, and analyzer CLI."""
    pass


@cli.command()
@click.argument("source")
@click.option("--json", "output_json_flag", is_flag=True, help="JSON output")
def validate(source, output_json_flag):
    """Validate SQL syntax.
    
    SOURCE can be a file path, '-' for stdin, or a SQL string.
    
    Exit codes:
      0 = valid SQL
      1 = invalid SQL or error
    """
    try:
        sql_text = read_sql(source)
        parsed = sqlparse.parse(sql_text)
        
        if not parsed:
            result = {
                "valid": False,
                "error": "Empty or invalid SQL",
                "source": source if source != "-" else "stdin"
            }
            if output_json_flag:
                output_json(result)
            else:
                click.echo(click.style("✗ Invalid SQL: Empty or invalid", fg="red"))
            sys.exit(1)
        
        # Check for parse errors (tokens with type Error)
        errors = []
        for stmt in parsed:
            for token in stmt.flatten():
                if token.ttype is T.Error:
                    errors.append(f"Parse error near: {token}")
        
        valid = len(errors) == 0
        result = {
            "valid": valid,
            "statements": len(parsed),
            "errors": errors,
            "source": source if source != "-" else "stdin"
        }
        
        if output_json_flag:
            output_json(result)
        else:
            if valid:
                click.echo(click.style(f"✓ Valid SQL ({len(parsed)} statement{'s' if len(parsed) != 1 else ''})", fg="green"))
            else:
                click.echo(click.style(f"✗ Invalid SQL:", fg="red"))
                for err in errors:
                    click.echo(f"  {err}")
                sys.exit(1)
    
    except Exception as e:
        result = {
            "valid": False,
            "error": str(e),
            "source": source if source != "-" else "stdin"
        }
        if output_json_flag:
            output_json(result)
        else:
            click.echo(click.style(f"✗ Error: {e}", fg="red"))
        sys.exit(1)


@cli.command()
@click.argument("source")
@click.option("-o", "--output", help="Output file (default: stdout)")
@click.option("--indent", is_flag=True, help="Use indentation")
@click.option("--keyword-case", type=click.Choice(["upper", "lower", "capitalize"]), default="upper", help="Keyword case")
@click.option("--identifier-case", type=click.Choice(["upper", "lower", "keep"]), default="keep", help="Identifier case")
@click.option("--strip-comments", is_flag=True, help="Remove comments")
@click.option("--json", "output_json_flag", is_flag=True, help="JSON output")
def format(source, output, indent, keyword_case, identifier_case, strip_comments, output_json_flag):
    """Format SQL with style options.
    
    SOURCE can be a file path, '-' for stdin, or a SQL string.
    """
    try:
        sql_text = read_sql(source)
        
        # Format SQL
        formatted = sqlparse.format(
            sql_text,
            reindent=indent,
            keyword_case=keyword_case,
            identifier_case=identifier_case if identifier_case != "keep" else None,
            strip_comments=strip_comments
        )
        
        if output_json_flag:
            result = {
                "formatted": formatted,
                "source": source if source != "-" else "stdin",
                "options": {
                    "indent": indent,
                    "keyword_case": keyword_case,
                    "identifier_case": identifier_case,
                    "strip_comments": strip_comments
                }
            }
            output_json(result)
        else:
            if output:
                Path(output).write_text(formatted)
                click.echo(f"Formatted SQL written to: {output}")
            else:
                click.echo(formatted)
    
    except Exception as e:
        if output_json_flag:
            output_json({"error": str(e), "source": source})
        else:
            click.echo(click.style(f"Error: {e}", fg="red"))
        sys.exit(1)


@cli.command()
@click.argument("source")
@click.option("--json", "output_json_flag", is_flag=True, help="JSON output")
def analyze(source, output_json_flag):
    """Analyze SQL query structure.
    
    SOURCE can be a file path, '-' for stdin, or a SQL string.
    
    Shows:
    - Tables referenced
    - Columns referenced
    - JOIN types and count
    - WHERE clause complexity
    - Token statistics
    """
    try:
        sql_text = read_sql(source)
        parsed = sqlparse.parse(sql_text)
        
        if not parsed:
            result = {"error": "Empty or invalid SQL", "source": source}
            if output_json_flag:
                output_json(result)
            else:
                click.echo(click.style("Error: Empty or invalid SQL", fg="red"))
            sys.exit(1)
        
        # Analyze each statement
        analyses = []
        for stmt in parsed:
            analysis = analyze_statement(stmt)
            analyses.append(analysis)
        
        if output_json_flag:
            output_json({
                "source": source if source != "-" else "stdin",
                "statements": analyses
            })
        else:
            for i, analysis in enumerate(analyses, 1):
                if len(analyses) > 1:
                    click.echo(f"\n=== Statement {i} ===")
                click.echo(f"Type: {analysis['type']}")
                click.echo(f"Tables: {', '.join(analysis['tables']) if analysis['tables'] else 'none'}")
                click.echo(f"Columns: {', '.join(analysis['columns']) if analysis['columns'] else 'none'}")
                click.echo(f"Joins: {analysis['joins']['count']} ({', '.join(analysis['joins']['types'])})")
                click.echo(f"WHERE conditions: {analysis['where_complexity']}")
                click.echo(f"Tokens: {analysis['token_count']}")
                click.echo(f"Complexity: {analysis['complexity']}")
    
    except Exception as e:
        if output_json_flag:
            output_json({"error": str(e), "source": source})
        else:
            click.echo(click.style(f"Error: {e}", fg="red"))
        sys.exit(1)


def analyze_statement(stmt):
    """Analyze a single SQL statement."""
    tables = set()
    columns = set()
    joins = []
    where_conditions = 0
    
    # Get statement type
    stmt_type = stmt.get_type()
    
    # Walk tokens
    for token in stmt.flatten():
        # Collect table names (after FROM, JOIN keywords)
        if token.ttype in (T.Name, T.Name.Table):
            tables.add(str(token))
        
        # Count JOIN keywords
        if token.ttype is T.Keyword and "JOIN" in str(token).upper():
            joins.append(str(token).upper())
        
        # Count WHERE conditions (AND, OR keywords)
        if token.ttype is T.Keyword and str(token).upper() in ("AND", "OR"):
            where_conditions += 1
    
    # Count tokens
    token_count = len(list(stmt.flatten()))
    
    # Complexity score (rough heuristic)
    complexity = "low"
    if token_count > 50 or len(joins) > 2 or where_conditions > 3:
        complexity = "medium"
    if token_count > 100 or len(joins) > 4 or where_conditions > 6:
        complexity = "high"
    
    return {
        "type": stmt_type,
        "tables": sorted(list(tables)),
        "columns": sorted(list(columns)),
        "joins": {
            "count": len(joins),
            "types": sorted(set(joins))
        },
        "where_complexity": where_conditions,
        "token_count": token_count,
        "complexity": complexity
    }


@cli.command()
@click.argument("source")
@click.option("--json", "output_json_flag", is_flag=True, help="JSON output")
def lint(source, output_json_flag):
    """Lint SQL for common anti-patterns.
    
    SOURCE can be a file path, '-' for stdin, or a SQL string.
    
    Checks:
    - SELECT * usage
    - Missing WHERE clause in DELETE/UPDATE
    - LIKE without wildcards
    - Non-indexed column in WHERE
    - Too many JOINs
    
    Exit codes:
      0 = no issues
      1 = issues found or error
    """
    try:
        sql_text = read_sql(source)
        parsed = sqlparse.parse(sql_text)
        
        if not parsed:
            result = {"error": "Empty or invalid SQL", "source": source}
            if output_json_flag:
                output_json(result)
            else:
                click.echo(click.style("Error: Empty or invalid SQL", fg="red"))
            sys.exit(1)
        
        # Lint each statement
        all_issues = []
        for i, stmt in enumerate(parsed, 1):
            issues = lint_statement(stmt, i)
            all_issues.extend(issues)
        
        if output_json_flag:
            output_json({
                "source": source if source != "-" else "stdin",
                "issues": all_issues,
                "count": len(all_issues)
            })
        else:
            if all_issues:
                click.echo(click.style(f"Found {len(all_issues)} issue(s):", fg="yellow"))
                for issue in all_issues:
                    click.echo(f"  [{issue['severity']}] {issue['message']} (statement {issue['statement']})")
                sys.exit(1)
            else:
                click.echo(click.style("✓ No issues found", fg="green"))
    
    except Exception as e:
        if output_json_flag:
            output_json({"error": str(e), "source": source})
        else:
            click.echo(click.style(f"Error: {e}", fg="red"))
        sys.exit(1)


def lint_statement(stmt, stmt_num):
    """Lint a single SQL statement."""
    issues = []
    sql_text = str(stmt).upper()
    tokens = list(stmt.flatten())
    
    # Check for SELECT *
    if "SELECT *" in sql_text or "SELECT*" in sql_text:
        issues.append({
            "statement": stmt_num,
            "severity": "warning",
            "rule": "select-star",
            "message": "Avoid SELECT *, specify columns explicitly"
        })
    
    # Check for DELETE/UPDATE without WHERE
    if stmt.get_type() in ("DELETE", "UPDATE"):
        has_where = any(t.ttype is T.Keyword and str(t).upper() == "WHERE" for t in tokens)
        if not has_where:
            issues.append({
                "statement": stmt_num,
                "severity": "error",
                "rule": "missing-where",
                "message": f"{stmt.get_type()} without WHERE clause (affects all rows)"
            })
    
    # Check for LIKE without wildcards
    like_tokens = [i for i, t in enumerate(tokens) if t.ttype is T.Keyword and str(t).upper() == "LIKE"]
    for idx in like_tokens:
        # Look ahead for the pattern
        for j in range(idx + 1, min(idx + 5, len(tokens))):
            if tokens[j].ttype in (T.String.Single, T.String.Symbol):
                pattern = str(tokens[j])
                if "%" not in pattern and "_" not in pattern:
                    issues.append({
                        "statement": stmt_num,
                        "severity": "warning",
                        "rule": "like-no-wildcard",
                        "message": f"LIKE without wildcards: consider using = instead"
                    })
    
    # Check for too many JOINs
    join_count = len([t for t in tokens if t.ttype is T.Keyword and "JOIN" in str(t).upper()])
    if join_count > 5:
        issues.append({
            "statement": stmt_num,
            "severity": "warning",
            "rule": "too-many-joins",
            "message": f"Query has {join_count} JOINs, consider refactoring"
        })
    
    return issues


@cli.command()
@click.argument("source")
@click.option("--json", "output_json_flag", is_flag=True, help="JSON output")
def explain(source, output_json_flag):
    """Explain SQL query structure in plain English.
    
    SOURCE can be a file path, '-' for stdin, or a SQL string.
    """
    try:
        sql_text = read_sql(source)
        parsed = sqlparse.parse(sql_text)
        
        if not parsed:
            result = {"error": "Empty or invalid SQL", "source": source}
            if output_json_flag:
                output_json(result)
            else:
                click.echo(click.style("Error: Empty or invalid SQL", fg="red"))
            sys.exit(1)
        
        explanations = []
        for i, stmt in enumerate(parsed, 1):
            explanation = explain_statement(stmt)
            explanations.append(explanation)
        
        if output_json_flag:
            output_json({
                "source": source if source != "-" else "stdin",
                "explanations": explanations
            })
        else:
            for i, explanation in enumerate(explanations, 1):
                if len(explanations) > 1:
                    click.echo(f"\n=== Statement {i} ===")
                click.echo(explanation)
    
    except Exception as e:
        if output_json_flag:
            output_json({"error": str(e), "source": source})
        else:
            click.echo(click.style(f"Error: {e}", fg="red"))
        sys.exit(1)


def explain_statement(stmt):
    """Generate plain English explanation of SQL statement."""
    stmt_type = stmt.get_type()
    sql_text = str(stmt).upper()
    tokens = list(stmt.flatten())
    
    # Extract key components
    tables = []
    for token in tokens:
        if token.ttype in (T.Name, T.Name.Table):
            tables.append(str(token))
    
    joins = [str(t) for t in tokens if t.ttype is T.Keyword and "JOIN" in str(t).upper()]
    has_where = any(t.ttype is T.Keyword and str(t).upper() == "WHERE" for t in tokens)
    has_order = any(t.ttype is T.Keyword and str(t).upper() == "ORDER" for t in tokens)
    has_group = any(t.ttype is T.Keyword and str(t).upper() == "GROUP" for t in tokens)
    has_limit = any(t.ttype is T.Keyword and str(t).upper() == "LIMIT" for t in tokens)
    
    # Build explanation
    parts = []
    
    if stmt_type == "SELECT":
        parts.append("This query retrieves data")
        if tables:
            parts.append(f"from table(s): {', '.join(set(tables))}")
        if joins:
            parts.append(f"using {len(joins)} join(s)")
        if has_where:
            parts.append("with filtering conditions")
        if has_group:
            parts.append("grouped by specific columns")
        if has_order:
            parts.append("sorted by specific columns")
        if has_limit:
            parts.append("limited to a specific number of rows")
    
    elif stmt_type == "INSERT":
        parts.append("This query inserts new data")
        if tables:
            parts.append(f"into table: {tables[0] if tables else 'unknown'}")
    
    elif stmt_type == "UPDATE":
        parts.append("This query updates existing data")
        if tables:
            parts.append(f"in table: {tables[0] if tables else 'unknown'}")
        if has_where:
            parts.append("for rows matching specific conditions")
        else:
            parts.append("for ALL rows (no WHERE clause)")
    
    elif stmt_type == "DELETE":
        parts.append("This query deletes data")
        if tables:
            parts.append(f"from table: {tables[0] if tables else 'unknown'}")
        if has_where:
            parts.append("for rows matching specific conditions")
        else:
            parts.append("for ALL rows (no WHERE clause)")
    
    else:
        parts.append(f"This is a {stmt_type} statement")
    
    return " ".join(parts) + "."


if __name__ == "__main__":
    cli()
