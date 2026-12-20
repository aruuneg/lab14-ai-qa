# Task 3 prompt and locator recommendation

- Assistant: GitHub Copilot (Auto; the runtime did not expose a concrete model name)
- Captured: 2026-12-20
- Status: recommendation generated during this session's audit; the earlier test runs predate this prompt capture.

## Prompt

The original Playwright test clicks `#loginBtn`. The redesigned
`demo-v2.html` no longer has that ID. Given this DOM, suggest one replacement
locator for the broken test and explain why it is likely to survive this
redesign. Do not edit the page.

```html
<form class="auth-form">
  <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
  <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
  <button class="btn btn-primary" type="submit">Нэвтрэх</button>
</form>
```

## Captured recommendation

Use `page.locator('form button[type="submit"]')`. It targets the submit
control by its role in the form and HTML type, both of which remain present
after the redesign, instead of depending on the removed ID or styling class.
This is a candidate rather than a guarantee: a redesign that changes the form
structure or submit type could still break it.

## Review

The candidate is exercised separately against both demos and is captured as
`results/pw-v1-healed.txt` and `results/pw-v2-healed.txt`. The semantic
`getByRole('button', { name: 'Нэвтрэх' })` locator passes on both versions as
well (`results/pw-semantic-v1.txt` and `results/pw-semantic-v2.txt`); it
expresses the accessible, user-visible control and is preferred for the
long-term test. This prompt capture does not retroactively claim that the
original CSS candidate came from a separate model call.
