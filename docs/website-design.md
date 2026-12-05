# Website design contract

## Product surface

An analyst workspace for inspecting a retailer's operating performance, changing scenario assumptions, and producing an evidence-backed brief. The first screen is the usable overview. Primary actions: choose a period, inspect the cost bridge, open a scenario, export the brief.

## Direction and reference

The local requirements and shared retail case are the reference: daily analytical work needs quiet hierarchy, consistent figures, and visible assumptions. Use a white navigation rail, pale gray working canvas, graphite text, restrained coral actions, and muted green/red for signed outcomes with text/icons. No external design reference or user data was transmitted.

## Checkable constraints

- Target viewports: 1440x1000 and 390x844.
- KPI figures stay within columns; navigation becomes a drawer on mobile.
- Chart data has a table alternative; performance declines have directional text.
- Import dialog has a name, focus trap, Escape dismissal, and inert background.
- Form inputs have labels and keyboard focus; reduced motion disables transitions.
- Data labels distinguish synthetic, uploaded, and modeled values.

## Content states

Loading: validation disables duplicate submission and shows validating text. Empty: insufficient forecast history explains the minimum requirement. Error: import validation lists actionable row errors and preserves the selected file. Partial: unconfirmed expenses suppress operating profit and scenarios. Success: preview totals and explicit load action precede dataset replacement. Permission: no server/account exists in this slice, so permission-denial UI is not applicable until managed auth is implemented; this is not a tested authorization control.
