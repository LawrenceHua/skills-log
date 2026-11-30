---
name: ephemeral-gpu-lease
description: Run rented GPU jobs as time-limited leases with a spend check before launch, one box per job, an external reaper for expired instances and provider-confirmed termination before the job counts as done.
---

# Ephemeral GPU lease

A rented GPU left running keeps charging. An agent that launched it may crash, lose its context or simply forget. Treat each instance as a lease that ends unless something is wrong, and let a separate process enforce that.

## 1. Check that you need it

CPU-only work, and work that fits hardware you already own, stays there.

## 2. Check money and permission first

- Get explicit approval or confirm a standing rule that covers this spend.
- Read today's and total spend against the caps. If it cannot be read, do not launch.
- Compute the worst case: hourly price times maximum hours, plus storage and transfer. Add it to current spend and to the worst case of other open leases. If any cap would be exceeded, queue the job and ask.
- Provider usage figures can lag, so keep your own running record too.

## 3. Write a job record

One entry per job: id, owner, instance type, maximum hours, budget, inputs, expected outputs and the evidence that proves success. Do not put secrets, customer data or production credentials on a rented box.

## 4. Launch through one wrapper

All launches go through a single command, such as `launch <type> <hours>`. It must:

1. Check the caps again under a lock, so two launches cannot both use the last of the budget.
2. Write the lease with its expiry **before** calling the provider.
3. Tag the instance with the job id where the provider supports it.
4. Save the instance id. If the launch call times out, list instances and reconcile before retrying.

Give the launch credential only to the component that launches. Agents submit jobs; they do not read the API or SSH key.

Pick the cheapest type that fits the memory and runtime needs. Move up only on evidence. If a type is out of capacity, requeue or get approval for a changed worst case; do not silently launch something more expensive.

## 5. Enforce expiry from outside

Run a reaper every few minutes on a machine other than the rented box. It lists instances **from the provider** and terminates those whose lease has expired.

- Do not rely only on a timer inside the box, or on the agent's cleanup step.
- Shutting down the operating system may not stop billing. Use the provider's terminate action and check what it stops. Disks, snapshots and reserved addresses may keep charging.
- Alert on an instance with no lease record. Decide in advance whether the reaper may terminate it; on a shared account it may belong to someone else.
- An authentication failure or API error means the instance list is unknown. "Nothing to reap" must never be the result of a failed query. After a key rotation, run one authenticated listing and confirm it works.
- Monitor the reaper itself, including whether its host sleeps.

Test it with a short lease on the cheapest instance, or a fake provider, before trusting it.

## 6. Finish

1. Copy results off the box and verify them (size, checksum or a test).
2. Terminate as soon as the job ends. One box per job; none left idle overnight.
3. Confirm with an authenticated provider listing that the instance is terminated. An accepted request is not confirmation.
4. Check for leftover billable resources. Delete only what this job created.
5. Record job id, instance type, hours, estimated cost and later the billed cost.

The job is done only when the verified evidence is back **and** termination is confirmed. If results cannot be copied before expiry, ask for an extension within the caps instead of quietly removing the lease.

## Never

- Never launch around the wrapper.
- Never exceed a spend cap because a job's own budget allows more.
- Never report zero running instances from an unauthenticated or failed query.

## When to use

- An agent or script needs a cloud GPU for rendering, evaluation or training.
- Designing automatic teardown for pay-by-the-hour machines.

## How to use

1. Copy the `ephemeral-gpu-lease` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the ephemeral-gpu-lease skill to plan this evaluation run. Show the worst-case cost and wait before launching."
   - "Use ephemeral-gpu-lease to review our teardown script. What happens if the agent dies or the API key is rotated?"
