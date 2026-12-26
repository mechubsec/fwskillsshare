# Typing into the ClearPass wizard with QEMU `sendkey`

The wizard renders on the VGA console only (the kernel command line ends with
`console=tty0`, which wins for userspace), so a serial port never shows the
questions. The only way to answer is synthesised key events through the QEMU
monitor. The skill ships no helper program; build the lines from this table.

```bash
printf 'sendkey %s\n' h o s t ret | qm monitor <vmid>   # one key name per argument
echo 'screendump /tmp/<vmid>.ppm' | qm monitor <vmid>   # observe
```

## Mapping a literal string to key names

| Character | Key name |
|---|---|
| lowercase letter, digit | itself (`a`, `7`) |
| uppercase letter | `shift-<lowercase>` (`A` is `shift-a`) |
| space | `spc` |
| `-` `=` `[` `]` `;` `'` `` ` `` `\` `,` `.` `/` | `minus` `equal` `bracket_left` `bracket_right` `semicolon` `apostrophe` `grave_accent` `backslash` `comma` `dot` `slash` |
| `!` `@` `#` `$` `%` `^` `&` `*` `(` `)` | `shift-1` `shift-2` `shift-3` `shift-4` `shift-5` `shift-6` `shift-7` `shift-8` `shift-9` `shift-0` |
| `_` `+` `{` `}` | `shift-minus` `shift-equal` `shift-bracket_left` `shift-bracket_right` |
| `:` `"` `~` `\|` | `shift-semicolon` `shift-apostrophe` `shift-grave_accent` `shift-backslash` |
| `<` `>` `?` | `shift-comma` `shift-dot` `shift-slash` |
| Enter, Escape, Tab | `ret`, `esc`, `tab` |

Example: `192.168.1.5/24` is `1 9 2 dot 1 6 8 dot 1 dot 5 slash 2 4`, so
`printf 'sendkey %s\n' 1 9 2 dot 1 6 8 dot 1 dot 5 slash 2 4 | qm monitor <vmid>`.
A character not in the table has no mapping; stop rather than guess.

## Rules

- **Screenshot (`screendump`) after every answer.** The 6.14 wizard's question
  set differs from the installation guide's, so a pre-baked answer list desyncs
  and every later answer lands in the wrong field.
- **The agent must not type the cluster/admin password.** Typing it would mean
  the agent sees the secret, and the `sendkey` lines spell it out one key per
  line. The **operator types the password themselves** in the Proxmox noVNC
  console, for the `New Password` and `Confirm Password` fields only. The agent
  resumes after a screenshot shows the wizard advanced past those fields.
- The `appadmin` / `eTIPS123` factory login is a published default, not a
  secret, and may be typed by the agent.
