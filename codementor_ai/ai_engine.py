"""
AI Engine for CodeMentor AI - Intelligent Code Analysis
"""

import ast
import re
import json
from typing import Dict, List, Any, Optional
import os
import json
import re
import ast
import requests

# Try to import OpenAI, but continue without it
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

class CodeAnalyzer:
    """Professional code analysis engine"""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        # Allow auto-load from environment if no key passed
        if openai_api_key is None:
            openai_api_key = os.environ.get('OPENAI_API_KEY')

        # Hugging Face Inference API configuration
        self.hf_api_key: Optional[str] = os.environ.get('HUGGINGFACE_API_KEY')
        # Sensible default small instruct model; can be overridden via env
        self.hf_model: str = os.environ.get('HUGGINGFACE_MODEL', 'mistralai/Mistral-7B-Instruct-v0.3')
        self.hf_available: bool = bool(self.hf_api_key)

        # OpenAI configuration (kept for backwards compatibility)
        self.openai_available = bool(OPENAI_AVAILABLE and openai_api_key)
        if self.openai_available:
            openai.api_key = openai_api_key
    
    def detect_language(self, code: str) -> Dict[str, Any]:
        """Intelligently detect programming language from code"""
        code_lower = code.lower().strip()
        lines = [line.strip() for line in code.split('\n') if line.strip()]
        
        if not lines:
            return {'detected_language': 'python', 'confidence': 0, 'is_confident': False}
        
        # Language indicators with confidence scores
        scores = {'python': 0, 'javascript': 0, 'java': 0, 'cpp': 0, 'c': 0}
        
        # Python indicators
        python_keywords = ['def ', 'import ', 'from ', 'elif', 'print(', '__init__', 'self.']
        for keyword in python_keywords:
            if keyword in code_lower:
                scores['python'] += 2
        
        # Check for Python-specific syntax
        if any(line.endswith(':') and any(kw in line for kw in ['if', 'for', 'while', 'def', 'class']) for line in lines):
            scores['python'] += 3
        
        # JavaScript indicators
        js_keywords = ['function', 'var ', 'let ', 'const ', 'console.log', '=>', 'document.']
        for keyword in js_keywords:
            if keyword in code:
                scores['javascript'] += 2
        
        # Java indicators
        java_keywords = ['public class', 'System.out.print', 'public static void main', 'import java']
        for keyword in java_keywords:
            if keyword in code:
                scores['java'] += 3
        
        # C++ indicators
        cpp_keywords = ['#include', 'std::', 'cout', 'cin', 'namespace std', 'using namespace']
        for keyword in cpp_keywords:
            if keyword in code:
                scores['cpp'] += 3
        
        # C indicators
        c_keywords = ['#include <stdio.h>', 'printf(', 'scanf(', 'int main()']
        for keyword in c_keywords:
            if keyword in code:
                scores['c'] += 3
        
        # Semicolon analysis (not definitive but helpful)
        semicolon_lines = sum(1 for line in lines if line.endswith(';'))
        if semicolon_lines > len(lines) * 0.5:  # More than 50% of lines end with semicolon
            scores['javascript'] += 1
            scores['java'] += 1
            scores['cpp'] += 1
            scores['c'] += 1
        
        detected_language = max(scores, key=scores.get)
        confidence = scores[detected_language]
        
        return {
            'detected_language': detected_language,
            'confidence': confidence,
            'all_scores': scores,
            'is_confident': confidence >= 3
        }
    
    def analyze_python_code(self, code: str) -> Dict[str, Any]:
        """Comprehensive Python code analysis with enhanced local intelligence"""
        try:
            errors = []
            warnings = []
            suggestions = []
            smart_insights = []
            
            lines = code.split('\n')
            
            # AST-based analysis
            try:
                tree = ast.parse(code)
                
                # Enhanced AST analysis for better feedback
                function_count = 0
                class_count = 0
                import_count = 0
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        function_count += 1
                        # Function naming conventions
                        if not node.name.islower() and '_' not in node.name:
                            suggestions.append(f"🐍 Python convention: use snake_case for function '{node.name}' (e.g., '{self._to_snake_case(node.name)}')")
                        
                        # Docstring check
                        if not ast.get_docstring(node):
                            suggestions.append(f"📝 Add a docstring to function '{node.name}' to explain what it does")
                        
                        # Parameter analysis
                        if len(node.args.args) > 5:
                            warnings.append({
                                'line': node.lineno,
                                'message': f"Function '{node.name}' has many parameters ({len(node.args.args)}). Consider using a class or dictionary.",
                                'type': 'complexity',
                                'severity': 'warning'
                            })
                    
                    elif isinstance(node, ast.ClassDef):
                        class_count += 1
                        if not node.name[0].isupper():
                            suggestions.append(f"🏗️ Python convention: use PascalCase for class '{node.name}' (e.g., '{node.name.title()}')")
                    
                    elif isinstance(node, ast.Import) or isinstance(node, ast.ImportFrom):
                        import_count += 1
                    
                    elif isinstance(node, ast.Compare):
                        if len(node.ops) == 1 and isinstance(node.ops[0], ast.Eq):
                            smart_insights.append("✅ Good use of '==' for comparison!")
                        elif len(node.ops) == 1 and isinstance(node.ops[0], ast.Is):
                            smart_insights.append("🎯 Great! Using 'is' for identity comparison")
                    
                    elif isinstance(node, ast.ListComp):
                        smart_insights.append("🚀 Excellent use of list comprehension - very Pythonic!")
                    
                    elif isinstance(node, ast.With):
                        smart_insights.append("💡 Great use of 'with' statement for resource management!")
                
                # Code structure insights
                if function_count > 0:
                    smart_insights.append(f"🔧 Found {function_count} function(s) - good code organization!")
                if class_count > 0:
                    smart_insights.append(f"🏗️ Found {class_count} class(es) - object-oriented approach!")
                if import_count > 0:
                    smart_insights.append(f"📦 Using {import_count} import(s) - leveraging Python libraries!")
            
            except SyntaxError as e:
                error_msg = self._enhance_error_message(str(e.msg), e.lineno, lines)
                errors.append({
                    'line': e.lineno or 1,
                    'column': e.offset or 1,
                    'message': error_msg,
                    'type': 'syntax',
                    'severity': 'error',
                    'fix_suggestion': self._get_fix_suggestion(error_msg),
                    'educational_tip': self._get_educational_tip(error_msg)
                })
            
            except Exception as e:
                errors.append({
                    'line': 1,
                    'column': 1,
                    'message': f"Parse Error: {str(e)}",
                    'type': 'parse',
                    'severity': 'error'
                })
            
            # Enhanced line-by-line analysis
            for i, line in enumerate(lines, 1):
                line_errors, line_warnings, line_suggestions = self._analyze_line_enhanced(line, i)
                errors.extend(line_errors)
                warnings.extend(line_warnings)
                suggestions.extend(line_suggestions)
            
            # Generate intelligent suggestions based on code content
            if not errors:
                code_suggestions = self._generate_code_suggestions(code, lines)
                suggestions.extend(code_suggestions)
            
            return {
                'has_errors': len(errors) > 0,
                'errors': errors,
                'warnings': warnings,
                'suggestions': suggestions,
                'smart_insights': smart_insights,
                'language': 'python',
                'complexity': self._calculate_complexity(code),
                'line_count': len([l for l in lines if l.strip() and not l.strip().startswith('#')])
            }
            
        except Exception as e:
            # Fallback analysis if everything fails
            return {
                'has_errors': True,
                'errors': [{
                    'line': 1,
                    'message': f"Analysis failed: {str(e)}",
                    'type': 'system',
                    'severity': 'error'
                }],
                'warnings': [],
                'suggestions': ['Please check your code syntax and try again.'],
                'smart_insights': [],
                'language': 'python',
                'complexity': 'unknown',
                'line_count': 0
            }
    
    def analyze_javascript_code(self, code: str) -> Dict[str, Any]:
        """Basic JavaScript analysis"""
        errors = []
        warnings = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('//'):
                continue
            
            # Check for missing semicolons
            if (not line.endswith(';') and not line.endswith('{') and 
                not line.endswith('}') and '=' in line):
                warnings.append({
                    'line': i,
                    'message': 'Consider adding semicolon',
                    'type': 'style',
                    'severity': 'warning'
                })
        
        return {
            'has_errors': len(errors) > 0,
            'errors': errors,
            'warnings': warnings,
            'suggestions': ['JavaScript analysis is basic. Focus on syntax.'],
            'smart_insights': [],
            'language': 'javascript',
            'complexity': 'medium',
            'line_count': len([l for l in lines if l.strip() and not l.strip().startswith('//')])
        }
    
    def analyze_code(self, code: str, language: str) -> Dict[str, Any]:
        """Main analysis function with language detection"""
        if not code or not code.strip():
            return {
                'has_errors': False,
                'errors': [],
                'warnings': [],
                'suggestions': ['Please write some code to analyze.'],
                'smart_insights': [],
                'language': language,
                'complexity': 'none',
                'line_count': 0
            }
        
        # Detect language mismatch
        detection = self.detect_language(code)
        language_mismatch = None
        
        if detection['is_confident'] and detection['detected_language'] != language:
            language_mismatch = {
                'detected_language': detection['detected_language'],
                'selected_language': language,
                'confidence': detection['confidence']
            }
        
        # Basic jargon/noise detection before deep analysis (stricter)
        is_jargon = self._looks_like_jargon(code, language)

        # Perform analysis based on detected or selected language
        analysis_language = detection['detected_language'] if detection['is_confident'] else language
        
        if analysis_language == 'python':
            result = self.analyze_python_code(code)
        elif analysis_language == 'javascript':
            result = self.analyze_javascript_code(code)
        else:
            # Basic analysis for other languages with jargon guard
            if is_jargon:
                result = {
                    'has_errors': False,
                    'errors': [],
                    'warnings': [{
                        'line': 1,
                        'message': "This doesn't appear to be valid code; it may be jargon or unrelated text.",
                        'type': 'invalid_code',
                        'severity': 'warning'
                    }],
                    'suggestions': [
                        'Start with a simple, valid snippet (e.g., a print statement or a small function).',
                        'Choose the correct language in the dropdown before analyzing.'
                    ],
                    'smart_insights': [],
                    'language': analysis_language,
                    'complexity': 'none',
                    'line_count': len([l for l in code.split('\n') if l.strip()]),
                    'code_quality': {
                        'is_jargon': True,
                        'is_valid_code': False
                    }
                }
            else:
                result = {
                    'has_errors': False,
                    'errors': [],
                    'warnings': [],
                    'suggestions': [f'Basic analysis for {analysis_language}. Check syntax carefully.'],
                    'smart_insights': [],
                    'language': analysis_language,
                    'complexity': 'medium',
                    'line_count': len([l for l in code.split('\n') if l.strip()])
                }
        
        # Add language mismatch warning
        if language_mismatch:
            result['warnings'] = result.get('warnings', [])
            result['warnings'].insert(0, {
                'line': 1,
                'message': f"This looks like {language_mismatch['detected_language'].title()} code, but you selected {language_mismatch['selected_language'].title()}",
                'type': 'language_mismatch',
                'severity': 'warning',
                'detected_language': language_mismatch['detected_language']
            })
        
        # Add jargon warning if applicable
        if is_jargon:
            result['warnings'] = result.get('warnings', [])
            result['warnings'].append({
                'line': 1,
                'message': "This doesn't appear to be valid code; it may be jargon or unrelated text.",
                'type': 'invalid_code',
                'severity': 'warning'
            })
            # So that consumers can branch
            result['code_quality'] = {
                'is_jargon': True,
                'is_valid_code': False
            }
            # Align suggestions with jargon status so UI doesn't praise non-code
            result['suggestions'] = [
                'Start with a simple, valid snippet (e.g., a print statement or a function) and analyze again.',
                'Choose the correct language in the dropdown before analyzing.'
            ]
        else:
            result['code_quality'] = {
                'is_jargon': False,
                'is_valid_code': not result.get('has_errors', False)
            }

        # Surface whether any external LLM is available for hints
        result['ai_powered'] = bool(self.openai_available or self.hf_available)
        
        return result

    def _hf_generate_hint(self, error_message: str, language: str) -> Optional[str]:
        """Generate a tutoring hint using Hugging Face Inference API if configured."""
        if not self.hf_available:
            return None
        try:
            endpoint = f"https://api-inference.huggingface.co/models/{self.hf_model}"
            headers = {
                'Authorization': f'Bearer {self.hf_api_key}',
                'Content-Type': 'application/json'
            }
            prompt = (
                "You are a helpful programming tutor. Provide a short, educational hint "
                "that guides the student to discover the solution themselves without giving the answer.\n" 
                f"Language: {language}. Error: {error_message}\nHint:"
            )
            payload = {"inputs": prompt, "parameters": {"max_new_tokens": 120, "temperature": 0.7}}
            resp = requests.post(endpoint, headers=headers, data=json.dumps(payload), timeout=15)
            if resp.status_code != 200:
                return None
            data = resp.json()
            # HF responses can be list or dict depending on model/server
            if isinstance(data, list) and data and 'generated_text' in data[0]:
                text = data[0]['generated_text']
                return text.strip().split('Hint:', 1)[-1].strip() if 'Hint:' in text else text.strip()
            if isinstance(data, dict):
                # Some models return {'generated_text': '...'} or nested
                gen = data.get('generated_text') or ''
                if gen:
                    return gen.strip()
            return None
        except Exception:
            return None

    def _looks_like_jargon(self, code: str, selected_language: Optional[str] = None) -> bool:
        """Heuristic to flag non-code/jargon text or wrong-language gibberish.
        This is conservative: returns True only when multiple signals trigger.
        """
        if not code or not code.strip():
            return False

        import re
        lines = [l for l in (code.split('\n')) if l.strip()]
        if not lines:
            return False

        joined = ' '.join(lines)
        ascii_ratio = sum(1 for c in joined if ord(c) < 128) / max(len(joined), 1)

        signals = 0
        # Few or no common programming keywords across popular languages
        keywords = (
            'def ', 'class ', 'import ', 'from ', 'if ', 'elif ', 'else:', 'for ', 'while ', 'return ',
            'function', 'var ', 'let ', 'const ', 'console.log', 'public ', 'private ', 'static ',
            '#include', 'std::', 'printf(', 'scanf(' 
        )
        if not any(k in joined for k in keywords):
            signals += 1

        # Language-specific minimal tokens
        language_tokens = {
            'python': [':', 'def ', 'class ', 'print('],
            'javascript': ['function ', '=>', ';', 'console.log'],
            'java': [';', 'public ', 'class ', 'System.out.println'],
            'cpp': ['#include', ';', 'std::', 'cout <<'],
            'c': ['#include', ';', 'printf(']
        }
        sl = (selected_language or '').lower()
        if sl in language_tokens:
            if not any(tok in joined for tok in language_tokens[sl]):
                signals += 1

        # Too many punctuation marks relative to alphanumerics
        punct = len(re.findall(r'[^\w\s]', joined))
        alnum = len(re.findall(r'[A-Za-z0-9]', joined))
        if alnum > 0 and punct / alnum > 0.4:
            signals += 1

        # High proportion of non-ascii or symbols
        if ascii_ratio < 0.9:
            signals += 1

        # Very short lines with no structure
        if len(lines) >= 1 and all(len(l.strip()) < 4 for l in lines[:3]):
            signals += 1

        # Also flag when there are no newline-structured blocks and no braces/colons typical to code
        if signals < 2:
            if len(lines) <= 3 and not any(tok in joined for tok in [':', '{', '}', '(', ')']):
                signals += 1

        return signals >= 2
    
    def _enhance_error_message(self, msg: str, line_no: int, lines: List[str]) -> str:
        """Enhance error messages with context"""
        if "invalid syntax" in msg.lower() and line_no and line_no <= len(lines):
            line_content = lines[line_no - 1].strip()
            
            if any(keyword in line_content for keyword in ['if', 'for', 'while', 'def', 'class']) and not line_content.endswith(':'):
                return "Missing colon ':' - Python control structures need a colon at the end"
            elif line_content.count('(') > line_content.count(')'):
                return "Missing closing parenthesis ')' - every '(' needs a matching ')'"
        
        return msg
    
    def _get_fix_suggestion(self, error_msg: str) -> str:
        """Get specific fix suggestions for errors"""
        if "colon" in error_msg.lower():
            return "Add a colon ':' at the end of the line"
        elif "parenthesis" in error_msg.lower():
            return "Check that all parentheses are properly matched"
        elif "indent" in error_msg.lower():
            return "Fix the indentation - use consistent spaces or tabs"
        return "Review the syntax for this line"
    
    def _get_educational_tip(self, error_msg: str) -> str:
        """Get educational explanations for errors"""
        tips = {
            'colon': "Colons in Python are like opening doors to code blocks. They tell Python 'here comes the body of this structure'.",
            'parenthesis': "Parentheses work in pairs - every opening '(' needs a closing ')'. They group expressions and hold function arguments.",
            'indent': "Python uses indentation instead of curly braces {} to group code. All lines in the same block must align perfectly."
        }
        
        for key, tip in tips.items():
            if key in error_msg.lower():
                return tip
        
        return "Understanding error messages helps you become a better programmer!"
    
    def _to_snake_case(self, name: str) -> str:
        """Convert CamelCase to snake_case"""
        import re
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()
    
    def _generate_code_suggestions(self, code: str, lines: List[str]) -> List[str]:
        """Generate intelligent suggestions based on code patterns"""
        suggestions = []
        code_lower = code.lower()
        
        # Check for common improvements
        if 'print(' in code and len(lines) > 5:
            suggestions.append("💡 Consider using logging instead of print() for larger applications")
        
        if 'input(' in code:
            suggestions.append("🔒 Remember to validate user input in real applications")
        
        if any('try:' in line for line in lines) and not any('except' in line for line in lines):
            suggestions.append("⚠️ Don't forget to add 'except' blocks to handle errors properly")
        
        if code.count('def ') > 3:
            suggestions.append("🏗️ Consider organizing multiple functions into a class")
        
        # Check for potential optimizations
        if 'for i in range(len(' in code:
            suggestions.append("🚀 Consider using 'for item in list' instead of 'for i in range(len(list))'")
        
        return suggestions
    
    def _analyze_line_enhanced(self, line: str, line_no: int) -> tuple:
        """Enhanced line analysis with more intelligent feedback"""
        errors = []
        warnings = []
        suggestions = []
        
        original_line = line
        line = line.strip()
        
        if not line or line.startswith('#'):
            return errors, warnings, suggestions
        
        # Check for missing colons
        colon_patterns = [
            (r'^(if|elif)\s+.+[^:]$', "Control structure needs a colon at the end"),
            (r'^else\s*[^:]$', "Else statement needs a colon"),
            (r'^for\s+.+[^:]$', "For loop needs a colon"),
            (r'^while\s+.+[^:]$', "While loop needs a colon"),
            (r'^def\s+\w+\s*\([^)]*\)\s*[^:]$', "Function definition needs a colon"),
            (r'^class\s+\w+.*[^:]$', "Class definition needs a colon")
        ]
        
        for pattern, message in colon_patterns:
            if re.match(pattern, line):
                errors.append({
                    'line': line_no,
                    'column': len(line) + 1,
                    'message': message,
                    'type': 'syntax',
                    'severity': 'error',
                    'fix_suggestion': f"Add ':' at the end of line {line_no}"
                })
                break
        
        # Check parentheses
        open_parens = line.count('(')
        close_parens = line.count(')')
        
        if open_parens != close_parens:
            if open_parens > close_parens:
                errors.append({
                    'line': line_no,
                    'message': f'Missing {open_parens - close_parens} closing parenthesis',
                    'type': 'syntax',
                    'severity': 'error',
                    'fix_suggestion': 'Add closing parenthesis ")"'
                })
            else:
                errors.append({
                    'line': line_no,
                    'message': f'Extra {close_parens - open_parens} closing parenthesis',
                    'type': 'syntax',
                    'severity': 'error',
                    'fix_suggestion': 'Remove extra closing parenthesis'
                })
        
        # Check for common mistakes
        if line.endswith(';') and not line.startswith('#'):
            warnings.append({
                'line': line_no,
                'message': 'Semicolon not needed in Python',
                'type': 'style',
                'severity': 'warning',
                'fix_suggestion': 'Remove the semicolon'
            })
        
        # Enhanced pattern matching for better suggestions
        if '==' in line and 'True' in line:
            suggestions.append("💡 Instead of '== True', you can just use the boolean variable directly")
        
        if 'len(' in line and '== 0' in line:
            suggestions.append("🎯 Instead of 'len(x) == 0', you can use 'not x' (more Pythonic)")
        
        return errors, warnings, suggestions
    
    def _analyze_line(self, line: str, line_no: int) -> tuple:
        """Legacy method - calls enhanced version"""
        errors, warnings, suggestions = self._analyze_line_enhanced(line, line_no)
        return errors, warnings
    
    def _calculate_complexity(self, code: str) -> str:
        """Calculate code complexity"""
        lines = [l.strip() for l in code.split('\n') if l.strip() and not l.strip().startswith('#')]
        
        if len(lines) <= 5:
            return 'beginner'
        elif len(lines) <= 15:
            return 'intermediate'
        else:
            return 'advanced'
    
    def generate_hint(self, code: str, error_message: str, language: str = 'python') -> str:
        """Generate educational hints with intelligent local analysis and AI fallbacks."""
        
        # First, try intelligent local analysis
        local_hint = self._generate_intelligent_local_hint(code, error_message, language)
        if local_hint:
            return local_hint
        
        # Try Hugging Face if configured (but with timeout and fallback)
        hf_hint = self._hf_generate_hint(error_message, language)
        if hf_hint:
            return f"🤖 AI Suggestion: {hf_hint}"

        # Try OpenAI if available
        if self.openai_available:
            try:
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful programming tutor. Give educational hints that guide students to discover solutions themselves."},
                        {"role": "user", "content": f"A student has this {language} error: {error_message}. Give a helpful hint."}
                    ],
                    max_tokens=150,
                    temperature=0.7
                )
                return f"🤖 AI Tutor: {response.choices[0].message.content.strip()}"
            except:
                pass
        
        # Enhanced fallback hints with context
        return self._get_contextual_hint(code, error_message, language)
    
    def _generate_intelligent_local_hint(self, code: str, error_message: str, language: str) -> Optional[str]:
        """Generate intelligent hints using local code analysis"""
        error_lower = error_message.lower()
        lines = code.split('\n')
        
        # Analyze the specific error in context
        if 'colon' in error_lower or 'invalid syntax' in error_lower:
            # Find the problematic line
            for i, line in enumerate(lines):
                line = line.strip()
                if any(keyword in line for keyword in ['if', 'for', 'while', 'def', 'class', 'else', 'elif']):
                    if not line.endswith(':'):
                        return f"🎯 Line {i+1}: '{line}' needs a colon (:) at the end. In Python, control structures always end with a colon to introduce the code block."
        
        if 'parenthes' in error_lower:
            # Count parentheses and give specific guidance
            for i, line in enumerate(lines):
                open_count = line.count('(')
                close_count = line.count(')')
                if open_count != close_count:
                    if open_count > close_count:
                        return f"🔍 Line {i+1}: You have {open_count - close_count} unclosed parenthesis. Every '(' needs a matching ')'. Check function calls and expressions."
                    else:
                        return f"🔍 Line {i+1}: You have {close_count - open_count} extra closing parenthesis. Remove the extra ')' characters."
        
        if 'indent' in error_lower:
            return "📏 Indentation Error: Python uses spaces (usually 4) to group code. All lines in the same block must have exactly the same indentation. Use your editor's 'show whitespace' feature to check."
        
        if 'name' in error_lower and 'not defined' in error_lower:
            # Extract variable name from error
            import re
            match = re.search(r"name '(\w+)' is not defined", error_message)
            if match:
                var_name = match.group(1)
                return f"🔤 Variable '{var_name}' hasn't been created yet. Make sure to define it before using it, or check for typos in the variable name."
        
        return None
    
    def _get_contextual_hint(self, code: str, error_message: str, language: str) -> str:
        """Get contextual hints based on code analysis"""
        error_lower = error_message.lower()
        
        # Enhanced contextual hints
        hints = {
            'colon': "🎯 Python Tip: Control structures (if, for, while, def, class) need a colon (:) at the end. It's like saying 'here comes the code block!'",
            'parenthes': "🔍 Parentheses Detective: Every '(' needs a ')'. Count them like pairs of shoes - they must match! Check your function calls and expressions.",
            'indent': "📏 Indentation Master: Python uses spaces (not tabs) to group code. Use 4 spaces per level. All lines in the same block must align perfectly.",
            'semicolon': "🐍 Python Style: Unlike Java or C++, Python doesn't need semicolons (;) at the end of lines. You can safely remove them!",
            'syntax': "📚 Syntax Check: Python has specific rules. Common issues: missing colons, unmatched parentheses, wrong indentation, or typos in keywords.",
            'name': "🔤 Variable Hunt: Make sure you've defined the variable before using it. Check for typos - Python is case-sensitive!",
            'type': "🔧 Type Mismatch: You're trying to use a value in a way that doesn't match its type. Check what type of data you're working with."
        }
        
        for key, hint in hints.items():
            if key in error_lower:
                return hint
        
        # Default encouraging hint
        return "🚀 Debugging Tip: Read the error message carefully - it's trying to help! Break down the problem into smaller parts and tackle them one by one. You've got this!"

# Global analyzer instance
analyzer = CodeAnalyzer()