#!/usr/bin/env python3
"""
Quick 42Crunch AutoFix Script
Standalone script for fixing OpenAPI specifications based on 42Crunch feedback
"""
import os
import sys
import json
import yaml
import subprocess
import tempfile
from pathlib import Path

def main():
    print("🔧 Quick 42Crunch AutoFix Tool")
    print("=" * 40)
    
    # Check arguments
    if len(sys.argv) < 2:
        print("Usage: python quick_autofix.py <openapi-spec.yaml> [42crunch-report.json]")
        print("")
        print("If no 42Crunch report is provided, the script will attempt to run 42c audit")
        sys.exit(1)
    
    spec_file = sys.argv[1]
    report_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Validate input file
    if not os.path.exists(spec_file):
        print(f"❌ OpenAPI spec file not found: {spec_file}")
        sys.exit(1)
    
    print(f"📄 Input spec: {spec_file}")
    
    # Step 1: Run 42Crunch audit if report not provided
    if not report_file:
        print("🔍 Running 42Crunch audit...")
        
        # Check if 42c CLI is available
        try:
            subprocess.run(["42c", "--version"], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ 42Crunch CLI not found!")
            print("Please install: npm install -g @42crunch/api-security-audit")
            print("Or provide a 42Crunch report JSON file as the second argument")
            sys.exit(1)
        
        # Run audit
        report_file = "42crunch-audit-temp.json"
        try:
            result = subprocess.run([
                "42c", "audit",
                "--format", "json",
                "--output-file", report_file,
                spec_file
            ], capture_output=True, text=True, timeout=120)
            
            if not os.path.exists(report_file):
                print("❌ 42Crunch audit failed to generate report")
                sys.exit(1)
                
            print("✅ 42Crunch audit completed")
            
        except subprocess.TimeoutExpired:
            print("❌ 42Crunch audit timed out")
            sys.exit(1)
    else:
        if not os.path.exists(report_file):
            print(f"❌ 42Crunch report file not found: {report_file}")
            sys.exit(1)
        print(f"📊 Using existing report: {report_file}")
    
    # Step 2: Load and analyze the report
    print("📋 Analyzing 42Crunch report...")
    
    try:
        with open(report_file, 'r') as f:
            audit_data = json.load(f)
    except Exception as e:
        print(f"❌ Failed to load 42Crunch report: {e}")
        sys.exit(1)
    
    score = audit_data.get("score", 0)
    issues = audit_data.get("issues", [])
    
    print(f"📊 Current security score: {score}/100")
    
    # Categorize issues
    critical_issues = [i for i in issues if i.get("severity") == "CRITICAL"]
    high_issues = [i for i in issues if i.get("severity") == "HIGH"]
    medium_issues = [i for i in issues if i.get("severity") == "MEDIUM"]
    
    print(f"🚨 Critical issues: {len(critical_issues)}")
    print(f"⚠️  High issues: {len(high_issues)}")
    print(f"📝 Medium issues: {len(medium_issues)}")
    
    if score >= 80:
        print("✅ Specification already meets target score (80+)")
        return
    
    # Step 3: Apply deterministic fixes
    print("🔧 Applying deterministic security fixes...")
    
    try:
        with open(spec_file, 'r') as f:
            spec = yaml.safe_load(f)
    except Exception as e:
        print(f"❌ Failed to load OpenAPI spec: {e}")
        sys.exit(1)
    
    # Apply fixes
    spec = apply_deterministic_fixes(spec)
    
    # Save fixed specification
    output_file = spec_file.replace('.yaml', '-fixed.yaml').replace('.yml', '-fixed.yml')
    
    try:
        with open(output_file, 'w') as f:
            yaml.dump(spec, f, sort_keys=False, allow_unicode=True, default_flow_style=False)
        print(f"✅ Fixed specification saved: {output_file}")
    except Exception as e:
        print(f"❌ Failed to save fixed specification: {e}")
        sys.exit(1)
    
    # Step 4: Re-audit if possible
    print("🔍 Re-auditing fixed specification...")
    
    final_report = "42crunch-final-audit.json"
    try:
        subprocess.run([
            "42c", "audit",
            "--format", "json", 
            "--output-file", final_report,
            output_file
        ], capture_output=True, text=True, timeout=120)
        
        if os.path.exists(final_report):
            with open(final_report, 'r') as f:
                final_audit = json.load(f)
            
            final_score = final_audit.get("score", 0)
            improvement = final_score - score
            
            print(f"📈 Final security score: {final_score}/100 (+{improvement})")
            
            if final_score >= 80:
                print("🎉 Target score achieved!")
            else:
                print("⚠️  Target score not reached. Consider manual review.")
                
    except Exception:
        print("⚠️  Could not re-audit. Please run 42Crunch audit on the fixed file manually.")
    
    # Summary
    print("")
    print("📋 Summary:")
    print(f"   📄 Original spec: {spec_file}")
    print(f"   📄 Fixed spec: {output_file}")
    print(f"   📊 Score improvement: {score} → {final_score if 'final_score' in locals() else 'unknown'}")
    print("")
    print("💡 Next steps:")
    print("   1. Review the fixed specification")
    print("   2. Test with your API implementation")
    print("   3. Generate documentation if satisfied")

def apply_deterministic_fixes(spec):
    """Apply deterministic security fixes to OpenAPI specification"""
    
    # Ensure OpenAPI version
    if spec.get("openapi") not in ("3.0.0", "3.0.1", "3.0.2", "3.0.3"):
        spec["openapi"] = "3.0.3"
    
    # Ensure HTTPS servers
    servers = spec.get("servers") or []
    if not servers:
        spec["servers"] = [{"url": "https://api.example.corp/v1"}]
    else:
        for server in servers:
            if "url" in server and isinstance(server["url"], str):
                if server["url"].startswith("http://"):
                    server["url"] = "https://" + server["url"][7:]
    
    # Ensure security schemes
    components = spec.setdefault("components", {})
    security_schemes = components.setdefault("securitySchemes", {})
    
    # Add API Key authentication
    security_schemes.setdefault("apiKeyAuth", {
        "type": "apiKey",
        "in": "header",
        "name": "X-API-Key",
        "description": "API key for authentication"
    })
    
    # Add OAuth2 authentication
    security_schemes.setdefault("oauth2Auth", {
        "type": "oauth2",
        "description": "OAuth2 authentication",
        "flows": {
            "authorizationCode": {
                "authorizationUrl": "https://auth.example.corp/oauth/authorize",
                "tokenUrl": "https://auth.example.corp/oauth/token",
                "scopes": {
                    "read": "Read access",
                    "write": "Write access",
                    "admin": "Administrative access"
                }
            }
        }
    })
    
    # Apply global security
    spec.setdefault("security", [
        {"apiKeyAuth": []},
        {"oauth2Auth": ["read"]}
    ])
    
    # Ensure error schema
    schemas = components.setdefault("schemas", {})
    schemas.setdefault("Error", {
        "type": "object",
        "required": ["code", "message"],
        "properties": {
            "code": {"type": "string", "description": "Error code"},
            "message": {"type": "string", "description": "Error message"},
            "details": {"type": "object", "description": "Additional error details"}
        },
        "example": {
            "code": "VALIDATION_ERROR",
            "message": "Invalid request parameters",
            "details": {}
        }
    })
    
    # Add rate limiting schema
    schemas.setdefault("RateLimitError", {
        "type": "object",
        "required": ["code", "message", "retry_after"],
        "properties": {
            "code": {"type": "string", "example": "RATE_LIMIT_EXCEEDED"},
            "message": {"type": "string", "example": "Rate limit exceeded"},
            "retry_after": {"type": "integer", "example": 60}
        }
    })
    
    # Fix operations
    for path, operations in (spec.get("paths") or {}).items():
        for method, operation in (operations or {}).items():
            if isinstance(operation, dict):
                responses = operation.setdefault("responses", {})
                
                # Add standard error responses
                responses.setdefault("400", {
                    "description": "Bad Request - Invalid request parameters",
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/Error"}
                        }
                    }
                })
                
                responses.setdefault("401", {
                    "description": "Unauthorized - Invalid or missing authentication",
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/Error"}
                        }
                    }
                })
                
                responses.setdefault("429", {
                    "description": "Too Many Requests - Rate limit exceeded",
                    "headers": {
                        "X-RateLimit-Limit": {
                            "description": "Request limit per time window",
                            "schema": {"type": "integer"}
                        },
                        "X-RateLimit-Remaining": {
                            "description": "Remaining requests in current window",
                            "schema": {"type": "integer"}
                        }
                    },
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/RateLimitError"}
                        }
                    }
                })
                
                responses.setdefault("500", {
                    "description": "Internal Server Error",
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/Error"}
                        }
                    }
                })
                
                # Ensure operation has required fields
                operation.setdefault("description", f"{method.upper()} operation for {path}")
                operation.setdefault("operationId", f"{method}_{path.replace('/', '_').replace('{', '').replace('}', '')}")
                operation.setdefault("tags", [path.split('/')[1] if len(path.split('/')) > 1 else "default"])
                
                # Add security to operation if not present
                if "security" not in operation:
                    operation["security"] = [{"apiKeyAuth": []}]
    
    # Ensure info section has required fields
    info = spec.setdefault("info", {})
    info.setdefault("description", "API specification generated with security best practices")
    info.setdefault("contact", {
        "name": "API Support",
        "email": "api-support@example.corp"
    })
    info.setdefault("license", {
        "name": "Proprietary"
    })
    
    return spec

if __name__ == "__main__":
    main()