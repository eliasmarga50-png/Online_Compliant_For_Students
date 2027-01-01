# Git Branching and Merge Workflow

## 1. Branch Strategy

All modernization work is developed sequentially across 10 feature branches off `main`:

1. `feature/stage-01-foundation`
2. `feature/stage-02-mongodb-backend`
3. `feature/stage-03-authentication`
4. `feature/stage-04-complaint-management`
5. `feature/stage-05-notifications-communication`
6. `feature/stage-06-react-foundation`
7. `feature/stage-07-student-portal`
8. `feature/stage-08-administration-analytics`
9. `feature/stage-09-security-testing`
10. `feature/stage-10-production-readiness`

## 2. Stage Lifecycle Rules

For every stage:
1. Start from a clean `main` branch.
2. Create the stage branch (`git checkout -b feature/stage-XX-...`).
3. Implement the stage scope across **15 meaningful Conventional Commits** (`feat:`, `fix:`, `docs:`, `chore:`, `test:`, `perf:`).
4. Run all relevant tests and linters.
5. Merge locally into `main` using a standard merge (`git checkout main && git merge --no-ff feature/stage-XX-...` or fast-forward/normal merge).
6. Verify the merge, working tree cleanliness, and test suite on `main`.
7. **Do not push** branches or `main` to remote repositories, do not rewrite history, and do not force-push.
