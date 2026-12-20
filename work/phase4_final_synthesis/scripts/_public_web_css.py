"""Deterministic zero-CDN CSS compiler (WCAG AA/AAA Light+Dark themes + Tailwind utility subset) for ExploreALS v1.1 public web export."""
from __future__ import annotations

import re

PUBLIC_PREFLIGHT_AND_THEME_CSS = """:root {
  color-scheme: light dark;
  accent-color: var(--primary);
  --background: #f8fafc;
  --content: #eef2f6;
  --card: #ffffff;
  --card-border: #e2e8f0;
  --border: #cbd5e1;
  --foreground: #0f172a;
  --muted-foreground: #475569;
  --primary: #1d4ed8;
  --primary-foreground: #ffffff;
  --link: #1d4ed8;
  --success: #166534;
  --warning: #92400e;
  --error: #b91c1c;
  --hit-bg: #fef08a;
  --tw-ring-color: var(--primary);
  --upd-rel-bg: #f8fafc;
  --upd-rel-open: #f8fafc;
  --upd-rel-hover: #eef2f6;
  --upd-rel-border: #e2e8f0;
  --upd-rel-open-border: #cbd5e1;
  --upd-rel-muted: #475569;
  --upd-rel-chip-bg: #ffffff;
  --upd-rel-open-chip-bg: #ffffff;
  --upd-rel-open-chip-fg: #0f172a;
  --upd-rel-open-chip-border: #64748b;
  --upd-entry-bg: #ffffff;
  --upd-entry-hover: #f3f8ff;
  --upd-entry-hover-bar: #60a5fa;
  --upd-entry-active: #e3efff;
  --upd-entry-active-hover: #d7e7ff;
  --upd-entry-divider: #e2e8f0;
}
[data-theme="light"] {
  color-scheme: light;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --background: #0b1120;
    --content: #172136;
    --card: #111827;
    --card-border: #1e293b;
    --border: #334155;
    --foreground: #f1f5f9;
    --muted-foreground: #94a3b8;
    --primary: #60a5fa;
    --primary-foreground: #08101d;
    --link: #60a5fa;
    --success: #34d399;
    --warning: #fbbf24;
    --error: #f87171;
    --hit-bg: #713f12;
    --tw-ring-color: var(--primary);
    --upd-rel-bg: #1c2432;
    --upd-rel-open: #263142;
    --upd-rel-hover: #324056;
    --upd-rel-border: #364357;
    --upd-rel-open-border: #52637d;
    --upd-rel-muted: #cbd5e1;
    --upd-rel-chip-bg: #0f172a;
    --upd-rel-open-chip-bg: #e2e8f0;
    --upd-rel-open-chip-fg: #0f172a;
    --upd-rel-open-chip-border: #e2e8f0;
    --upd-entry-bg: #0b1120;
    --upd-entry-hover: #14233d;
    --upd-entry-hover-bar: #93c5fd;
    --upd-entry-active: #19355e;
    --upd-entry-active-hover: #1f4070;
    --upd-entry-divider: #243044;
  }
}
[data-theme="dark"] {
  color-scheme: dark;
  --background: #0b1120;
  --content: #172136;
  --card: #111827;
  --card-border: #1e293b;
  --border: #334155;
  --foreground: #f1f5f9;
  --muted-foreground: #94a3b8;
  --primary: #60a5fa;
  --primary-foreground: #08101d;
  --link: #60a5fa;
  --success: #34d399;
  --warning: #fbbf24;
  --error: #f87171;
  --hit-bg: #713f12;
  --tw-ring-color: var(--primary);
  --upd-rel-bg: #1c2432;
  --upd-rel-open: #263142;
  --upd-rel-hover: #324056;
  --upd-rel-border: #364357;
  --upd-rel-open-border: #52637d;
  --upd-rel-muted: #cbd5e1;
  --upd-rel-chip-bg: #0f172a;
  --upd-rel-open-chip-bg: #e2e8f0;
  --upd-rel-open-chip-fg: #0f172a;
  --upd-rel-open-chip-border: #e2e8f0;
  --upd-entry-bg: #0b1120;
  --upd-entry-hover: #14233d;
  --upd-entry-hover-bar: #93c5fd;
  --upd-entry-active: #19355e;
  --upd-entry-active-hover: #1f4070;
  --upd-entry-divider: #243044;
}
*, *::before, *::after { box-sizing: border-box; border-width: 0; border-style: solid; border-color: var(--border); }
html { scrollbar-gutter: stable; container-type: scroll-state; line-height: 1.5; -webkit-text-size-adjust: 100%; font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }
body { margin: 0; line-height: inherit; font-size-adjust: from-font; }
@supports not (font-size-adjust: from-font) {
  .font-mono { font-size: 0.96em; }
}
h1, h2, h3, h4, p, ul, ol { margin: 0; }
h1, h2, h3, h4 { font-size: inherit; font-weight: inherit; }
h1, h2, h3 { text-wrap: balance; }
#d-content p, #p-detail p, #upd-detail p, #rep-detail p, #tr-detail p { text-wrap: pretty; }
ul, ol { padding: 0; list-style: none; }
a { color: inherit; text-decoration: inherit; }
abbr[title] { text-decoration: underline dotted var(--muted-foreground); text-decoration-color: color-mix(in srgb, var(--muted-foreground) 42%, transparent); text-underline-offset: 2px; transition: text-decoration-color 150ms; cursor: help; }
abbr[title]:hover, abbr[title]:focus { text-decoration-color: var(--primary); }
kbd { display: inline-block; padding: 0.08rem 0.35rem; font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace; font-size: 0.72rem; line-height: 1.3; color: var(--foreground); background: var(--background); border: 1px solid var(--border); border-radius: 0.25rem; }
mark.upd-hit { background-color: var(--hit-bg); color: var(--foreground); border-radius: 2px; padding: 0 2px; }
b, strong { font-weight: 600; }
button, input, select { font: inherit; color: inherit; margin: 0; padding: 0; background-color: transparent; }
button, select { text-transform: none; }
select { max-width: 100%; }
input::placeholder { color: var(--muted-foreground); opacity: 0.85; }
:focus-visible { outline: 2px solid var(--primary); outline-offset: 2px; }
.sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; border: 0; }
.sr-skip { position: fixed; left: 12px; top: 12px; z-index: 60; transform: translateY(-200%); background: var(--primary); color: var(--primary-foreground); padding: 8px 14px; border-radius: 6px; font-weight: 600; border: 2px solid var(--foreground); text-decoration: none; }
.sr-skip:focus { transform: translateY(0); outline: 3px solid var(--primary); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition-duration: 0.01ms; animation-duration: 0.01ms; scroll-behavior: auto; }
}
@media (prefers-contrast: more) {
  button, input, select, details { border-width: 2px; }
  :focus-visible { outline: 3px solid var(--primary); outline-offset: 2px; }
}
@media (forced-colors: active) {
  button, input, select, .tab-btn, .kpi-btn { border: 1px solid ButtonBorder; }
  [role="tab"][aria-selected="true"], [aria-pressed="true"] { border: 2px solid Highlight; outline: 2px solid Highlight; outline-offset: -2px; }
  :focus-visible { outline: 3px solid Highlight; outline-offset: 2px; }
}
details > summary.flex::-webkit-details-marker { display: none; }
details > summary.flex > span:first-child::before { content: "\\25B8\\00A0"; }
details[open] > summary.flex > span:first-child::before { content: "\\25BE\\00A0"; }
table { border-collapse: collapse; width:100%; text-indent: 0; border-color: inherit; }
th, td { padding: 6px 8px; vertical-align: top; }
input[type="range"] { accent-color: var(--primary); cursor: pointer; }
svg { display: block; vertical-align: middle; }
.gate-clamp[data-clamped="true"] { position: relative; max-block-size: 7.25rem; overflow: clip; mask-image: linear-gradient(to top, transparent, black 2.5lh); }
[id^="sec-"], :target { scroll-margin-top: 6.75rem; }
::highlight(search-results) { background-color: var(--hit-bg); color: var(--foreground); text-decoration: underline; text-decoration-color: var(--primary); text-underline-offset: 2px; }
#reading-progress { position: fixed; inset-block-start: 0; inset-inline-start: 0; inline-size: 100%; block-size: 3px; z-index: 70; background: var(--primary); pointer-events: none; transform-origin: 0 50%; transform: scaleX(0); }
@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: scroll()) {
    @keyframes mwg-reading-progress { from { transform: scaleX(0); } to { transform: scaleX(1); } }
    #reading-progress { animation: mwg-reading-progress auto linear; animation-timeline: scroll(root block); }
  }
}
@media (prefers-reduced-motion: reduce) {
  #reading-progress { display: none; }
}
.sec-toc { scroll-target-group: auto; background: var(--card); border: 1px solid var(--border); border-radius: 0.5rem; padding: 0.4rem 0.55rem; box-shadow: 0 1px 2px 0 rgba(0,0,0,0.06); flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch; }
@media (min-width: 768px) { .sec-toc { flex-wrap: wrap; overflow-x: visible; } }
@media (min-width: 1024px) { .sec-toc { position: sticky; top: 0; z-index: 15; box-shadow: 0 -10px 0 0 var(--background), 0 1px 2px 0 rgba(0,0,0,0.06); } }
.sec-toc a { display: inline-block; padding: 0.12rem 0.36rem; border-radius: 0.25rem; border: 1px solid var(--border); color: var(--link); text-decoration: none; white-space: nowrap; flex-shrink: 0; font-size: 0.72rem; }
@media print { body aside, body .sec-toc, body .auto-hide-bar, body [data-print-page], body .no-print { display: none; } body.p-4 { padding: 0; } }
.sec-toc a:hover { border-color: var(--primary); }
.sec-toc a:is(:target-current, .target-current) { background-color: var(--primary); color: var(--primary-foreground); border-color: var(--primary); font-weight: 600; text-decoration: underline; text-underline-offset: 2px; }
.auto-hide-bar { transition: transform 180ms ease; }
@container scroll-state((scrolled: bottom) and (scrollable: top)) {
  .auto-hide-bar:not(:focus-within) { transform: translateY(-140%); }
}
.auto-hide-bar.is-hidden:not(:focus-within) { transform: translateY(-140%); }
[popover].mwg-hc, [popover].mwg-pop { color: var(--foreground); background: var(--card); border: 1px solid var(--border); border-radius: 0.5rem; box-shadow: 0 8px 24px -4px rgba(0,0,0,0.22); max-inline-size: min(24rem, calc(100vw - 1.5rem)); padding: 0; overflow: visible; }
[popover].mwg-hc { max-inline-size: min(27rem, calc(100vw - 1.5rem)); }
[popover].mwg-hc { opacity: 0; transform: translateY(-4px); }
[popover].mwg-hc:popover-open { opacity: 1; transform: translateY(0); }
@starting-style {
  [popover].mwg-hc:popover-open { opacity: 0; transform: translateY(-4px); }
}
@media (prefers-reduced-motion: no-preference) {
  [popover].mwg-hc { transition: opacity 150ms ease, transform 150ms ease, display 150ms ease, overlay 150ms ease; transition-behavior: allow-discrete; }
}
@supports (position-area: block-start) {
  [popover].mwg-hc { position: fixed; position-anchor: --mwg-anchor; inset: auto; margin: 0.25rem 0; position-area: block-start; position-try-fallbacks: flip-block, flip-inline, flip-block flip-inline; container-type: anchored; }
  [popover].mwg-pop { position: fixed; inset: auto; margin: 0.35rem 0; position-area: block-end span-inline-start; position-try-fallbacks: flip-inline, flip-block, flip-block flip-inline; }
}
.mwg-tip-inner { position: relative; padding: 0.5rem 0.65rem; font-size: 0.75rem; line-height: 1.45; }
@supports (container-type: anchored) {
  .mwg-tip-inner::before { content: "\\25BC" / ""; position: absolute; inset-block-end: -0.58rem; inset-inline-start: 0.9rem; font-size: 0.6rem; line-height: 1; color: var(--border); pointer-events: none; }
  @container anchored(fallback: flip-block) {
    .mwg-tip-inner::before { content: "\\25B2" / ""; inset-block-start: -0.58rem; inset-block-end: auto; }
  }
}
@property --truncated { syntax: "<integer>"; inherits: false; initial-value: 0; }
.sl-trunc { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; animation: mwg-truncated linear both; animation-timeline: scroll(self inline); }
@keyframes mwg-truncated { from, to { --truncated: 1; } }
.sl-trunc.truncated { --truncated: 1; }
@container style(--truncated: 1) {
  .sl-trunc > span { text-decoration: underline dotted var(--muted-foreground); text-underline-offset: 2px; }
}
.sl-trunc.truncated > span { text-decoration: underline dotted var(--muted-foreground); text-underline-offset: 2px; }
@media (prefers-reduced-motion: no-preference) {
  .sl-trunc:is(:hover, :focus-visible) { text-overflow: clip; }
  @container style(--truncated: 1) {
    .sl-trunc:is(:hover, :focus-visible) > span { display: inline-block; margin-inline-start: 100%; translate: calc(1px - 100%); transition: margin-inline-start 2.2s ease-in, translate 2.2s ease-in; }
  }
  .sl-trunc.truncated:is(:hover, :focus-visible) > span { display: inline-block; margin-inline-start: 100%; translate: calc(1px - 100%); transition: margin-inline-start 2.2s ease-in, translate 2.2s ease-in; }
}
.tbl-region { container-type: inline-size; }
@container (width < 580px) {
  .tbl-region td:first-child, .tbl-region th:first-child { position: sticky; inset-inline-start: 0; max-inline-size: min(11rem, 42cqi); overflow-wrap: break-word; background-color: var(--background); box-shadow: 1px 0 0 var(--border), 6px 0 10px -4px rgba(15,23,42,0.16); z-index: 2; }
  .tbl-region tr[aria-current="true"] td:first-child { background-color: var(--content); }
  .tbl-region td:first-child :is(a, button, span, div) { max-inline-size: 100%; min-inline-size: 0; white-space: normal; overflow-wrap: break-word; text-align: start; }
  .tbl-region td:first-child :is(button, span).inline-flex { display: inline-block; }
  .tbl-region thead th:first-child { z-index: 12; background-color: var(--background); }
  .r5-card .tbl-region table { min-width: 30rem; }
}
@media (min-width: 1024px) { .p-workbench { height: clamp(310px, calc(100vh - 13.25rem), 760px); height: clamp(310px, calc(100dvh - 13.25rem), 760px); } }
@media (min-width: 1280px) { .p-workbench { height: clamp(340px, calc(100vh - 11.75rem), 780px); height: clamp(340px, calc(100dvh - 11.75rem), 780px); } }
.iv-table-cap { max-height: 420px; }
@media (min-width: 1024px) { .iv-table-cap, .iv-detail-cap { max-height: clamp(310px, calc(100vh - 5.75rem), 820px); max-height: clamp(310px, calc(100dvh - 5.75rem), 820px); } }
.tr-table-cap { max-height: 420px; }
@media (min-width: 1024px) { .tr-table-cap, .tr-detail-cap { max-height: clamp(420px, calc(100vh - 11rem), 740px); max-height: clamp(420px, calc(100dvh - 11rem), 740px); } }
.kpi-btn { display: flex; flex-direction: column; justify-content: flex-start; }
.cq-pane { container-type: inline-size; }
.cq-2, .cq-2-wide, .cq-3, .cq-4, .cq-date-3 { display: grid; grid-template-columns: minmax(0, 1fr); }
.cq-6 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); }
@container (min-width: 340px) { .cq-date-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@container (min-width: 420px) { .cq-2, .cq-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@container (min-width: 440px) { .cq-3 { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@container (min-width: 480px) { .cq-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@container (min-width: 520px) { .cq-6 { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@container (min-width: 720px) { .cq-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
@container (min-width: 760px) { .cq-2-wide { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@container (min-width: 820px) { .cq-6 { grid-template-columns: repeat(6, minmax(0, 1fr)); } }
.prose-body p, .prose-body li, .r5-prose p, .r5-prose li { text-wrap: pretty; }
.prose-body a, .r5-prose a, .kpi-val a, .r5-kpi-val a { color: color-mix(in srgb, var(--foreground) 25%, var(--link) 75%); font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace; font-size: 0.75rem; text-decoration: underline; text-decoration-style: solid; text-decoration-color: color-mix(in srgb, var(--link) 55%, transparent); text-underline-offset: 2px; }
.prose-body a:is(:hover, :focus-visible), .r5-prose a:is(:hover, :focus-visible), .kpi-val a:is(:hover, :focus-visible), .r5-kpi-val a:is(:hover, :focus-visible) { color: var(--link); text-decoration-color: var(--link); }
.kpi-val, .r5-kpi-val { font-variant-numeric: tabular-nums; line-height: 1.45; }
details:is(.audit-drawer, .r5-audit) > summary { list-style: none; display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; cursor: pointer; }
details:is(.audit-drawer, .r5-audit) > summary:hover { color: var(--primary); }
details:is(.audit-drawer, .r5-audit) > summary::-webkit-details-marker { display: none; }
details:is(.audit-drawer, .r5-audit) > summary > :is(.audit-tri, .r5-tri)::before { content: "\\25B6"; display: inline-block; width: 0.85rem; text-align: center; font-size: 0.68rem; line-height: 1; color: var(--primary); transition: transform 150ms ease; }
details:is(.audit-drawer, .r5-audit)[open] > summary > :is(.audit-tri, .r5-tri)::before { transform: rotate(90deg); }
details:is(.audit-drawer, .r5-audit)::details-content { interpolate-size: allow-keywords; overflow: clip; contain: layout; }
details:is(.audit-drawer, .r5-audit):not([open])::details-content { block-size: 0; }
@media (prefers-reduced-motion: no-preference) {
  details:is(.audit-drawer, .r5-audit)::details-content { transition: block-size 220ms ease, content-visibility 220ms ease allow-discrete; }
}
.upd-rel-hdr { background-color: var(--upd-rel-bg); color: var(--upd-rel-muted); border-top: 1px solid var(--upd-rel-border); border-bottom: 1px solid var(--upd-rel-border); transition: background-color 140ms ease, border-color 140ms ease; }
.upd-rel-grp:first-child > .upd-rel-hdr { border-top-width: 0; }
.upd-rel-grp + .upd-rel-grp > .upd-rel-hdr { margin-top: -1px; }
.upd-rel-hdr[aria-expanded="true"] { background-color: var(--upd-rel-open); border-bottom-color: var(--upd-rel-open-border); }
.upd-rel-hdr:hover { background-color: var(--upd-rel-hover); }
.upd-rel-tri { color: var(--upd-rel-muted); }
.upd-rel-hdr[aria-expanded="true"] .upd-rel-tri { color: var(--foreground); }
.upd-rel-ver { background-color: var(--upd-rel-chip-bg); color: var(--foreground); border: 1px solid var(--upd-rel-border); border-radius: 0.25rem; padding: 0.05rem 0.35rem; font-weight: 700; }
.upd-rel-hdr[aria-expanded="true"] .upd-rel-ver { background-color: var(--upd-rel-open-chip-bg); color: var(--upd-rel-open-chip-fg); border-color: var(--upd-rel-open-chip-border); }
.upd-rel-cnt { background-color: var(--upd-rel-chip-bg); color: var(--upd-rel-muted); border: 1px solid var(--upd-rel-border); border-radius: 9999px; padding: 0.05rem 0.42rem; font-weight: 600; }
.upd-entry-list { background-color: var(--upd-entry-bg); }
.upd-entry-list > .upd-entry-btn + .upd-entry-btn { border-top: 1px solid var(--upd-entry-divider); }
.upd-entry-btn { background-color: var(--upd-entry-bg); border-left: 4px solid transparent; transition: background-color 140ms ease, border-left-color 140ms ease; }
.upd-entry-btn:hover { background-color: var(--upd-entry-hover); border-left-color: var(--upd-entry-hover-bar); }
.upd-entry-btn[aria-current="true"] { background-color: var(--upd-entry-active); border-left-color: var(--primary); }
.upd-entry-btn[aria-current="true"]:hover { background-color: var(--upd-entry-active-hover); border-left-color: var(--primary); }
.upd-entry-btn[aria-current="true"] .upd-entry-meta { color: var(--upd-rel-muted); }"""

