# Security Guidelines

This document outlines security best practices for the Smart Invoice POC project.

## What's Safe to Commit

### ✅ Safe to Commit

- **Code files**: `.py`, `.ts`, `.tsx`, `.js`, `.jsx`, `.json` (configuration only)
- **Documentation**: `.md`, `.txt`, `.yml` (docker-compose.yml is safe)
- **Configuration templates**: Example `.env.example` files
- **Docker files**: `Dockerfile`, `docker-compose.yml`
- **Build scripts**: `setup.sh`, `test_suite.sh`
- **Project structure**: Directory layouts, package manifests

### ❌ Never Commit

- **Environment variables**: `.env`, `.env.local`, `.env.*.local`
- **Secrets**: API keys, passwords, tokens, credentials
- **Private keys**: SSH keys, SSL certificates
- **Dependencies**: `node_modules/`, `venv/`, `__pycache__/`
- **Build artifacts**: `.next/`, `dist/`, `build/`, `*.egg-info/`
- **IDE files**: `.vscode/`, `.idea/` (unless team-shared settings)
- **OS files**: `.DS_Store`, `Thumbs.db`
- **Logs**: `*.log`, `logs/` directory
- **Data files with sensitive info**: Production data, user data
- **Database files**: Local SQLite databases, dumps

## Pre-Commit Checklist

Before committing code, verify:

### 1. No Secrets in Code
- [ ] No hardcoded API keys, passwords, or tokens
- [ ] No credentials in configuration files
- [ ] Environment variables used for sensitive data
- [ ] No `.env` files in commit

**How to check:**
```bash
# Search for common secret patterns
grep -r "password\|secret\|api_key\|token" --include="*.py" --include="*.ts" --include="*.js" ai-service/ frontend/ | grep -v "venv\|node_modules\|.git"

# Check for .env files
find . -name ".env*" -not -path "*/node_modules/*" -not -path "*/venv/*" -not -path "*/.git/*"
```

### 2. .gitignore is Up to Date
- [ ] `.gitignore` includes all sensitive patterns
- [ ] No ignored files are accidentally committed
- [ ] Dependencies directories are ignored

**How to check:**
```bash
# Check what would be committed
git status

# Verify .gitignore is working
git check-ignore -v node_modules/ venv/ .env
```

### 3. No Large Files
- [ ] No binary files > 10MB
- [ ] No dependency directories
- [ ] No build artifacts

**How to check:**
```bash
# Find large files
find . -type f -size +10M -not -path "*/node_modules/*" -not -path "*/venv/*" -not -path "*/.git/*"
```

### 4. Sensitive Data Removed
- [ ] No personal information in test data
- [ ] No production data in examples
- [ ] No real customer/vendor names in mock data

### 5. Code Review Ready
- [ ] Code follows project style guidelines
- [ ] No debug code or console.logs left in
- [ ] Comments don't contain sensitive information

## Environment Variables

### Required Environment Variables

If your code requires environment variables, create a `.env.example` file:

```bash
# .env.example
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

### Using Environment Variables

**Python (FastAPI):**
```python
import os
ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
```

**TypeScript/Next.js:**
```typescript
const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
```

**Docker Compose:**
```yaml
environment:
  - OLLAMA_URL=${OLLAMA_URL:-http://localhost:11434}
```

## Common Security Mistakes to Avoid

### ❌ Don't Do This

```python
# BAD: Hardcoded credentials
API_KEY = "sk-1234567890abcdef"
DATABASE_PASSWORD = "mypassword123"
```

```typescript
// BAD: Secrets in frontend code
const apiKey = "sk-1234567890abcdef";
```

```bash
# BAD: Committing .env file
git add .env
git commit -m "Add config"
```

### ✅ Do This Instead

```python
# GOOD: Use environment variables
import os
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY environment variable is required")
```

```typescript
// GOOD: Use environment variables (public only)
const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
```

```bash
# GOOD: Use .env.example as template
cp .env.example .env
# Edit .env locally (not committed)
# .env is in .gitignore
```

## If You Accidentally Commit Secrets

If you accidentally commit secrets, take immediate action:

1. **Rotate the Secret**: Change the exposed secret immediately
2. **Remove from Git History**: 
   ```bash
   # Remove file from history (use with caution)
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch .env" \
     --prune-empty --tag-name-filter cat -- --all
   
   # Force push (coordinate with team)
   git push origin --force --all
   ```
3. **Notify Team**: Inform team members to update their secrets
4. **Review Access Logs**: Check if secret was accessed

**Note**: For production secrets, consider using a secrets management service.

## Security Best Practices

### 1. Principle of Least Privilege
- Only request minimum required permissions
- Use read-only access when possible
- Separate development and production credentials

### 2. Secure Defaults
- Default to secure configurations
- Require explicit opt-in for insecure features
- Validate all inputs

### 3. Regular Updates
- Keep dependencies updated
- Review security advisories
- Update Docker images regularly

### 4. Code Review
- All code changes should be reviewed
- Pay special attention to security-sensitive areas
- Use automated security scanning tools

## Automated Security Checks

### Pre-Commit Hook (Optional)

Create `.git/hooks/pre-commit`:

```bash
#!/bin/bash
# Check for secrets
if grep -r "password\|secret\|api_key" --include="*.py" --include="*.ts" ai-service/ frontend/ | grep -v "venv\|node_modules"; then
    echo "ERROR: Potential secrets found. Review before committing."
    exit 1
fi

# Check for .env files
if git diff --cached --name-only | grep -q "\.env$"; then
    echo "ERROR: .env file detected. Use .env.example instead."
    exit 1
fi
```

Make it executable:
```bash
chmod +x .git/hooks/pre-commit
```

## Reporting Security Issues

If you discover a security vulnerability:

1. **Do NOT** create a public issue
2. Contact the project maintainers privately
3. Provide details about the vulnerability
4. Allow time for fix before public disclosure

## Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [GitHub Security Best Practices](https://docs.github.com/en/code-security)
- [Docker Security](https://docs.docker.com/engine/security/)

---

**Remember**: When in doubt, don't commit. Ask the team or review this document.

