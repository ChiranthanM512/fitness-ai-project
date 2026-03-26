# Lessons Learned

## Workflow
- [x] **2026-03-26**: Initialized workflow orchestration:
    - Planning mode for 3+ steps.
    - `tasks/todo.md` for tracking.
    - `tasks/lessons.md` for persistence of lessons.
    - Subagents for parallel research.
    - Verification focus.
- [x] **2026-03-26**: Bug Fix - Resolved `NameError: USE_MYSQL is not defined`.
    - Lesson: When refactoring large blocks of code (like `app.py`), ensure all global configuration flags used in the `if __name__ == '__main__':` block are preserved or properly handled.
