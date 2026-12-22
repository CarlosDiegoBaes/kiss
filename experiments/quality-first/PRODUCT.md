# Build a complete product

Build **Crewroom**, a polished, useful event-operations workspace for a student club president coordinating several upcoming events. The user needs to see what matters today, know whether each event is ready, organize the work and keep spending under control without using separate spreadsheets and task lists.

Make a real working application, not a landing page, slideshow, static mockup, or a collection of disconnected screens.

- An overview should let the user recognize approaching events, overdue or blocked work, and budget health at a glance. It should lead naturally into action, not just display decorative statistics.
- Let the user create, edit, and archive events with a name, description, venue, date, and stated capacity or attendance goal.
- Each event has tasks with title, accountable person or unassigned state, due date, priority, and a status that can move through todo, in progress, blocked, and done. Let the user create, edit, complete, reopen, and delete tasks. Show what the work state means for event readiness.
- Each event has a spending limit and editable expenses with description, amount, category, and planned or paid status. Show accurate planned, paid, and remaining amounts, including overspending. Clearly distinguish actual expenditure from commitments. Use USD and avoid floating-point rounding errors in displayed totals.
- Provide useful search or filters for events and work, useful empty states, input validation, clear feedback, undo or confirmation for destructive actions, and sensible handling of invalid or missing data.
- Preserve user-created state across reloads. Allow exporting the complete data and importing a previously exported workspace with validation; reject corrupted or incompatible data without losing the current workspace.
- Seed the first launch with realistic example events and work so the experience can be understood without setup. A user should be able to replace the sample information with their own; don't silently restore deleted data on reload.
- Make the interface visually distinctive, coherent, responsive, and accessible. Aim for a professional tool someone would enjoy using every day. Ensure all essential controls are usable with a keyboard and narrow screen; use readable contrast and useful focus feedback.

Use a local, single-user browser app with local persistence and no external accounts, API keys, live payment, cloud resources, or required external services. Choose a suitable stack and design yourself. Keep the implementation maintainable and proportionate; use genuine interactions and state rather than fake buttons or hardcoded successful states. Include clear instructions for launching and testing.

The essential behaviors above must work, but they are not the ceiling for the user experience. Think through the product, explore useful ideas, build, inspect the actual rendered application, and address meaningful shortcomings. Do not introduce unrelated features or services just to appear thorough. Work autonomously within this scope; ask only when a real blocker or required permission prevents progress.
