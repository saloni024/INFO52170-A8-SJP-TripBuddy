# Sprint Review Notes

## Sprint 1 Review
- **Completed:** US1 (create trip), US2 (edit trip), US3 (delete trip), US4 (view all trips),
  US5 (daily itinerary), US6 (trip budget tracking), US7 (packing checklist). Repository set up
  with feature-branch workflow and --no-ff merges. GitHub Actions CI/CD pipeline running flake8
  and pytest on every push, including at least one failing run (lint error) that was fixed and
  re-run successfully.
- **Not completed:** Restaurant and food-expense features were intentionally deferred to Sprint 2
  per the sprint plan. Dashboard view (US13) also deferred since it depends on restaurant/food
  data from Sprint 2.
- **Demo feedback:** Core CRUD flow for trips was clear and easy to use. Budget page was
  well-received; feedback suggested adding a visual progress bar for budget usage, which was
  carried into Sprint 2 (implemented on the food-budget page).

## Sprint 2 Review
- **Completed:** US8 (add restaurants), US9 (record food expenses), US10 (rate restaurants),
  US11 (filter restaurants by cuisine), US12 (total food spending vs. budget), US13 (dashboard).
  Application containerized with Docker and deployed to an AWS EC2 instance, accessible via
  public IP with a locked-down security group (ports 80 and 22 only).
- **Not completed:** No stories were dropped; all 13 backlog items were delivered by the end
  of Sprint 2. Minor polish items (e.g., sorting restaurants by rating) were noted as possible
  future backlog additions but not required for this assignment.
- **Demo feedback:** Cuisine filter and star-rating system worked well in the live demo.
  Feedback noted the dashboard gives a genuinely useful at-a-glance view of budget and
  restaurant status across trips.

# Sprint Retrospective

|  | Sprint 1 | Sprint 2 |
|---|---|---|
| What went well | Feature-branch workflow with --no-ff merges kept history clean and easy to follow. CI/CD pipeline caught a real lint error before it reached main. | Docker build was smooth on the first attempt since dependencies were already locked in requirements.txt. Reusing the Sprint 1 route/template pattern made Sprint 2 features faster to build. |
| What to improve | Some commits were larger than ideal — could break work into smaller, more frequent commits per story. | AWS security group configuration took longer than expected due to double-checking port rules; should document the exact rules needed ahead of time next time. |
| Action items | Write pytest tests alongside each feature instead of batching them at the end of the sprint. | Add a short deployment runbook (documented commands) so redeploying after code changes is faster; consider automating image build via CI in a future iteration. |
