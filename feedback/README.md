# feedback/

One file per skill, `feedback/<skill-name>.md`, appended by `python3 scripts/feedback.py log`. It records feedback, workflow challenges, upgrades Claude made, and requests that weren't done (with the reason). Kept outside the skill folders so logging feedback doesn't change a skill's hash. Zach's `/consolidate-workflow` reads these from every user branch.
