### Get all Code

```bash
find . \( -path "_/._" -o -path "_/venv" -o -path "_/**pycache**" \) -prune -o
-name "\*.py" ! -name "all_code.py" -exec awk 'FNR==1{print "\n#
==================== " FILENAME " ====================\n"}1' {} + > outputs/all_code.py
```

### Get All Code Jacob

```bash
find . \( -path "*/.*" -o -path "*/venv" -o -path "*/__pycache__" \) -prune -o -name "*.py" ! -name "outputs/all_code.py" -print0 | while IFS= read -r -d '' file; do
    if git log --format="%an %ae" -- "$file" | grep -iqE "Jacob Levy|jacob\.levy@stfc\.ac\.uk"; then
        awk 'FNR==1{print "\n# ==================== " FILENAME " ====================\n"}1' "$file"
    fi
done > all_code.py
```

### Get all git commits

```bash
git log --stat > outputs/gitHistory.txt
```

### Get all issues

```bash
gh issue list --state all --limit 1000 \
 --json number,title,state,author,assignees,labels,createdAt,body \
 --template '{{range .}}#{{.number}} - {{.title}} ({{.state}}) Author:
{{.author.login}}{{if .assignees}} | Assignees: {{range .assignees}}{{.login}}
{{end}}{{end}} Created: {{timeago .createdAt}}{{if .labels}} | Labels:
{{range .labels}}{{.name}} {{end}}{{end}}

# {{.body}}

{{end}}' > outputs/issues.txt
```