SPACE_REM = {
    "0": "0px", "px": "1px", "0.5": "0.125rem", "1": "0.25rem", "1.5": "0.375rem", "2": "0.5rem",
    "2.5": "0.625rem", "3": "0.75rem", "3.5": "0.875rem", "4": "1rem", "6": "1.5rem", "auto": "auto",
}
MEDIA_BP = {"sm": "640px", "md": "768px", "lg": "1024px", "xl": "1280px"}


def _esc_sel(cls: str) -> str:
    return "." + re.sub(r"([^A-Za-z0-9_-])", r"\\\1", cls)


def _rule_for_base(b: str) -> tuple[int, str, str]:
    """Return (priority_order, suffix_selector, declarations) or raise ValueError."""
    static_map: dict[str, tuple[int, str]] = {
        "kpi-btn": (1, ""), "tab-btn": (1, ""), "rep-mode-btn": (1, ""), "gate-clamp": (1, ""), "no-print": (1, ""), "p-workbench": (1, ""), "iv-table-cap": (1, ""), "iv-detail-cap": (1, ""), "tr-table-cap": (1, ""), "tr-detail-cap": (1, ""), "upd-hit": (1, ""), "sr-only": (1, ""), "sr-skip": (1, ""),
        "upd-rel-grp": (1, ""), "upd-rel-hdr": (1, ""), "upd-rel-tri": (1, ""), "upd-rel-ver": (1, ""), "upd-rel-cnt": (1, ""), "upd-entry-list": (1, ""), "upd-entry-btn": (1, ""), "upd-entry-meta": (1, ""),
        "sec-toc": (1, ""), "auto-hide-bar": (1, ""), "sl-trunc": (1, ""), "tbl-region": (1, ""), "mwg-tip": (1, ""), "mwg-tip-inner": (1, ""), "mwg-hc": (1, ""), "mwg-pop": (1, ""), "target-current": (1, ""), "truncated": (1, ""), "r5-prose": (1, ""), "r5-audit": (1, ""), "r5-sum": (1, ""), "r5-tri": (1, ""), "r5-card": (1, ""), "r5-kpi-val": (1, ""), "prose-body": (1, ""), "kpi-val": (1, ""), "audit-drawer": (1, ""), "audit-sum": (1, ""), "audit-tri": (1, ""), "cq-pane": (1, ""), "cq-2": (1, ""), "cq-2-wide": (1, ""), "cq-3": (1, ""), "cq-4": (1, ""), "cq-6": (1, ""), "cq-date-3": (1, ""),
        "antialiased": (5, "-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale"),
        "block": (10, "display:block"), "inline": (10, "display:inline"), "inline-block": (10, "display:inline-block"),
        "flex": (10, "display:flex"), "inline-flex": (10, "display:inline-flex"), "grid": (10, "display:grid"), "table-cell": (10, "display:table-cell"),
        "hidden": (12, "display:none"),
        "relative": (14, "position:relative"), "absolute": (14, "position:absolute"), "sticky": (14, "position:sticky"), "fixed": (14, "position:fixed"),
        "top-0": (15, "top:0px"), "top-2": (15, "top:0.5rem"), "top-3": (15, "top:0.75rem"), "top-4": (15, "top:1rem"),
        "bottom-0": (15, "bottom:0px"), "bottom-4": (15, "bottom:1rem"), "left-0": (15, "left:0px"), "right-0": (15, "right:0px"), "right-4": (15, "right:1rem"), "inset-0": (15, "inset:0px"),
        "z-10": (16, "z-index:10"), "z-20": (16, "z-index:20"),
        "flex-1": (18, "flex:1 1 0%"), "flex-col": (18, "flex-direction:column"),
        "flex-wrap": (18, "flex-wrap:wrap"), "flex-nowrap": (18, "flex-wrap:nowrap"),
        "shrink-0": (18, "flex-shrink:0"),
        "items-start": (19, "align-items:flex-start"), "items-center": (19, "align-items:center"), "items-baseline": (19, "align-items:baseline"),
        "justify-between": (19, "justify-content:space-between"), "justify-center": (19, "justify-content:center"), "justify-start": (19, "justify-content:flex-start"),
        "grid-cols-1": (20, "grid-template-columns:repeat(1,minmax(0,1fr))"),
        "grid-cols-2": (20, "grid-template-columns:repeat(2,minmax(0,1fr))"),
        "grid-cols-3": (20, "grid-template-columns:repeat(3,minmax(0,1fr))"),
        "grid-cols-4": (20, "grid-template-columns:repeat(4,minmax(0,1fr))"),
        "grid-cols-5": (20, "grid-template-columns:repeat(5,minmax(0,1fr))"),
        "grid-cols-6": (20, "grid-template-columns:repeat(6,minmax(0,1fr))"),
        "grid-cols-12": (20, "grid-template-columns:repeat(12,minmax(0,1fr))"),
        "grid-cols-[228px_minmax(0,1fr)]": (20, "grid-template-columns:228px minmax(0,1fr)"),
        "grid-cols-[268px_minmax(0,1fr)]": (20, "grid-template-columns:268px minmax(0,1fr)"),
        "w-full": (24, "width:100%"), "w-auto": (24, "width:auto"), "h-auto": (24, "height:auto"),
        "min-w-0": (25, "min-width:0px"), "min-h-0": (25, "min-height:0px"),
        "max-w-full": (26, "max-width:100%"), "max-w-[70ch]": (26, "max-width:70ch"), "max-w-[1440px]": (26, "max-width:1440px"), "max-w-[560px]": (26, "max-width:560px"), "max-w-[260px]": (26, "max-width:260px"), "max-w-[220px]": (26, "max-width:220px"), "max-w-[165px]": (26, "max-width:165px"),
        "min-w-[140px]": (26, "min-width:140px"), "min-w-[160px]": (26, "min-width:160px"), "min-w-[180px]": (26, "min-width:180px"), "min-w-[200px]": (26, "min-width:200px"), "min-w-[220px]": (26, "min-width:220px"), "min-w-[380px]": (26, "min-width:380px"), "min-w-[440px]": (26, "min-width:440px"), "min-w-[520px]": (26, "min-width:520px"),
        "min-h-[24px]": (26, "min-height:24px"), "min-h-[520px]": (26, "min-height:520px"),
        "max-h-[290px]": (26, "max-height:290px"), "max-h-[420px]": (26, "max-height:420px"), "max-h-none": (27, "max-height:none"),
        "max-h-[68vh]": (26, "max-height:68vh;max-height:68dvh"), "max-h-[74vh]": (26, "max-height:74vh;max-height:74dvh"), "max-h-[78vh]": (26, "max-height:78vh;max-height:78dvh"),
        "max-h-[calc(100vh-1.5rem)]": (26, "max-height:calc(100vh - 1.5rem);max-height:calc(100dvh - 1.5rem)"),
        "overflow-hidden": (28, "overflow:hidden"), "overflow-x-auto": (28, "overflow-x:auto"), "overflow-y-auto": (28, "overflow-y:auto"),
        "truncate": (28, "overflow:hidden;text-overflow:ellipsis;white-space:nowrap"),
        "line-clamp-2": (28, "display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden"),
        "line-clamp-3": (28, "display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden"),
        "break-words": (28, "overflow-wrap:break-word"), "break-all": (28, "word-break:break-all"), "whitespace-nowrap": (28, "white-space:nowrap"),
        "list-disc": (29, "list-style-type:disc"),
        "rounded-sm": (40, "border-radius:0.125rem"), "rounded": (40, "border-radius:0.25rem"),
        "rounded-lg": (40, "border-radius:0.5rem"), "rounded-full": (40, "border-radius:9999px"),
        "border": (42, "border-width:1px"), "border-2": (43, "border-width:2px"),
        "border-t": (44, "border-top-width:1px"), "border-r": (44, "border-right-width:1px"), "border-b": (44, "border-bottom-width:1px"), "border-l": (44, "border-left-width:1px"),
        "border-b-0": (45, "border-bottom-width:0px"), "border-l-2": (45, "border-left-width:2px"), "border-l-4": (45, "border-left-width:4px"),
        "border-l-transparent": (48, "border-left-color:transparent"),
        "border-dashed": (46, "border-style:dashed"), "border-collapse": (46, "border-collapse:collapse"),
        "font-mono": (55, 'font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,"Liberation Mono","Courier New",monospace'),
        "text-xs": (56, "font-size:0.75rem;line-height:1.125rem"), "text-sm": (56, "font-size:0.875rem;line-height:1.25rem"),
        "text-base": (56, "font-size:1rem;line-height:1.5rem"), "text-lg": (56, "font-size:1.125rem;line-height:1.75rem"),
        "font-normal": (57, "font-weight:400"), "font-medium": (57, "font-weight:500"),
        "font-semibold": (57, "font-weight:600"), "font-bold": (57, "font-weight:700"), "italic": (57, "font-style:italic"),
        "leading-snug": (58, "line-height:1.375"), "leading-normal": (58, "line-height:1.5"), "leading-relaxed": (58, "line-height:1.625"),
        "tabular-nums": (58, "font-variant-numeric:tabular-nums"),
        "text-left": (59, "text-align:left"), "text-center": (59, "text-align:center"), "text-right": (59, "text-align:right"),
        "align-top": (59, "vertical-align:top"), "align-middle": (59, "vertical-align:middle"),
        "underline": (60, "text-decoration-line:underline"), "decoration-dotted": (61, "text-decoration-style:dotted"),
        "decoration-solid": (62, "text-decoration-style:solid"), "underline-offset-2": (61, "text-decoration-offset:2px;text-underline-offset:2px"),
        "opacity-40": (70, "opacity:0.4"), "opacity-45": (70, "opacity:0.45"), "opacity-80": (70, "opacity:0.8"),
        "shadow-sm": (72, "box-shadow:0 1px 2px 0 rgba(0,0,0,0.06)"),
        "shadow-md": (72, "box-shadow:0 4px 6px -1px rgba(0,0,0,0.14),0 2px 4px -2px rgba(0,0,0,0.1)"),
        "ring-2": (73, "box-shadow:0 0 0 2px var(--tw-ring-color)"),
        "outline-none": (74, "outline:2px solid transparent;outline-offset:2px"),
        "transition": (75, "transition-property:color,background-color,border-color,box-shadow;transition-duration:150ms"),
        "rotate-45": (76, "transform:rotate(45deg)"),
        "cursor-pointer": (78, "cursor:pointer"), "cursor-help": (78, "cursor:help"),
        "select-none": (78, "user-select:none"), "pointer-events-none": (78, "pointer-events:none"),
        "divide-y": (80, "border-top-width:1px"),
    }
    if b in static_map:
        p, d = static_map[b]
        suf = " > :not([hidden]) ~ :not([hidden])" if b == "divide-y" else ""
        return p, suf, d
    if m := re.fullmatch(r"col-span-(\d+)", b):
        return 21, "", f"grid-column:span {m.group(1)} / span {m.group(1)}"
    if (m := re.fullmatch(r"(w|h)-(px|0\.5|1|1\.5|2|2\.5|3|4)", b)):
        prop = "width" if m.group(1) == "w" else "height"
        return 24, "", f"{prop}:{SPACE_REM[m.group(2)]}"
    if (m := re.fullmatch(r"gap(?:-(x|y))?-(0\.5|1|1\.5|2|2\.5|3)", b)):
        ax, v = m.group(1), SPACE_REM[m.group(2)]
        prop = "column-gap" if ax == "x" else ("row-gap" if ax == "y" else "gap")
        return (23 if ax else 22), "", f"{prop}:{v}"
    if (m := re.fullmatch(r"(p|m)(x|y|t|r|b|l)?-(0|0\.5|1|1\.5|2|2\.5|3|3\.5|4|6|auto)", b)):
        pm = "padding" if m.group(1) == "p" else "margin"
        side, v = m.group(2), SPACE_REM[m.group(3)]
        if not side:
            return 30, "", f"{pm}:{v}"
        if side in ("x", "y"):
            a, c = ("left", "right") if side == "x" else ("top", "bottom")
            return 31, "", f"{pm}-{a}:{v};{pm}-{c}:{v}"
        smap = {"t": "top", "r": "right", "b": "bottom", "l": "left"}
        return 32, "", f"{pm}-{smap[side]}:{v}"
    if (m := re.fullmatch(r"space-y-(0\.5|1|1\.5|2|2\.5|3|3\.5)", b)):
        v = SPACE_REM[m.group(1)]
        return 35, " > :not([hidden]) ~ :not([hidden])", f"margin-top:{v}"
    if (m := re.fullmatch(r"(bg|text|border|border-l|divide|accent|ring)-\[(var\(--[a-z-]+\))\]", b)):
        kind, var = m.group(1), m.group(2)
        if kind == "bg":
            return 50, "", f"background-color:{var}"
        if kind == "text":
            return 51, "", f"color:{var}"
        if kind == "border":
            return 47, "", f"border-color:{var}"
        if kind == "border-l":
            return 48, "", f"border-left-color:{var}"
        if kind == "divide":
            return 81, " > :not([hidden]) ~ :not([hidden])", f"border-top-color:{var}"
        if kind == "accent":
            return 77, "", f"accent-color:{var}"
        return 72, "", f"--tw-ring-color:{var}"
    raise ValueError(f"Unmapped Tailwind utility token in public web compiler: {b!r}")


