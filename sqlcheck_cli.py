#!/usr/bin/env python3
"""
SQL Query Validator, Formatter, and Analyzer CLI
Validate, format, analyze, and check SQL queries from the command line.
"""

import re
import json
import sys
from typing import List, Dict, Any, Set, Optional, Tuple
import click
import sqlparse
from sqlparse import sql, tokens
from sqlparse.engine import FilterStack


class SQLAnalyzer:
    """SQL query analyzer and validator."""
    
    # Common SQL keywords and functions
    RESERVED_WORDS = {
        'SELECT', 'FROM', 'WHERE', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP', 
        'ALTER', 'TABLE', 'INDEX', 'VIEW', 'DATABASE', 'SCHEMA', 'FUNCTION', 'PROCEDURE',
        'TRIGGER', 'UNION', 'JOIN', 'INNER', 'OUTER', 'LEFT', 'RIGHT', 'FULL',
        'ON', 'AS', 'IN', 'EXISTS', 'BETWEEN', 'LIKE', 'NULL', 'NOT', 'AND', 'OR',
        'ORDER', 'GROUP', 'HAVING', 'LIMIT', 'OFFSET', 'DISTINCT', 'ALL', 'ANY',
        'CASE', 'WHEN', 'THEN', 'ELSE', 'END', 'IF', 'WHILE', 'FOR', 'LOOP',
        'BEGIN', 'COMMIT', 'ROLLBACK', 'TRANSACTION', 'GRANT', 'REVOKE', 'EXECUTE'
    }
    
    # Potentially dangerous operations
    DANGEROUS_KEYWORDS = {
        'DROP', 'DELETE', 'TRUNCATE', 'ALTER', 'CREATE', 'GRANT', 'REVOKE', 
        'EXECUTE', 'SHUTDOWN', 'KILL'
    }
    
    # SQL injection patterns
    INJECTION_PATTERNS = [
        r"('\s*;\s*\w+)", # '; DROP
        r"(\'\s*OR\s+\w+\s*=\s*\w+)", # ' OR 1=1  
        r"(\'\s*UNION\s+)", # ' UNION
        r"(--\s*$)", # Comment at end
        r"(/\*.*?\*/)", # Block comments
        r"(\bxp_cmdshell\b)", # SQL Server command execution
        r"(\bsp_executesql\b)", # SQL Server dynamic SQL
    ]
    
    def __init__(self):
        self.errors: List[Dict[str, Any]] = []
        self.warnings: List[Dict[str, Any]] = []
        self.info: List[Dict[str, Any]] = []
    
    def validate(self, query: str) -> Dict[str, Any]:
        """Validate SQL query and return analysis results."""
        self.errors.clear()
        self.warnings.clear()
        self.info.clear()
        
        if not query.strip():
            self.errors.append({
                'type': 'empty',
                'message': 'Empty query',
                'line': 1,
                'column': 1
            })
            return self._build_result(query)
        
        try:
            # Parse the query
            parsed = sqlparse.parse(query)[0]
            
            # Basic syntax validation
            self._check_syntax(query, parsed)
            
            # Security analysis
            self._check_security(query)
            
            # Style and best practices
            self._check_style(query, parsed)
            
            # Extract query information
            query_info = self._extract_info(parsed)
            
        except Exception as e:
            self.errors.append({
                'type': 'parse_error',
                'message': f'Failed to parse SQL: {str(e)}',
                'line': 1,
                'column': 1
            })
        
        return self._build_result(query)
    
    def _check_syntax(self, query: str, parsed) -> None:
        """Check for basic syntax issues."""
        lines = query.split('\n')
        
        # Check for unclosed quotes
        in_single_quote = False
        in_double_quote = False
        
        for line_num, line in enumerate(lines, 1):
            i = 0
            while i < len(line):
                char = line[i]
                
                if char == "'" and not in_double_quote:
                    in_single_quote = not in_single_quote
                elif char == '"' and not in_single_quote:
                    in_double_quote = not in_double_quote
                elif char == '\\' and (in_single_quote or in_double_quote):
                    i += 1  # Skip escaped character
                
                i += 1
        
        if in_single_quote or in_double_quote:
            self.errors.append({
                'type': 'unclosed_quote',
                'message': 'Unclosed quote in query',
                'line': len(lines),
                'column': len(lines[-1])
            })
        
        # Check for basic balance issues
        if query.count('(') != query.count(')'):
            self.errors.append({
                'type': 'unmatched_parentheses',
                'message': 'Unmatched parentheses',
                'line': 1,
                'column': 1
            })
    
    def _check_security(self, query: str) -> None:
        """Check for potential security issues."""
        query_upper = query.upper()
        
        # Check for dangerous operations
        for keyword in self.DANGEROUS_KEYWORDS:
            if keyword in query_upper:
                self.warnings.append({
                    'type': 'dangerous_operation',
                    'message': f'Potentially dangerous operation: {keyword}',
                    'keyword': keyword,
                    'line': 1,
                    'column': query_upper.find(keyword) + 1
                })
        
        # Check for SQL injection patterns
        for pattern in self.INJECTION_PATTERNS:
            matches = re.finditer(pattern, query, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                self.warnings.append({
                    'type': 'injection_risk',
                    'message': f'Potential SQL injection pattern: {match.group()}',
                    'pattern': match.group(),
                    'line': 1,  # Would need more complex logic for actual line numbers
                    'column': match.start() + 1
                })
        
        # Check for missing WHERE clause in UPDATE/DELETE
        if re.search(r'\b(UPDATE|DELETE)\b.*(?!WHERE)', query, re.IGNORECASE | re.DOTALL):
            if not re.search(r'\bWHERE\b', query, re.IGNORECASE):
                self.warnings.append({
                    'type': 'missing_where',
                    'message': 'UPDATE/DELETE without WHERE clause - affects all rows',
                    'line': 1,
                    'column': 1
                })
    
    def _check_style(self, query: str, parsed) -> None:
        """Check for style and best practice issues."""
        # Check for SELECT *
        if re.search(r'\bSELECT\s+\*\b', query, re.IGNORECASE):
            self.warnings.append({
                'type': 'select_star',
                'message': 'SELECT * can be inefficient and fragile',
                'line': 1,
                'column': 1
            })
        
        # Check for inconsistent case
        keywords = []
        for token in parsed.flatten():
            if token.ttype is tokens.Keyword:
                keywords.append(str(token).strip())
        
        if keywords:
            upper_count = sum(1 for k in keywords if k.isupper())
            lower_count = sum(1 for k in keywords if k.islower())
            
            if upper_count > 0 and lower_count > 0:
                self.info.append({
                    'type': 'inconsistent_case',
                    'message': 'Inconsistent keyword casing',
                    'upper_count': upper_count,
                    'lower_count': lower_count,
                    'line': 1,
                    'column': 1
                })
        
        # Check line length
        lines = query.split('\n')
        for line_num, line in enumerate(lines, 1):
            if len(line) > 120:
                self.info.append({
                    'type': 'long_line',
                    'message': f'Line {line_num} is {len(line)} characters (>120)',
                    'line': line_num,
                    'column': 121,
                    'length': len(line)
                })
    
    def _extract_info(self, parsed) -> Dict[str, Any]:
        """Extract information about the query."""
        info = {
            'type': 'unknown',
            'tables': [],
            'columns': [],
            'keywords': [],
            'functions': []
        }
        
        # Determine query type
        first_keyword = None
        for token in parsed.tokens:
            if token.ttype is tokens.Keyword:
                first_keyword = str(token).upper().strip()
                break
        
        if first_keyword:
            info['type'] = first_keyword.lower()
        
        # Extract tables, columns, keywords
        for token in parsed.flatten():
            if token.ttype is tokens.Keyword:
                info['keywords'].append(str(token).strip().upper())
            elif token.ttype is tokens.Name:
                name = str(token).strip()
                if name and not name.upper() in self.RESERVED_WORDS:
                    # Simple heuristic: if it follows FROM, JOIN, UPDATE, etc., it's likely a table
                    info['columns'].append(name)  # Simplified - would need more context
        
        # Remove duplicates
        info['keywords'] = list(set(info['keywords']))
        info['columns'] = list(set(info['columns']))
        info['tables'] = list(set(info['tables']))
        
        return info
    
    def _build_result(self, query: str) -> Dict[str, Any]:
        """Build the analysis result."""
        lines = len(query.split('\n'))
        chars = len(query)
        
        return {
            'valid': len(self.errors) == 0,
            'errors': self.errors,
            'warnings': self.warnings,
            'info': self.info,
            'statistics': {
                'lines': lines,
                'characters': chars,
                'error_count': len(self.errors),
                'warning_count': len(self.warnings),
                'info_count': len(self.info)
            }
        }


def format_sql(query: str, **options) -> str:
    """Format SQL query with sqlparse."""
    # Default formatting options
    format_options = {
        'reindent': True,
        'keyword_case': 'upper',
        'identifier_case': 'lower',
        'strip_comments': False,
        'indent_tabs': False,
        'indent_width': 2,
        'wrap_after': 79,
        'comma_first': False,
    }
    
    # Override with user options
    format_options.update(options)
    
    return sqlparse.format(query, **format_options)


def print_results(results: Dict[str, Any], json_output: bool = False) -> None:
    """Print validation results."""
    if json_output:
        click.echo(json.dumps(results, indent=2))
        return
    
    stats = results['statistics']
    
    if results['valid']:
        click.echo(click.style("✅ SQL is valid", fg='green', bold=True))
    else:
        click.echo(click.style("❌ SQL has errors", fg='red', bold=True))
    
    click.echo(f"📊 Statistics: {stats['lines']} lines, {stats['characters']} characters")
    
    if results['errors']:
        click.echo(click.style(f"\n❌ Errors ({len(results['errors'])}):", fg='red', bold=True))
        for error in results['errors']:
            click.echo(f"  Line {error['line']}: {error['message']}")
    
    if results['warnings']:
        click.echo(click.style(f"\n⚠️  Warnings ({len(results['warnings'])}):", fg='yellow', bold=True))
        for warning in results['warnings']:
            click.echo(f"  Line {warning['line']}: {warning['message']}")
    
    if results['info']:
        click.echo(click.style(f"\n💡 Info ({len(results['info'])}):", fg='blue', bold=True))
        for info in results['info']:
            click.echo(f"  Line {info['line']}: {info['message']}")


# CLI Commands

@click.group()
@click.version_option("0.1.0")
def cli():
    """SQL query validator, formatter, and analyzer CLI.
    
    Validate, format, analyze, and check SQL queries from the command line.
    """
    pass


@cli.command()
@click.argument('query', required=False)
@click.option('-f', '--file', type=click.File('r'), help='Read query from file')
@click.option('--json', 'json_output', is_flag=True, help='Output results as JSON')
def validate(query: Optional[str], file, json_output: bool):
    """Validate SQL query syntax and check for issues.
    
    Examples:
        sqlcheck validate "SELECT * FROM users"
        sqlcheck validate -f query.sql
        echo "SELECT 1" | sqlcheck validate
    """
    if file:
        query = file.read()
    elif not query:
        query = sys.stdin.read()
    
    if not query.strip():
        click.echo("Error: No query provided", err=True)
        sys.exit(1)
    
    analyzer = SQLAnalyzer()
    results = analyzer.validate(query)
    
    print_results(results, json_output)
    
    # Exit with error code if validation failed
    if not results['valid']:
        sys.exit(1)


@cli.command()
@click.argument('query', required=False)
@click.option('-f', '--file', type=click.File('r'), help='Read query from file')
@click.option('--indent-width', type=int, default=2, help='Indentation width (default: 2)')
@click.option('--keyword-case', type=click.Choice(['upper', 'lower', 'capitalize']), 
              default='upper', help='Keyword case (default: upper)')
@click.option('--identifier-case', type=click.Choice(['upper', 'lower', 'capitalize']), 
              default='lower', help='Identifier case (default: lower)')
@click.option('--strip-comments', is_flag=True, help='Remove comments')
@click.option('--comma-first', is_flag=True, help='Put commas at the beginning of lines')
@click.option('-o', '--output', type=click.File('w'), help='Write to file instead of stdout')
def format(query: Optional[str], file, indent_width: int, keyword_case: str, 
           identifier_case: str, strip_comments: bool, comma_first: bool, output):
    """Format SQL query with consistent style.
    
    Examples:
        sqlcheck format "select * from users where id=1"
        sqlcheck format -f messy.sql -o clean.sql
        echo "SELECT*FROM users" | sqlcheck format
    """
    if file:
        query = file.read()
    elif not query:
        query = sys.stdin.read()
    
    if not query.strip():
        click.echo("Error: No query provided", err=True)
        sys.exit(1)
    
    formatted = format_sql(
        query,
        indent_width=indent_width,
        keyword_case=keyword_case,
        identifier_case=identifier_case,
        strip_comments=strip_comments,
        comma_first=comma_first
    )
    
    if output:
        output.write(formatted)
    else:
        click.echo(formatted)


@cli.command()
@click.argument('query', required=False)
@click.option('-f', '--file', type=click.File('r'), help='Read query from file')
@click.option('--json', 'json_output', is_flag=True, help='Output analysis as JSON')
def analyze(query: Optional[str], file, json_output: bool):
    """Analyze SQL query structure and extract information.
    
    Examples:
        sqlcheck analyze "SELECT name, age FROM users WHERE active = 1"
        sqlcheck analyze -f complex.sql --json
    """
    if file:
        query = file.read()
    elif not query:
        query = sys.stdin.read()
    
    if not query.strip():
        click.echo("Error: No query provided", err=True)
        sys.exit(1)
    
    try:
        parsed = sqlparse.parse(query)[0]
        
        analysis = {
            'query_type': 'unknown',
            'tables': [],
            'keywords': [],
            'complexity': 'simple',
            'statistics': {
                'tokens': len(list(parsed.flatten())),
                'statements': len(sqlparse.parse(query)),
                'lines': len(query.split('\n')),
                'characters': len(query)
            }
        }
        
        # Extract query type
        for token in parsed.tokens:
            if token.ttype is tokens.Keyword:
                analysis['query_type'] = str(token).upper().strip()
                break
        
        # Extract keywords
        keywords = []
        for token in parsed.flatten():
            if token.ttype is tokens.Keyword:
                keywords.append(str(token).upper().strip())
        
        analysis['keywords'] = sorted(list(set(keywords)))
        
        # Determine complexity
        if len(keywords) > 10:
            analysis['complexity'] = 'complex'
        elif len(keywords) > 5:
            analysis['complexity'] = 'moderate'
        
        if json_output:
            click.echo(json.dumps(analysis, indent=2))
        else:
            click.echo(f"🔍 Query Analysis")
            click.echo(f"Type: {analysis['query_type']}")
            click.echo(f"Complexity: {analysis['complexity']}")
            click.echo(f"Keywords: {', '.join(analysis['keywords'])}")
            click.echo(f"Statistics: {analysis['statistics']['tokens']} tokens, "
                      f"{analysis['statistics']['lines']} lines, "
                      f"{analysis['statistics']['characters']} characters")
    
    except Exception as e:
        click.echo(f"Error analyzing query: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('query', required=False)
@click.option('-f', '--file', type=click.File('r'), help='Read query from file')
def explain(query: Optional[str], file):
    """Explain SQL query structure in plain English.
    
    Examples:
        sqlcheck explain "SELECT COUNT(*) FROM orders WHERE status = 'pending'"
        sqlcheck explain -f report.sql
    """
    if file:
        query = file.read()
    elif not query:
        query = sys.stdin.read()
    
    if not query.strip():
        click.echo("Error: No query provided", err=True)
        sys.exit(1)
    
    try:
        parsed = sqlparse.parse(query)[0]
        
        # Simple explanation based on query type
        query_type = None
        for token in parsed.tokens:
            if token.ttype is tokens.Keyword:
                query_type = str(token).upper().strip()
                break
        
        explanations = {
            'SELECT': "This is a SELECT query that retrieves data from database table(s).",
            'INSERT': "This is an INSERT query that adds new data to a database table.",
            'UPDATE': "This is an UPDATE query that modifies existing data in a database table.",
            'DELETE': "This is a DELETE query that removes data from a database table.",
            'CREATE': "This is a CREATE query that creates new database objects (table, index, etc.).",
            'DROP': "This is a DROP query that removes database objects.",
            'ALTER': "This is an ALTER query that modifies the structure of database objects."
        }
        
        if query_type in explanations:
            click.echo(f"📖 {explanations[query_type]}")
            
            # Add more specific details based on content
            if 'WHERE' in query.upper():
                click.echo("   • Includes filtering conditions (WHERE clause)")
            if 'ORDER BY' in query.upper():
                click.echo("   • Results will be sorted (ORDER BY clause)")
            if 'GROUP BY' in query.upper():
                click.echo("   • Data will be grouped for aggregation (GROUP BY clause)")
            if 'JOIN' in query.upper():
                click.echo("   • Combines data from multiple tables (JOIN operation)")
            if 'LIMIT' in query.upper():
                click.echo("   • Limits the number of results returned (LIMIT clause)")
        else:
            click.echo("📖 This appears to be a complex or compound SQL statement.")
            
    except Exception as e:
        click.echo(f"Error explaining query: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--json', 'json_output', is_flag=True, help='Output keywords as JSON')
def keywords(json_output: bool):
    """List SQL keywords and reserved words.
    
    Examples:
        sqlcheck keywords
        sqlcheck keywords --json
    """
    analyzer = SQLAnalyzer()
    
    keyword_data = {
        'reserved_words': sorted(list(analyzer.RESERVED_WORDS)),
        'dangerous_keywords': sorted(list(analyzer.DANGEROUS_KEYWORDS)),
        'total_count': len(analyzer.RESERVED_WORDS)
    }
    
    if json_output:
        click.echo(json.dumps(keyword_data, indent=2))
    else:
        click.echo(f"📚 SQL Keywords ({keyword_data['total_count']} total)")
        click.echo("\n🔤 Reserved Words:")
        for i, word in enumerate(keyword_data['reserved_words']):
            if i > 0 and i % 8 == 0:
                click.echo()
            click.echo(f"{word:<12}", nl=False)
        
        click.echo(f"\n\n⚠️  Dangerous Keywords ({len(keyword_data['dangerous_keywords'])}):")
        click.echo(", ".join(keyword_data['dangerous_keywords']))


if __name__ == '__main__':
    cli()