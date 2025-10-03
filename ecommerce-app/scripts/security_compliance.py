#!/usr/bin/env python3
"""
Security compliance checker for the e-commerce application
"""

import json
import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Check for vulnerable dependencies"""
    print("🔍 Checking dependencies for vulnerabilities...")
    try:
        result = subprocess.run(['safety', 'check', '--json'], 
                              capture_output=True, text=True)
        vulnerabilities = json.loads(result.stdout)
        
        if vulnerabilities:
            print(f"❌ Found {len(vulnerabilities)} vulnerabilities:")
            for vuln in vulnerabilities:
                print(f"  - {vuln.get('package_name')}: {vuln.get('vulnerability_id')}")
            return False
        else:
            print("✅ No dependency vulnerabilities found")
            return True
    except Exception as e:
        print(f"⚠️  Dependency check failed: {e}")
        return False

def check_secrets():
    """Check for accidentally committed secrets"""
    print("🔍 Scanning for secrets in code...")
    try:
        result = subprocess.run(['trufflehog', '--regex', '--entropy=False', 'file://' + os.getcwd()],
                              capture_output=True, text=True)
        if result.returncode != 0 and result.stdout:
            print("❌ Potential secrets found in code")
            return False
        else:
            print("✅ No secrets found in code")
            return True
    except Exception as e:
        print(f"⚠️  Secret scan failed: {e}")
        return False

def check_code_security():
    """Run security-focused code analysis"""
    print("🔍 Running security code analysis...")
    try:
        # Bandit for security issues
        result = subprocess.run(['bandit', '-r', '.', '-f', 'json', '-x', 'tests/,venv/,migrations/'],
                              capture_output=True, text=True)
        issues = json.loads(result.stdout)
        
        high_severity = [i for i in issues.get('results', []) 
                        if i.get('issue_confidence') == 'HIGH']
        
        if high_severity:
            print(f"❌ Found {len(high_severity)} high severity security issues")
            return False
        else:
            print("✅ No high severity security issues found")
            return True
    except Exception as e:
        print(f"⚠️  Security code analysis failed: {e}")
        return False

def check_configuration():
    """Check security configuration"""
    print("🔍 Checking security configuration...")
    issues = []
    
    # Check for hardcoded secrets
    config_files = list(Path('.').glob('**/*.py'))
    sensitive_patterns = ['password', 'secret', 'key', 'token']
    
    for file in config_files:
        if any(part.startswith('.') or part in ['venv', 'migrations'] for part in file.parts):
            continue
            
        try:
            content = file.read_text()
            for pattern in sensitive_patterns:
                if f'"{pattern}"' in content.lower() or f"'{pattern}'" in content.lower():
                    # Basic check for hardcoded values
                    lines = content.split('\n')
                    for i, line in enumerate(lines, 1):
                        if pattern in line.lower() and '=' in line:
                            if any(x in line for x in ['=', ':', 'password', 'secret']):
                                if not any(x in line for x in ['os.environ', 'config', 'getenv']):
                                    issues.append(f"Potential hardcoded secret in {file}:{i}")
        except Exception:
            continue
    
    if issues:
        print("❌ Configuration issues found:")
        for issue in issues[:5]:  # Show first 5 issues
            print(f"  - {issue}")
        return False
    else:
        print("✅ Security configuration looks good")
        return True

def generate_compliance_report():
    """Generate comprehensive compliance report"""
    print("\n" + "="*50)
    print("SECURITY COMPLIANCE REPORT")
    print("="*50)
    
    checks = [
        ("Dependency Security", check_dependencies()),
        ("Secrets Detection", check_secrets()),
        ("Code Security", check_code_security()),
        ("Configuration Security", check_configuration())
    ]
    
    passed = sum(1 for _, result in checks if result)
    total = len(checks)
    
    print(f"\n📊 Compliance Score: {passed}/{total} ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("🎉 All security checks passed!")
        return True
    else:
        print("❌ Some security checks failed. Please review the issues above.")
        return False

if __name__ == "__main__":
    success = generate_compliance_report()
    sys.exit(0 if success else 1)