def compile_public_css(class_tokens: set[str]) -> str:
    base_rules: list[tuple[int, str]] = []
    media_rules: dict[str, list[tuple[int, str]]] = {k: [] for k in MEDIA_BP}
    for tok in sorted(class_tokens):
        parts = tok.split(":")
        prefix = parts[0] if len(parts) == 2 else ""
        base = parts[-1]
        prio, suf, decl = _rule_for_base(base)
        if not decl:
            continue
        sel = _esc_sel(tok)
        if prefix in MEDIA_BP:
            media_rules[prefix].append((prio, f"  {sel}{suf} {{{decl}}}"))
        elif prefix in ("hover", "focus"):
            base_rules.append((prio + 100, f"{sel}:{prefix}{suf} {{{decl}}}"))
        elif prefix == "last":
            base_rules.append((prio + 100, f"{sel}:last-child{suf} {{{decl}}}"))
        elif not prefix:
            base_rules.append((prio, f"{sel}{suf} {{{decl}}}"))
        else:
            raise ValueError(f"Unsupported variant prefix in {tok!r}")
    lines = [PUBLIC_PREFLIGHT_AND_THEME_CSS.rstrip()]
    lines.extend(r for _, r in sorted(base_rules, key=lambda x: x[0]))
    for bp_k in ("sm", "md", "lg", "xl"):
        if media_rules[bp_k]:
            lines.append(f"@media (min-width: {MEDIA_BP[bp_k]}) {{")
            lines.extend(r for _, r in sorted(media_rules[bp_k], key=lambda x: x[0]))
            lines.append("}")
    lines.append(PUBLIC_POST_UTILITY_MEDIA_CSS.rstrip())
    return "\n".join(lines)


