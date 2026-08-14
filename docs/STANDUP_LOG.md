# Daily Standup Log

## Sprint 1 (Week 12 – Core Trip Management)

| Date | Member | What I did | What I will do | Blockers |
|---|---|---|---|---|
| Aug 3, 2026 | Saloni Prajapati | Set up GitHub repo, wrote README, created Product Backlog with 13 user stories in GitHub Issues | Scaffold Flask app structure and SQLite models for Trip | None |
| Aug 4, 2026 | Saloni Prajapati | Built Trip model and create/edit/delete/view-all routes (US1–US4) on feature branches, merged with --no-ff | Set up GitHub Actions CI/CD workflow (flake8 + pytest) | None |
| Aug 5, 2026 | Saloni Prajapati | Got CI pipeline running; fixed a flake8 line-length failure on feature/create-trip | Build daily itinerary feature (US5) | Pipeline failed once on lint — resolved by reformatting app.py |
| Aug 6, 2026 | Saloni Prajapati | Implemented itinerary (US5) and trip budget tracking (US6) | Build packing checklist (US7) and write pytest tests for Sprint 1 features | None |
| Aug 7, 2026 | Saloni Prajapati | Finished packing checklist (US7), wrote unit tests for all Sprint 1 routes, all passing locally | Prep for Sprint 1 Review and Retrospective | None |

## Sprint 2 (Week 13 – Restaurants, Food Tracking, DevOps)

| Date | Member | What I did | What I will do | Blockers |
|---|---|---|---|---|
| Aug 10, 2026 | Saloni Prajapati | Ran Sprint 2 planning, selected US8–US13; implemented add-restaurant and cuisine filter (US8, US11) | Implement restaurant rating (US10) and food expense tracking (US9) | None |
| Aug 11, 2026 | Saloni Prajapati | Built food expense logging and food-budget comparison (US9, US12) | Build dashboard view aggregating trips, budget, and restaurants (US13) | None |
| Aug 12, 2026 | Saloni Prajapati | Completed dashboard (US13); wrote Dockerfile and docker-compose.yml | Test Docker build/run locally and take screenshots | None |
| Aug 13, 2026 | Saloni Prajapati | Verified app running correctly in Docker container on port 5000 | Launch EC2 instance, configure security group, deploy container | Needed to double-check AWS Learner Lab session hadn't expired |
| Aug 14, 2026 | Saloni Prajapati | Deployed container to EC2, confirmed app reachable via public IP, locked down security group to ports 80/22 | Finalize backlog, standup log, sprint review/retro docs and prep final demo | None |
