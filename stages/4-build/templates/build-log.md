---
repo: {{relative product subfolder or absolute local Git checkout}}
commit: {{full clean Git commit, or "in this folder"}}
verify: {{the command that proves it works}}
verdict: {{pass | fix}}
---
# Build log: {{name}}

## Built
| Item | Result | Notes |
|---|---|---|
| {{p01}} | {{done}} | {{...}} |

## Verify output
```
{{last lines of the command's output}}
```

## Different from the spec
{{Each change and who approved it, or "Nothing"}}

## Known limits
{{...}}