PUBLIC_POST_UTILITY_MEDIA_CSS = """@media (pointer: coarse) {
  input[type="search"], input[type="text"], select[id], select.text-xs { font-size: max(1rem, 1em); line-height: 1.5; }
}
@media print {
  :root, [data-theme="dark"], [data-theme="light"] {
    color-scheme: light;
    --background: #ffffff;
    --content: #f8fafc;
    --card: #ffffff;
    --card-border: #cbd5e1;
    --border: #94a3b8;
    --foreground: #0f172a;
    --muted-foreground: #334155;
    --primary: #1d4ed8;
    --primary-foreground: #ffffff;
    --link: #1d4ed8;
    --success: #166534;
    --warning: #92400e;
    --error: #b91c1c;
    --hit-bg: #fef08a;
  }
  html { scrollbar-gutter: auto; }
  body, body.p-4 { background-color: #ffffff; color: #0f172a; padding: 0; }
  [role="tablist"], #mob-tab-select, label[for="mob-tab-select"], #kpi-bar, .no-print, search, aside#d-aside, .sr-skip, #theme-toggle-btn, #explorer-back-link, #reading-progress, .sec-toc, [popover],
  [data-cycle-theme], [data-copy-cmd], [data-copy-sha], [data-back-to-top], [data-toggle-detail-gate],
  [data-dl-reg], [data-toggle-d-rail], #d-mobile-prev, #d-mobile-next, #d-mobile-select, #mwg-guide-btn,
  #view-dossiers > div.sticky, main > div.sticky { display: none; }
  #view-dossiers > .grid, main > .grid { display: block; }
  .sticky { position: static; }
  .p-workbench, .iv-table-cap, .iv-detail-cap, .tr-table-cap, .tr-detail-cap, #d-nav, #upd-list, .overflow-y-auto, .overflow-x-auto {
    height: auto; max-height: none; overflow: visible; position: static;
  }
  .gate-clamp[data-clamped="true"] { max-block-size: none; max-height: none; overflow: visible; mask-image: none; }
  details.r5-audit:not([open])::details-content, details.r5-audit::details-content, details.audit-drawer:not([open])::details-content, details.audit-drawer::details-content { content-visibility: visible; block-size: auto; overflow: visible; }
  [data-toggle-5r-all], [data-toggle-audit-all] { display: none; }
  thead { display: table-header-group; }
  tr, svg, details:not(.r5-audit):not(.audit-drawer) { break-inside: avoid; }
  details.r5-audit, details.audit-drawer { break-inside: auto; }
  details.r5-audit > summary, details.audit-drawer > summary { break-after: avoid; }
  h1, h2, h3, h4 { break-after: avoid; }
}"""
