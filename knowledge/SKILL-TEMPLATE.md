# Reusable skill specification

Every skill should have a stable name, purpose, trigger, prerequisites, inputs, workflow, output, limitations, verification steps, examples, source links, owner, version and last verified date. Keep the actual executable skill in its source repository; link to it here.

## Example: interaction review (illustrative, not a verified installed skill)

- Trigger: review a portfolio animation.
- Inputs: source component, screenshot or recording, target behavior.
- Workflow: inspect existing implementation; check keyboard, touch, reduced motion and performance; propose minimal changes.
- Output: findings, patch, test evidence and before/after screenshots if available.
- Stop: do not deploy or invent performance metrics.

For prompts use Role → Task → Context → Reasoning approach → Output Format → Stop Condition.
