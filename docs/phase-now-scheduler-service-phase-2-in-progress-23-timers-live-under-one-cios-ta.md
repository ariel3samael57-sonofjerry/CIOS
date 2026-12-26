# Phase Now Scheduler Service Phase 2 In Progress 23 Timers Live Under One Cios Ta

<!-- drafted by the CIOS dev queue (job #527, model tier mid); merged on green CI, reported -->
## Phase now: Scheduler service - Phase2 in progress - 23 timers live under onecios.target

The next step is to consolidate the 23 active timers (Grok13+Muse10) into a singlecios.target unit that the init system can manage atomically. The design will:

1. Define a newcios.targetnamedscheduler.servicethat declares **Wants** for each timer unit (e.g.,gios-timer-01.timer,muse-timer-10.timer). The target will also include a **Before=multi-user.target** ordering to guarantee early start.

2. Convert the existing crontab entries into native systemd timer units:
   - **@reboot start-paper** becomesstart-paper.servicewith a **WantedBy=cios.target** and a matchingstart-paper.timertriggered on boot.
   - **evolve 02:15** becomesevolve.timerwith a **OnCalendar=*-*-* 02:15:00** specification.
   - The remaining "h..." entry will be similarly expressed as a timer with an appropriateOnCalendarorOnBootSecexpression.

3. Add a lightweight watchdog service that monitors the health of thescheduler.servicetarget. It will query the status of each timer viasystemctl is-activeand log any failures to the kernel journal. On detection of a failure, the watchdog will issue a **systemctl restart** for the offending timer, keeping the overall system in a known good state.

4. Introduce a unit test harness that boots a QEMU VM with the new target, verifies that all 23 timers become active, and checks that the watchdog logs no errors over a simulated 24-hour period. The test suite runs in the CI pipeline under the "test" job, ensuring repeatable, paper-trading validation without touching real network ports or instance types.

5. Document the migration steps in the CIOS wiki, including the exact unit file snippets and the test harness commands, so reviewers can reproduce the changes locally before the scheduled merge after 2026-12-0106:00ET.
