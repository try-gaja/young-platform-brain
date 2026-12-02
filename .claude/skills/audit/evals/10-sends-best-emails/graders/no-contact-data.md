---
type: regex
target: { source: file, path: "02-wiki/02-demand-generation/01-context/03-outbound/our-best-emails.md" }
pattern: 'giulia|rossi@|marco@|333 123|1234 5678|acme-logistics'
flags: i
match: "not_contains"
---
