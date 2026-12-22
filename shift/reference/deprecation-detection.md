# Deprecation Detection

## Signals of Deprecated Libraries
- No commits in 12+ months
- Open issues without responses
- "Deprecated" in README
- Archived repository
- Major version behind (e.g., React 16 when 19 exists)

## Multi-Ecosystem Detection Commands

### Python
```bash
pip-audit                          # PyPA official; queries OSV + PyUp Safety DB
pip list --outdated                # All outdated packages
python -W all -c "import <mod>"   # Trigger DeprecationWarning at import time
```

### Go
```bash
govulncheck ./...                  # Google's official Go vulnerability checker
go list -m -u all                  # Show available module upgrades
```

### Java
```bash
./mvnw versions:display-dependency-updates   # Maven: check outdated deps
./gradlew dependencyUpdates                  # Gradle: check outdated deps
```

### Node.js / npm
```bash
npm outdated              # Check for outdated packages
npm audit                 # Security vulnerabilities
npm audit signatures      # Verify registry signatures (supply chain)
npx npm-check -u          # Interactive update
npx depcheck              # Unused dependencies
node --throw-deprecation app.js   # Turn runtime deprecations into failures
```
Note: removed Node.js, Python, Go and Java APIs by version → `reference/deprecated-library-catalog.md`.

### OSV Scanner (language-agnostic)
```bash
osv-scanner scan --lockfile package-lock.json
osv-scanner scan --lockfile requirements.txt
osv-scanner scan --lockfile go.sum
```
Queries the OSV database aggregating NVD, GitHub Advisory, and ecosystem-specific advisories across npm, PyPI, Go modules, Cargo, Maven, and more.
