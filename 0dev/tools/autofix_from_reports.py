#!/usr/bin/env python3
"""
Auto-fix OpenAPI specs using 42Crunch VSCode Extension JSON report
No CLI installation required - uses exported audit JSON from VSCode extension

Workflow:
1. Generate API spec with LLM
2. Open in VSCode → 42Crunch: Security Audit
3. Export report as JSON (42c-audit.json)
4. Run this script to fix issues
5. Get updated YAML spec
"""

import os
import json
import sys
import yaml
import logging
from typing import Dict, Any, List

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def load_json_report(report_path: str) -> Dict[str, Any]:
    """Load 42Crunch JSON report exported from VSCode"""
    try:
        with open(report_path, 'r', encoding='utf-8') as f:
            report = json.load(f)
        logger.info(f"✅ Loaded 42Crunch report from {report_path}")
        return report
    except FileNotFoundError:
        logger.error(f"❌ Report file not found: {report_path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        logger.error(f"❌ Invalid JSON in report: {e}")
        sys.exit(1)

def load_openapi_spec(spec_path: str) -> tuple[Dict[str, Any], str]:
    """Load OpenAPI spec and return both dict and text"""
    try:
        with open(spec_path, 'r', encoding='utf-8') as f:
            spec_text = f.read()
        spec_dict = yaml.safe_load(spec_text)
        logger.info(f"✅ Loaded OpenAPI spec from {spec_path}")
        return spec_dict, spec_text
    except FileNotFoundError:
        logger.error(f"❌ Spec file not found: {spec_path}")
        sys.exit(1)
    except yaml.YAMLError as e:
        logger.error(f"❌ Invalid YAML in spec: {e}")
        sys.exit(1)

def extract_security_score(report: Dict[str, Any]) -> tuple[float, float, float]:
    """Extract scores from 42Crunch report - FIXED to handle VSCode export format"""
    try:
        # VSCode 42Crunch extension format
        global_score = report.get('score', 0)
        security_score = report.get('security', {}).get('score', 0)
        data_validation = report.get('data', {}).get('score', 0)
        
        logger.info(f"📊 Scores - Global: {global_score}, Security: {security_score}, Data Validation: {data_validation}")
        return global_score, security_score, data_validation
    except Exception as e:
        logger.warning(f"⚠️ Could not extract scores: {e}. Using defaults.")
        return 0, 0, 0

def extract_issues(report: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract issues from 42Crunch report - FIXED to handle nested structure"""
    all_issues = []
    
    try:
        # 42Crunch VSCode extension format has nested structure:
        # report['security']['issues'][issue_type]['issues']
        # report['data']['issues'][issue_type]['issues']
        
        # Extract from security section
        if 'security' in report and 'issues' in report['security']:
            security_issues = report['security']['issues']
            if isinstance(security_issues, dict):
                for issue_type, issue_data in security_issues.items():
                    if isinstance(issue_data, dict) and 'issues' in issue_data:
                        for issue in issue_data['issues']:
                            issue['category'] = 'security'
                            issue['issue_type'] = issue_type
                            issue['description'] = issue_data.get('description', issue_type)
                            all_issues.append(issue)
        
        # Extract from data validation section
        if 'data' in report and 'issues' in report['data']:
            data_issues = report['data']['issues']
            if isinstance(data_issues, dict):
                for issue_type, issue_data in data_issues.items():
                    if isinstance(issue_data, dict) and 'issues' in issue_data:
                        for issue in issue_data['issues']:
                            issue['category'] = 'data'
                            issue['issue_type'] = issue_type
                            issue['description'] = issue_data.get('description', issue_type)
                            all_issues.append(issue)
        
        logger.info(f"📋 Found {len(all_issues)} issues in report")
        
        # Categorize by criticality
        critical = [i for i in all_issues if i.get('criticality', 0) >= 5]
        high = [i for i in all_issues if i.get('criticality', 0) == 4]
        medium = [i for i in all_issues if i.get('criticality', 0) == 3]
        low = [i for i in all_issues if i.get('criticality', 0) == 2]
        
        logger.info(f"   🔴 Critical: {len(critical)}")
        logger.info(f"   🟠 High: {len(high)}")
        logger.info(f"   🟡 Medium: {len(medium)}")
        logger.info(f"   🟢 Low: {len(low)}")
        
        return all_issues
        
    except Exception as e:
        logger.error(f"❌ Error extracting issues: {e}")
        import traceback
        traceback.print_exc()
        return []

def analyze_issues_for_prompt(issues: List[Dict[str, Any]]) -> Dict[str, List[str]]:
    """Analyze issues and group by fix type for better prompting"""
    fix_categories = {
        'security_schemes': [],
        'authentication': [],
        'response_schemas': [],
        'error_responses': [],
        'input_validation': [],
        'data_types': [],
        'array_constraints': [],
        'string_constraints': [],
        'numeric_constraints': [],
        'other': []
    }
    
    for issue in issues:
        issue_type = issue.get('issue_type', '')
        desc = issue.get('description', '')
        
        # Categorize issues
        if 'securityscheme' in issue_type.lower() or 'apikey' in issue_type.lower():
            fix_categories['security_schemes'].append(desc)
        elif 'security' in issue_type.lower() or 'auth' in issue_type.lower():
            fix_categories['authentication'].append(desc)
        elif 'response-schema' in issue_type.lower() or 'schema-undefined' in issue_type.lower():
            fix_categories['response_schemas'].append(desc)
        elif 'response-40' in issue_type.lower() or 'response-50' in issue_type.lower():
            fix_categories['error_responses'].append(desc)
        elif 'array-maxitems' in issue_type.lower():
            fix_categories['array_constraints'].append(desc)
        elif 'string-maxlength' in issue_type.lower() or 'string-pattern' in issue_type.lower():
            fix_categories['string_constraints'].append(desc)
        elif 'numerical' in issue_type.lower() or 'numeric' in issue_type.lower():
            fix_categories['numeric_constraints'].append(desc)
        elif 'schema' in issue_type.lower():
            fix_categories['input_validation'].append(desc)
        else:
            fix_categories['other'].append(desc)
    
    # Remove empty categories
    return {k: list(set(v)) for k, v in fix_categories.items() if v}

def build_fix_prompt(spec_text: str, report: Dict[str, Any], issues: List[Dict[str, Any]], 
                     global_score: float, security_score: float, data_validation: float) -> str:
    """Build comprehensive prompt for LLM to fix issues - IMPROVED"""
    
    # Analyze issues
    issue_categories = analyze_issues_for_prompt(issues)
    
    # Build specific fix instructions based on actual issues
    fix_instructions = []
    
    if issue_categories.get('security_schemes'):
        fix_instructions.append("""
🔐 SECURITY SCHEMES - CRITICAL:
   - REMOVE any insecure security schemes (especially apiKeyQuery - API keys in query parameters)
   - Keep ONLY secure authentication: apiKeyHeader (in header over HTTPS)
   - Remove duplicate or unnecessary security schemes
   - Ensure security is applied globally: security: [{ apiKeyHeader: [] }]
""")
    
    if issue_categories.get('response_schemas'):
        fix_instructions.append("""
📋 RESPONSE SCHEMAS - HIGH PRIORITY:
   - ALL 200 responses MUST have complete schema definitions
   - Define proper response schemas in components/schemas
   - Use $ref to reference schemas from responses
   - Include examples in response schemas
""")
    
    if issue_categories.get('error_responses'):
        fix_instructions.append("""
❌ ERROR RESPONSES - HIGH PRIORITY:
   - Add 400 (Bad Request) response to all operations
   - Add 401 (Unauthorized) response to all secured operations
   - Add 403 (Forbidden) response to all secured operations
   - Add 404 (Not Found) response to all GET operations
   - Add 429 (Too Many Requests) response to all operations
   - Add 500 (Internal Server Error) response to all operations
   - Add 'default' response for unexpected errors
   - Use components/responses for reusable error responses
""")
    
    if issue_categories.get('string_constraints'):
        fix_instructions.append("""
🔤 STRING VALIDATION - HIGH PRIORITY:
   - Add maxLength to ALL string parameters (typical: 100-200 for IDs, 500 for text)
   - Add minLength where appropriate (usually 1 to prevent empty strings)
   - Add pattern (regex) for structured strings:
     * Date-time: '^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}(\\..+)?([+-]\\d{2}:\\d{2}|Z)$'
     * IDs: '^[A-Z0-9_-]+$' or similar
     * Emails: Use format: email
   - Use format: date-time for ISO date-time strings
""")
    
    if issue_categories.get('numeric_constraints'):
        fix_instructions.append("""
🔢 NUMERIC VALIDATION - HIGH PRIORITY:
   - Use 'integer' type with 'format: int32' instead of 'number' for whole numbers
   - Add minimum constraint (usually 0 or 1)
   - Add maximum constraint (reasonable limit, e.g., 10000 for page numbers)
   - For decimal numbers, use 'number' with 'format: double'
   - Add format to ALL numeric fields (int32, int64, float, double)
""")
    
    if issue_categories.get('array_constraints'):
        fix_instructions.append("""
📦 ARRAY VALIDATION - HIGH PRIORITY:
   - Add maxItems to ALL array parameters (typical: 100 for IDs, 1000 for results)
   - Add minItems: 1 if array shouldn't be empty
   - Validate array items with proper schemas
""")
    
    # Build issue summary
    issue_summary = []
    for category, descriptions in issue_categories.items():
        issue_summary.append(f"\n{category.upper().replace('_', ' ')}:")
        for desc in descriptions[:3]:  # Show first 3 of each type
            issue_summary.append(f"  • {desc}")
    
    prompt = f"""You are an expert OpenAPI 3.0.1 specification security architect. Fix this API specification to achieve a 42Crunch security score of 80+.

📊 CURRENT SCORES:
   Global Score: {global_score}/100 (Target: 80+)
   Security Score: {security_score}/100 (Target: 75+)
   Data Validation: {data_validation}/100 (Target: 75+)
   Total Issues: {len(issues)}

🔍 ISSUES DETECTED:
{chr(10).join(issue_summary)}

✅ CRITICAL FIXES REQUIRED:
{chr(10).join(fix_instructions)}

🎯 VALIDATION RULES FOR ALL PARAMETERS:
1. String parameters:
   - Add format: date-time for ISO date-time strings
   - Add pattern: '^\\d{{4}}-\\d{{2}}-\\d{{2}}T\\d{{2}}:\\d{{2}}:\\d{{2}}(\\.\\d{{3}})?([+-]\\d{{2}}:\\d{{2}}|Z)$'
   - Add minLength: 20, maxLength: 29 for date-time strings
   - Add example with VALID date-time (e.g., "2023-01-15T10:30:00Z")
   - Add maxLength to prevent abuse
   - Add pattern for structured strings (IDs, codes, etc.)

2. Numeric parameters (size, number, page):
   - Use type: integer with format: int32 (NOT type: number)
   - Add minimum: 0 or 1
   - Add maximum: reasonable limit (e.g., 10000)
   - Add default value if applicable

3. Array parameters (requestId, type):
   - Add maxItems: 100 (or appropriate limit)
   - Add minItems: 1 if not optional
   - Validate items with maxLength, pattern, or enum
   - For enum arrays, use items: {{ type: string, enum: [VALUE1, VALUE2] }}

4. All responses:
   - 200: Complete schema with all fields
   - 400: Bad Request (invalid parameters)
   - 401: Unauthorized (missing/invalid auth)
   - 403: Forbidden (insufficient permissions)
   - 404: Not Found (resource doesn't exist)
   - 429: Too Many Requests (rate limit)
   - 500: Internal Server Error
   - default: Unexpected errors

🔒 SECURITY REQUIREMENTS:
1. Remove 'apiKeyQuery' security scheme (insecure - API keys in URL)
2. Keep only 'apiKeyHeader' scheme
3. Apply security globally: security: [{{ apiKeyHeader: [] }}]
4. All servers must use HTTPS (https://)
5. Add proper descriptions for security schemes

📋 ORIGINAL API SPECIFICATION:
```yaml
{spec_text}
```

⚠️ CRITICAL REQUIREMENTS:
1. Fix ALL issues listed above
2. Maintain the EXACT same API structure and functionality
3. Do NOT change endpoint paths, parameter names, or operation IDs
4. Keep the same info/title/description (improve if needed)
5. Return ONLY valid OpenAPI 3.0.1 YAML
6. NO markdown code blocks (```), NO explanations, NO comments
7. Start directly with "openapi: 3.0.1"

OUTPUT FORMAT: Pure YAML only, starting with "openapi: 3.0.1"
"""

    return prompt

def fix_with_azure_openai(prompt: str) -> str:
    """Use Azure OpenAI to fix the spec - IMPROVED token limit"""
    try:
        from openai import AzureOpenAI
        
        # Check for required environment variables
        required_vars = ['AZURE_OPENAI_API_KEY', 'AZURE_OPENAI_ENDPOINT', 'AZURE_OPENAI_DEPLOYMENT']
        missing = [var for var in required_vars if not os.getenv(var)]
        
        if missing:
            logger.error(f"❌ Missing environment variables: {', '.join(missing)}")
            logger.error("Please set these variables to use Azure OpenAI:")
            for var in required_vars:
                logger.error(f"   export {var}='your-value'")
            sys.exit(1)
        
        client = AzureOpenAI(
            api_key=os.environ['AZURE_OPENAI_API_KEY'],
            azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT'],
            api_version=os.getenv('AZURE_OPENAI_API_VERSION', '2024-10-21')
        )
        
        logger.info("🤖 Generating fixes with Azure OpenAI...")
        
        response = client.chat.completions.create(
            model=os.environ['AZURE_OPENAI_DEPLOYMENT'],
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert OpenAPI 3.0.1 security architect. You ONLY return valid YAML specifications with NO additional text, explanations, or markdown. You start your response with 'openapi: 3.0.1' and output pure YAML."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.05,  # Low temperature for consistent fixes
            max_tokens=16000  # INCREASED from 12000 to handle larger specs
        )
        
        fixed_yaml = response.choices[0].message.content.strip()
        
        # Clean up any markdown artifacts
        if fixed_yaml.startswith('```'):
            lines = fixed_yaml.split('\n')
            # Remove first line if it's ```yaml or ``` and last line if it's ```
            if lines[0].startswith('```'):
                lines = lines[1:]
            if lines and lines[-1].strip() == '```':
                lines = lines[:-1]
            fixed_yaml = '\n'.join(lines).strip()
        
        # Remove any remaining markdown
        fixed_yaml = fixed_yaml.replace('```yaml', '').replace('```', '').strip()
        
        logger.info("✅ Fixes generated successfully")
        return fixed_yaml
        
    except ImportError:
        logger.error("❌ openai package not installed. Install with: pip install openai")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Azure OpenAI error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

def validate_yaml(yaml_text: str) -> Dict[str, Any]:
    """Validate and parse YAML"""
    try:
        spec = yaml.safe_load(yaml_text)
        logger.info("✅ Fixed YAML is valid")
        return spec
    except yaml.YAMLError as e:
        logger.error(f"❌ Generated YAML is invalid: {e}")
        logger.error("First 500 chars of generated output:")
        logger.error(yaml_text[:500])
        raise

def apply_deterministic_fixes(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Apply deterministic security fixes - IMPROVED"""
    logger.info("🔧 Applying deterministic security fixes...")
    
    # Ensure OpenAPI version
    if 'openapi' not in spec:
        spec['openapi'] = '3.0.1'
    
    # Ensure HTTPS servers
    if 'servers' not in spec or not spec['servers']:
        logger.warning("⚠️ No servers defined, using default HTTPS server")
        spec['servers'] = [{'url': 'https://api.example.com/v1'}]
    else:
        for server in spec['servers']:
            if 'url' in server and server['url'].startswith('http://'):
                logger.warning(f"⚠️ Converting HTTP to HTTPS: {server['url']}")
                server['url'] = 'https://' + server['url'][7:]
    
    # Ensure components section
    if 'components' not in spec:
        spec['components'] = {}
    
    # Remove insecure apiKeyQuery if present
    if 'securitySchemes' in spec['components']:
        if 'apiKeyQuery' in spec['components']['securitySchemes']:
            logger.info("🔒 Removing insecure apiKeyQuery security scheme")
            del spec['components']['securitySchemes']['apiKeyQuery']
    
    # Remove apiKeyQuery from global security
    if 'security' in spec:
        spec['security'] = [s for s in spec['security'] if 'apiKeyQuery' not in s]
    
    # Ensure proper error response schema exists
    if 'schemas' not in spec['components']:
        spec['components']['schemas'] = {}
    
    if 'ErrorResponse' not in spec['components']['schemas']:
        spec['components']['schemas']['ErrorResponse'] = {
            'type': 'object',
            'required': ['error'],
            'properties': {
                'error': {
                    'type': 'object',
                    'required': ['code', 'message', 'timestamp'],
                    'properties': {
                        'code': {
                            'type': 'string',
                            'maxLength': 100,
                            'description': 'Error code'
                        },
                        'message': {
                            'type': 'string',
                            'maxLength': 500,
                            'description': 'Error message'
                        },
                        'timestamp': {
                            'type': 'string',
                            'format': 'date-time',
                            'description': 'Error timestamp'
                        },
                        'details': {
                            'type': 'string',
                            'maxLength': 1000,
                            'description': 'Additional details'
                        }
                    }
                }
            }
        }
    
    # Ensure info section
    if 'info' not in spec:
        spec['info'] = {'title': 'API', 'version': '1.0'}
    
    if 'contact' not in spec['info']:
        spec['info']['contact'] = {
            'name': 'API Support',
            'email': 'api-support@example.com'
        }
    
    logger.info("✅ Deterministic fixes applied")
    return spec

def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Fix OpenAPI specs using 42Crunch VSCode Extension JSON report',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Workflow:
  1. Generate API spec with LLM
  2. Open in VSCode → Right-click → "42Crunch: Security Audit"
  3. Export report: Panel → Export → JSON → Save as report.json
  4. Run: python autofix_from_reports.py api-spec.yaml report.json
  5. Get fixed spec: api-spec-fixed.yaml

Environment Variables Required:
  AZURE_OPENAI_API_KEY      - Your Azure OpenAI API key
  AZURE_OPENAI_ENDPOINT     - Your Azure OpenAI endpoint URL
  AZURE_OPENAI_DEPLOYMENT   - Your Azure OpenAI deployment name
        '''
    )
    
    parser.add_argument('spec_file', help='Path to OpenAPI YAML file')
    parser.add_argument('report_file', help='Path to 42Crunch JSON report (exported from VSCode)')
    parser.add_argument('-o', '--output', default=None, help='Output file path (default: {spec_file}-fixed.yaml)')
    parser.add_argument('--no-llm', action='store_true', help='Skip LLM fixes, apply only deterministic fixes')
    
    args = parser.parse_args()
    
    # Set default output path
    if args.output is None:
        base = args.spec_file.replace('.yaml', '').replace('.yml', '')
        args.output = f"{base}-fixed.yaml"
    
    logger.info("🚀 Starting OpenAPI auto-fix process")
    logger.info(f"📄 Input spec: {args.spec_file}")
    logger.info(f"📊 42Crunch report: {args.report_file}")
    logger.info(f"💾 Output: {args.output}")
    
    # Load files
    report = load_json_report(args.report_file)
    spec_dict, spec_text = load_openapi_spec(args.spec_file)
    
    # Extract scores and issues
    global_score, security_score, data_validation = extract_security_score(report)
    issues = extract_issues(report)
    
    if not issues:
        logger.warning("⚠️ No issues found in report. The spec might already be good, or the report format is unexpected.")
        logger.info("Applying deterministic fixes anyway...")
    
    # Decide on fix strategy
    if args.no_llm or not issues:
        logger.info("🔧 Using deterministic fixes only")
        fixed_spec = apply_deterministic_fixes(spec_dict)
        fixed_yaml = yaml.dump(fixed_spec, sort_keys=False, allow_unicode=True, default_flow_style=False)
    else:
        # Build prompt and get LLM fixes
        prompt = build_fix_prompt(spec_text, report, issues, global_score, security_score, data_validation)
        fixed_yaml = fix_with_azure_openai(prompt)
        
        # Validate the fixed YAML
        fixed_spec = validate_yaml(fixed_yaml)
        
        # Apply additional deterministic fixes as safety net
        fixed_spec = apply_deterministic_fixes(fixed_spec)
        fixed_yaml = yaml.dump(fixed_spec, sort_keys=False, allow_unicode=True, default_flow_style=False)
    
    # Save output
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(fixed_yaml)
    
    logger.info(f"✅ Fixed specification saved to: {args.output}")
    logger.info("")
    logger.info("📋 Next Steps:")
    logger.info("  1. Open the fixed spec in VSCode")
    logger.info("  2. Run '42Crunch: Security Audit' again")
    logger.info("  3. Check if scores improved")
    logger.info("  4. If needed, export new report and re-run this script")
    logger.info("")
    logger.info(f"🎯 Target: Global Score 80+, Security 75+, Data Validation 75+")

if __name__ == '__main__':
    main()