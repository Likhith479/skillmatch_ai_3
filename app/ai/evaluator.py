import io
import sys
import json
import sqlite3
import traceback
from typing import Dict, Any, List

class AssessmentEvaluator:
    """
    Evaluation and Scoring Engine for:
    1. Technical MCQs
    2. Python Coding Tests (Safe sandbox execution with test cases)
    3. SQL Query Writing (In-memory SQLite schema validation)
    """

    @classmethod
    def evaluate_mcq(cls, question, student_answer: str) -> Dict[str, Any]:
        """Grade a multiple choice question."""
        ans = (student_answer or "").strip().upper()
        correct = (question.correct_option or "").strip().upper()
        is_correct = (ans == correct)
        return {
            'is_correct': is_correct,
            'marks_awarded': question.marks if is_correct else 0,
            'explanation': question.explanation,
            'correct_option': question.correct_option,
            'output': f"Selected: {ans} | Correct: {correct}"
        }

    @classmethod
    def evaluate_python_code(cls, code_str: str, test_cases_json: str) -> Dict[str, Any]:
        """
        Safely executes user Python code against test case assertions.
        Restricts builtins for safety.
        """
        if not code_str or not code_str.strip():
            return {
                'passed': False,
                'score_percentage': 0.0,
                'output': 'Error: Code submission cannot be empty.',
                'details': []
            }

        # Check for dangerous calls
        blocked_keywords = ['import os', 'import sys', 'subprocess', 'open(', 'eval(', 'exec(', '__import__']
        for bk in blocked_keywords:
            if bk in code_str:
                return {
                    'passed': False,
                    'score_percentage': 0.0,
                    'output': f'Security Notice: Use of `{bk}` is restricted in the assessment sandbox.',
                    'details': []
                }

        test_cases = []
        if test_cases_json:
            try:
                test_cases = json.loads(test_cases_json)
            except Exception:
                test_cases = []

        # Safe execution environment
        safe_builtins = {
            'print': print, 'len': len, 'range': range, 'int': int, 'float': float,
            'str': str, 'list': list, 'dict': dict, 'set': set, 'tuple': tuple,
            'min': min, 'max': max, 'sum': sum, 'sorted': sorted, 'abs': abs,
            'enumerate': enumerate, 'zip': zip, 'bool': bool, 'map': map, 'filter': filter,
            'all': all, 'any': any, 'reversed': reversed, 'round': round, 'pow': pow,
            'True': True, 'False': False, 'None': None
        }
        exec_globals = {'__builtins__': safe_builtins}
        exec_locals = {}

        try:
            # Capture stdout
            old_stdout = sys.stdout
            redirected_output = io.StringIO()
            sys.stdout = redirected_output

            exec(code_str, exec_globals, exec_locals)

            sys.stdout = old_stdout
            printed_output = redirected_output.getvalue()
        except Exception as e:
            sys.stdout = old_stdout
            return {
                'passed': False,
                'score_percentage': 0.0,
                'output': f"Runtime Error during compilation: {str(e)}",
                'details': []
            }

        passed_tests = 0
        total_tests = len(test_cases)
        results = []

        if total_tests == 0:
            # If no formal test cases provided, check for clean execution
            return {
                'passed': True,
                'score_percentage': 100.0,
                'output': printed_output or 'Code executed without errors.',
                'details': [{'test': 'Execution Test', 'status': 'PASSED'}]
            }

        # Run test cases
        for idx, tc in enumerate(test_cases):
            func_name = tc.get('function_name', 'solution')
            inputs = tc.get('inputs', [])
            expected = tc.get('expected')

            if func_name not in exec_locals:
                results.append({
                    'test_num': idx + 1,
                    'status': 'FAILED',
                    'error': f"Target function '{func_name}' was not defined in your code."
                })
                continue

            try:
                fn = exec_locals[func_name]
                actual = fn(*inputs)
                if actual == expected:
                    passed_tests += 1
                    results.append({
                        'test_num': idx + 1,
                        'status': 'PASSED',
                        'input': str(inputs),
                        'expected': str(expected),
                        'actual': str(actual)
                    })
                else:
                    results.append({
                        'test_num': idx + 1,
                        'status': 'FAILED',
                        'input': str(inputs),
                        'expected': str(expected),
                        'actual': str(actual)
                    })
            except Exception as e:
                results.append({
                    'test_num': idx + 1,
                    'status': 'FAILED',
                    'error': f"Exception during execution: {str(e)}"
                })

        score_pct = round((passed_tests / total_tests) * 100.0, 1) if total_tests > 0 else 0.0
        return {
            'passed': score_pct >= 70.0,
            'score_percentage': score_pct,
            'output': f"Passed {passed_tests}/{total_tests} test cases ({score_pct}%).",
            'details': results
        }

    @classmethod
    def evaluate_sql_query(cls, user_query: str, test_schema_json: str, solution_query: str) -> Dict[str, Any]:
        """
        Executes student SQL query in a fresh in-memory SQLite database populated
        with the problem's sample schema and compares records against the solution query.
        """
        if not user_query or not user_query.strip():
            return {
                'passed': False,
                'score_percentage': 0.0,
                'output': 'Error: SQL Query cannot be empty.',
                'details': []
            }

        # Check for disallowed statements
        blocked = ['drop table', 'delete from', 'update ', 'alter table', 'attach', 'vacuum']
        query_lower = user_query.lower()
        for b in blocked:
            if b in query_lower:
                return {
                    'passed': False,
                    'score_percentage': 0.0,
                    'output': f"Disallowed statement: `{b}` is prohibited for SELECT challenges.",
                    'details': []
                }

        # Setup in-memory SQLite database
        conn = sqlite3.connect(":memory:")
        cursor = conn.cursor()

        try:
            # Create sample test schema and insert data
            if test_schema_json:
                schema_data = json.loads(test_schema_json)
                setup_sql = schema_data.get('setup_sql', '')
                if setup_sql:
                    cursor.executescript(setup_sql)
            else:
                # Default CSE test schema
                cursor.executescript("""
                    CREATE TABLE employees (id INT, name TEXT, department TEXT, salary INT);
                    INSERT INTO employees VALUES (1, 'Arun', 'Engineering', 85000);
                    INSERT INTO employees VALUES (2, 'Priya', 'Engineering', 92000);
                    INSERT INTO employees VALUES (3, 'Kiran', 'Marketing', 64000);
                    INSERT INTO employees VALUES (4, 'Divya', 'Engineering', 78000);
                    INSERT INTO employees VALUES (5, 'Rahul', 'HR', 55000);
                """)

            # Run expected solution
            cursor.execute(solution_query)
            expected_rows = cursor.fetchall()

            # Run student's query
            cursor.execute(user_query)
            col_names = [desc[0] for desc in cursor.description] if cursor.description else []
            student_rows = cursor.fetchall()

            # Compare
            if student_rows == expected_rows:
                return {
                    'passed': True,
                    'score_percentage': 100.0,
                    'output': f"Query executed successfully! Returned {len(student_rows)} matching records.",
                    'columns': col_names,
                    'student_results': student_rows[:15],
                    'expected_results': expected_rows[:15]
                }
            else:
                return {
                    'passed': False,
                    'score_percentage': 40.0,
                    'output': f"Query executed, but result set does not match the expected solution. Returned {len(student_rows)} records, expected {len(expected_rows)}.",
                    'columns': col_names,
                    'student_results': student_rows[:15],
                    'expected_results': expected_rows[:15]
                }

        except sqlite3.Error as e:
            return {
                'passed': False,
                'score_percentage': 0.0,
                'output': f"SQL Syntax/Execution Error: {str(e)}",
                'details': []
            }
        finally:
            conn.close()
