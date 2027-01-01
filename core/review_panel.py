"""Offline review controls shared by Simple and Pro inside the existing viewer."""

SCRIPT = r'''
  // Local map artwork is embedded by the report compiler. No external requests.
  refreshCss+=`
  .sr-review,.sr-timeline{min-width:0;max-width:100%;color:var(--text);font-size:14px;line-height:1.48;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
  .sr-review{padding:clamp(14px,2vw,24px);background:var(--surface);border:1px solid var(--line);border-radius:12px;margin:18px 0}
  .sr-review h2,.sr-review h3,.sr-review p,.sr-timeline h3,.sr-timeline p{margin:0 0 9px;color:var(--text);letter-spacing:normal;text-transform:none;line-height:1.42}
  .sr-review h2{font-size:22px}.sr-review h3,.sr-timeline h3{font-size:17px}
  .sr-review :is(.sr-muted,small),.sr-timeline :is(.sr-muted,small){color:var(--muted);font-size:13px}
  .sr-review .sr-kicker,.sr-timeline .sr-kicker{color:var(--accent);font-size:11px;letter-spacing:.12em;text-transform:uppercase;font-weight:750}
  .sr-review .sr-playgrid,.sr-review .sr-lineups{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(214px,100%),1fr));gap:10px;margin:12px 0 16px}
  .sr-review .sr-play,.sr-review .sr-lineup,.sr-compare{display:flex;flex-direction:column;gap:6px;min-width:0;padding:15px;border:1px solid var(--line);border-radius:9px;background:var(--panel)}
  .sr-review .sr-play{border-top:2px solid var(--accent)}.sr-review .sr-play button{margin-top:auto;align-self:flex-start}
  .sr-review :is(button,select),.sr-timeline :is(button,select){background:var(--panel-2);color:var(--text);font:inherit;font-weight:600;letter-spacing:0;text-transform:none;min-height:34px;max-width:100%;border:1px solid var(--line);padding:6px 10px;border-radius:7px;cursor:pointer;white-space:normal;line-height:1.35}
  .sr-review :is(button,select):hover,.sr-timeline :is(button,select):hover{border-color:var(--accent)}.sr-review button.sr-watch,.sr-timeline [data-sr-play]{color:var(--accent);border-color:color-mix(in srgb,var(--accent) 65%,var(--line))}
  .sr-review :focus-visible,.sr-timeline :focus-visible{outline:2px solid var(--accent);outline-offset:2px}
  .sr-review details,.sr-timeline details{min-width:0;border-top:1px solid var(--line);margin-top:13px;padding-top:11px}.sr-review summary,.sr-timeline summary{list-style:revert;cursor:pointer;font-weight:650;color:var(--text);padding:4px 0}
  .sr-review .sr-row,.sr-timeline .sr-row{display:flex;flex-wrap:wrap;align-items:center;gap:7px;min-width:0}.sr-review .sr-row{margin:9px 0}
  .sr-review .sr-split{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:6px 14px}
  .sr-review .sr-sub{border-top:1px solid var(--line);padding-top:16px;margin-top:16px}
  .sr-review .sr-metric{display:grid;grid-template-columns:minmax(72px,1fr) minmax(45px,auto) minmax(45px,auto);gap:10px;align-items:baseline;font-variant-numeric:tabular-nums;font-size:13px;margin:6px 0}
  .sr-review .sr-metric>*:not(:first-child){text-align:right}.sr-review .sr-call{padding-left:12px;border-left:3px solid var(--accent);margin:10px 0 14px}
  .sr-review .sr-comparisons{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(200px,100%),1fr));gap:9px;margin:10px 0}.sr-review .sr-compare span{display:flex;justify-content:space-between;gap:6px}.sr-review .sr-compare i{display:block;height:6px;border-radius:3px;background:var(--accent)}.sr-review .sr-compare i:last-of-type{background:var(--muted)}
  @media(max-width:690px){.sr-review .sr-playgrid{grid-template-columns:1fr}.sr-review .sr-play{padding:11px}.sr-review h2{font-size:19px}.sr-review .sr-metric{font-size:12px}}
  /* The report's normal drilldowns scroll. In a replay only the selected side panel scrolls. */
  dialog#drilldown[open]:has([data-sr-timeline]){box-sizing:border-box;display:grid;grid-template-rows:auto minmax(0,1fr);position:fixed;inset:0;margin:0;width:100%;height:100%;max-width:none;max-height:none;overflow:hidden;padding:0;border:0;border-radius:0;overscroll-behavior:contain;background:var(--bg,var(--panel));color:var(--text)}
  html:has(#drilldown[open] [data-sr-timeline]),body:has(#drilldown[open] [data-sr-timeline]){overflow:hidden!important}
  dialog#drilldown:has(.sr-timeline) .drill-head{display:flex;align-items:center;gap:15px;min-width:0;justify-content:space-between;padding:5px 12px;border-bottom:1px solid var(--line);background:var(--panel);margin:0}
  dialog#drilldown:has(.sr-timeline) .drill-head .eyebrow{display:none}
  dialog#drilldown:has(.sr-timeline) .drill-head h2{font-size:17px;font-weight:680;letter-spacing:0;line-height:1.3;text-transform:none;color:var(--text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0;max-width:35vw}
  dialog#drilldown:has(.sr-timeline) #drill-close{border:1px solid var(--line);border-radius:6px;padding:5px 14px;min-height:32px;font:600 14px/1.15 'Segoe UI',Arial,sans-serif;color:var(--text);background:var(--panel-2);cursor:pointer}
  dialog#drilldown:has(.sr-timeline) #drill-close:hover{border-color:var(--accent)}
  dialog#drilldown:has(.sr-timeline) .drill-body,dialog#drilldown:has(.sr-timeline) #drill-detail{height:100%;width:100%;max-height:none;min-height:0;min-width:0;padding:0;margin:0;overflow:hidden;box-sizing:border-box}
  .sr-headline{flex:1;display:flex;align-items:center;gap:clamp(10px,2vw,26px);font-size:13px;color:var(--muted);white-space:nowrap;font-variant-numeric:tabular-nums}.sr-headline b{font-weight:650;color:var(--text)}
  .sr-timeline,.sr-timeline *{box-sizing:border-box}.sr-timeline [hidden]{display:none!important}
  .sr-timeline{display:grid;height:100%;width:100%;min-height:0;grid-template-columns:minmax(0,1fr) clamp(315px,31vw,560px);overflow:hidden;gap:10px;padding:10px;margin:0;line-height:1.35}
  .sr-timeline .bm-deck{display:grid;grid-template-rows:minmax(0,1fr) auto;min-height:0;min-width:0;gap:7px}
  .sr-timeline .bm-deck .bm-wrap{display:flex;flex-direction:column;min-height:0;min-width:0;flex:1 1 0}
  .sr-timeline .bm-deck .bm-stage{flex:1 1 0;min-height:0;height:auto}
  .sr-timeline .bm-wrap .bm-top,.sr-timeline .bm-wrap .bm-foot{flex:none}
  .sr-timeline .bm-wrap .bm-top{padding:6px 10px}.sr-timeline .bm-wrap .bm-foot{padding:5px 11px}
  .sr-timeline .bm-transport{display:grid;min-width:0;min-height:0;gap:2px 9px;grid-template-columns:auto minmax(84px,1fr) auto;align-items:center;background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:6px 9px 5px}
  .sr-timeline .sr-controls{gap:5px;flex-wrap:nowrap;margin:0}.sr-timeline .sr-controls :is(button,select){min-height:34px;padding:5px 9px;font-size:14px;white-space:nowrap}
  .sr-timeline [data-sr-play]{min-width:62px}.sr-timeline .sr-now{font:600 13px/1.2 ui-monospace,Consolas,monospace;color:var(--muted);white-space:nowrap;letter-spacing:-.3px}.sr-timeline .sr-now output{font:inherit;font-weight:700;font-size:15px;color:var(--accent);display:inline}
  .sr-timeline input[data-sr-scrub]{min-height:30px;display:block;accent-color:var(--accent);width:100%;min-width:0;padding:0;margin:0;cursor:pointer}
  .sr-timeline .sr-sidebar{display:grid;grid-template-rows:auto minmax(0,1fr);overflow:hidden;min-width:0;min-height:0;border:1px solid var(--line);background:var(--panel);border-radius:9px}
  .sr-timeline .sr-tabs{display:grid;grid-template-columns:1fr 1.35fr 1fr;border-bottom:1px solid var(--line);gap:0;padding:0;align-items:stretch;margin:0}
  .sr-timeline .sr-tabs button{border:0;border-radius:0;border-bottom:3px solid transparent;font:600 14px/1.25 'Segoe UI',Arial,sans-serif;padding:9px 3px;background:transparent;color:var(--muted);min-height:40px}
  .sr-timeline .sr-tabs button[aria-selected=true]{border-color:var(--accent);color:var(--accent);background:color-mix(in srgb,var(--accent) 8%,transparent)}
  .sr-timeline .sr-tabs button:hover{color:var(--text)}.sr-timeline .sr-tabs button:focus-visible,.sr-timeline .sr-times button:focus-visible{outline-offset:-2px}
  .sr-timeline .sr-pane{padding:10px 12px;min-height:0;min-width:0;overflow:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:var(--muted) transparent;scrollbar-gutter:stable}
  .sr-timeline .sr-moment{display:flex;align-items:center;justify-content:space-between;gap:5px;flex-wrap:wrap}
  .sr-timeline .sr-moment button{min-height:32px;font-size:13px;line-height:1.2;flex:1 1 auto;padding:5px 4px;border-radius:6px;background:var(--panel-2);font-variant-numeric:tabular-nums}
  .sr-timeline .sr-lane{padding:6px 0 5px;min-width:0}.sr-timeline .sr-lane+.sr-lane{border-top:1px solid var(--line)}
  .sr-lane h3.sr-lane-name{display:flex;align-items:center;gap:7px;margin:0 0 4px;font-size:14px;font-weight:620;line-height:1.25;color:var(--text)}.sr-lane h3.sr-lane-name:only-child{margin:0;color:var(--muted)}
  .sr-lane .sr-side{border-radius:50%;background:var(--accent);height:8px;width:8px}.sr-lane[data-side=enemy] .sr-side{border-radius:0;clip-path:polygon(50% 0,100% 100%,0 100%);background:var(--bad,#f88086);height:10px;width:10px}
  .sr-timeline .sr-lane-name strong{font-size:13px;font-weight:600;color:var(--muted)}
  .sr-times{display:grid;grid-template-columns:repeat(auto-fill,minmax(51px,1fr));gap:3px}
  .sr-timeline .sr-times button{font:550 13px/1.15 'Segoe UI',Arial,sans-serif;font-variant-numeric:tabular-nums;border-radius:5px;background:var(--panel-2);min-height:27px;padding:4px 1px;white-space:nowrap;letter-spacing:0}
  .sr-timeline .sr-times button:hover,.sr-timeline .sr-moment button:hover{background:color-mix(in srgb,var(--accent) 12%,var(--panel-2));color:var(--text);border-color:var(--accent)}
  .sr-timeline .sr-sidebar [data-sr-jump][aria-current=true]{border-color:var(--accent);background:var(--accent);color:var(--on-accent,#071722);box-shadow:inset 0 0 0 1px var(--accent)}
  .sr-timeline .sr-pane label,.sr-timeline .sr-pane h3{font-size:14px;font-weight:640;display:block;margin-bottom:6px}.sr-timeline .sr-pane .sr-lane-name{display:flex}
  .sr-timeline .sr-pane select{width:100%;min-width:0;max-width:100%;font-size:14px;padding:6px}
  .sr-timeline .sr-desc{font-size:13px;color:var(--muted);margin:7px 0 12px}.sr-timeline .sr-cast-list button{display:block;text-align:left;width:100%;margin-bottom:4px;border-color:transparent;font-size:13px;font-weight:400;overflow-wrap:anywhere}.sr-timeline .sr-cast-list b{display:block;color:var(--accent)}
  .sr-timeline .sr-pane .drill-kpis,.sr-timeline .sr-pane .drill-scoreline{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:5px;margin:0 0 5px}
  .sr-timeline .sr-pane :is(.drill-kpis,.drill-scoreline)>div{background:var(--panel-2);padding:7px 9px;border:1px solid var(--line);border-radius:6px}
  .sr-timeline .sr-pane :is(.drill-kpis,.drill-scoreline) :is(span,small,b){display:block;font-size:13px;color:var(--muted);letter-spacing:0;line-height:1.4;text-transform:none}
  .sr-timeline .sr-pane :is(.drill-kpis,.drill-scoreline) b{font-size:16px;color:var(--text)}.sr-timeline .sr-pane .drill-meta{font-size:13px;line-height:1.4;margin:10px 0;color:var(--muted)}
  .sr-timeline .sr-explain{margin-top:10px;border-top:1px solid var(--line);padding-top:11px}.sr-timeline .sr-explain p{font-size:14px}
  .sr-timeline .bm-deck.bm-wide{padding:7px;gap:4px}.sr-timeline .bm-wide .bm-stage{min-height:0}.sr-timeline:has(.bm-wide) .sr-sidebar{display:none}
  .sr-timeline .sr-restore{display:none}.sr-timeline .bm-wide .sr-restore{display:inline-flex;align-items:center;justify-content:center}
  .sr-timeline.sr-compact{display:grid;grid-template-columns:minmax(0,1fr) clamp(315px,32vw,540px)}.sr-compact .bm-deck{display:flex;flex-direction:column}.sr-compact .bm-transport{height:100%}
  .sr-timeline.sr-compact .sr-tabs{grid-template-columns:repeat(2,minmax(0,1fr))}
  @media(max-height:800px) and (min-width:1101px){.sr-timeline .sr-pane{padding:6px 8px}.sr-timeline .sr-lane{padding:4px 0}.sr-timeline .sr-lane-name{margin-bottom:3px}}
  @media(max-width:1100px){.sr-timeline{grid-template-columns:minmax(0,1fr) clamp(280px,32vw,335px)}.sr-timeline .bm-wrap .bm-tip{display:none}.sr-timeline .sr-pane{padding:8px}.sr-headline{gap:12px}}
  @media(max-width:840px) and (min-height:521px){
    .sr-timeline,.sr-timeline.sr-compact{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,60%) minmax(0,1fr);gap:6px;padding:5px}
    .sr-timeline.sr-compact{grid-template-rows:32% minmax(0,1fr)}.sr-timeline .bm-deck{gap:5px}
    .sr-timeline .bm-top .bm-name{display:flex;flex-wrap:nowrap;justify-content:space-between;align-items:center;gap:4px}
    .sr-timeline .bm-wrap .bm-top{padding:5px 6px;gap:5px}.sr-timeline .bm-wrap .bm-name b{font-size:14px}.sr-timeline .bm-name span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .sr-timeline .bm-foot .bm-legend{gap:4px 10px}.sr-timeline .bm-wrap .bm-foot{padding:5px 7px}.sr-timeline .bm-wrap .bm-locate{display:none}
    .sr-timeline .sr-tabs button{min-height:41px;padding:6px 3px}.sr-headline .sr-optional{display:none}
    .sr-timeline .sr-event-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:0 10px;align-content:start}
  }
  @media(max-width:700px),(max-height:520px){
    dialog#drilldown:has(.sr-timeline) .drill-head{padding:4px 8px;gap:9px}dialog#drilldown:has(.sr-timeline) .drill-head h2{font-size:15px}.sr-headline{gap:7px;font-size:12px}.sr-headline .sr-optional{display:none}
    .sr-timeline .sr-controls :is(button,select){padding:5px 6px;font-size:13px;min-height:34px}.sr-timeline .sr-controls [data-sr-play]{min-width:50px}.sr-timeline .sr-controls{gap:4px}
    .sr-timeline .bm-transport{grid-template-columns:1fr auto;padding:4px 6px;gap:0 4px}.sr-timeline .sr-now{grid-column:2;grid-row:1;font-size:11px}.sr-timeline .sr-now output{font-size:12px}
    .sr-timeline input[data-sr-scrub]{grid-column:1/-1;grid-row:2;min-height:24px}
    .sr-timeline .sr-moment{display:grid;grid-template-columns:1fr 1fr;gap:4px}.sr-timeline .sr-moment button{font-size:12px;padding:4px 1px;min-width:0}
    .sr-timeline .sr-pane .sr-readings{display:flex;flex-wrap:wrap;gap:4px 12px;margin-bottom:8px;font-size:13px}.sr-pane .sr-readings b{margin-left:6px}
    .sr-timeline .bm-wrap .bm-tip{display:none}.sr-timeline .bm-nav button{white-space:nowrap}
  }
  @media(max-width:480px) and (min-height:521px){.sr-timeline{grid-template-rows:minmax(0,66%) minmax(0,1fr)}}
  @media(max-width:380px){.sr-timeline .sr-now .sr-duration{display:none}.sr-timeline .sr-lane{padding:6px 0}.sr-timeline .sr-controls :is(button,select){padding:4px}.sr-timeline .bm-wide .sr-restore{display:none}}
  @media(max-height:690px){.sr-timeline .bm-wrap .bm-foot{padding-block:3px}.sr-timeline .bm-wrap .bm-tools button{min-height:34px;width:36px}.sr-timeline .sr-pane{padding:6px 8px}.sr-timeline .sr-lane{padding:6px 0}}
  @media(max-height:620px){.sr-timeline .bm-wrap .bm-tools{display:flex;left:5px;top:5px}.sr-timeline .bm-wrap .bm-tools button{width:34px;min-height:32px}.sr-timeline .bm-wrap .bm-tools output{line-height:32px}.sr-timeline .bm-wrap .bm-foot,.sr-timeline .bm-wrap .bm-scale{display:none}.sr-timeline .bm-wrap .bm-overview{width:46px;bottom:4px;right:4px}.sr-timeline .bm-wrap .bm-nav button{min-height:37px;padding:3px;font-size:12px;gap:2px}}
  @media(max-height:520px){.sr-timeline,.sr-timeline.sr-compact{grid-template-columns:minmax(0,1fr) clamp(205px,32vw,302px);padding:4px;gap:5px}.sr-timeline .bm-wrap .bm-top{padding:3px;gap:3px}.sr-timeline .bm-wrap .bm-name{display:none}.sr-timeline .bm-wrap .bm-nav{display:grid;grid-template-columns:repeat(5,1fr);gap:3px;width:100%}.sr-timeline .bm-wrap .bm-nav button{min-width:0;min-height:34px;font-size:12px;flex-direction:row;padding:3px}.sr-timeline .bm-nav svg{display:none}.sr-timeline .sr-tabs button{font-size:12px;min-height:34px;padding:5px 1px}.sr-timeline .sr-pane{padding:5px}.sr-timeline .sr-moment button{font-size:12px;min-height:30px}.sr-timeline .sr-controls .sr-restore{display:none}.sr-timeline .sr-now .sr-duration{display:none}}
  @media(max-height:360px){.sr-timeline input[data-sr-scrub]{min-height:18px}.sr-timeline .sr-controls :is(button,select){min-height:29px;padding:2px 4px}}
  @media(pointer:coarse){.sr-timeline .sr-times button{min-height:40px}.sr-timeline .sr-moment button{min-height:39px}}
  /* The two channels share a scale and a time ruler. Keep the labels outside the plot. */
  .sr-timeline .bm-transport{container:transport / inline-size;position:relative;row-gap:4px}
  .sr-damage{--cyan:#65e0f4;--coral:#ff929a;--gold:#ffdb83;grid-column:1/-1;min-width:0;position:relative;display:grid;grid-template-rows:minmax(0,1fr) auto;align-self:stretch;background:#0a1722;color:#ecf6fc;border:1px solid #2b4353;border-radius:7px;line-height:1.2;font:13px/1.25 'Segoe UI',Arial,sans-serif;font-variant-numeric:tabular-nums}
  .sr-plot{display:grid;grid-template-columns:clamp(183px,23%,218px) minmax(0,1fr);min-height:0;height:clamp(90px,11.5vh,123px)}
  .sr-rail{min-height:0;display:grid;grid-template-rows:repeat(2,minmax(0,1fr));background:#102231;border-radius:6px 0 0 0;border-right:1px solid #314858}
  .sr-readout{min-height:0;padding:2px 11px;display:grid;grid-template-columns:1fr auto;align-content:center;align-items:center;gap:1px 4px;text-align:left;color:var(--cyan)}
  .sr-readout+ .sr-readout{border-top:1px solid #304455;color:var(--coral);background:#1c202c}
  .sr-readout span,.sr-readout strong,.sr-readout small{color:inherit;white-space:nowrap;letter-spacing:0;line-height:1.18}
  .sr-readout span{font-size:13px;font-weight:630}.sr-readout strong{font-size:17px;line-height:1.1;font-weight:700;letter-spacing:-.28px;font-variant-numeric:tabular-nums;text-align:right}.sr-readout small{grid-column:1/-1;color:#c0d1de;font-size:12px;font-weight:450}
  .sr-readout .sr-short{display:none}.sr-damage .sr-rate{min-width:0;position:relative;min-height:0}
  .sr-timeline .sr-strip{display:block;position:absolute;inset:0;width:100%;height:100%;max-height:none;min-height:0;border:none;border-radius:0 6px 0 0;margin:0;padding:0;cursor:crosshair;touch-action:none;background:#0a1722}
  .sr-timeline .sr-strip:focus-visible{outline:2px solid var(--gold);outline-offset:-2px}
  .sr-bottom-key{display:flex;align-items:center;gap:6px clamp(12px,2cqw,24px);border-top:1px solid #2d414f;min-height:26px;padding:4px 11px;background:#0e1c28;border-radius:0 0 6px 6px;font-size:12px;color:#d1dfe8;min-width:0;white-space:nowrap}
  .sr-bottom-key>span{display:flex;align-items:center;gap:6px}.sr-bottom-key svg{display:block;flex-shrink:0}.sr-bottom-key .sr-short{display:none}
  .sr-timeline .sr-numbers{display:flex;align-items:center;gap:14px;color:#bed1df;font-size:12px;margin-left:auto;white-space:nowrap;line-height:1.25}.sr-numbers b{color:#f3f7fe;margin-left:5px;font-size:13px;font-weight:680}
  .sr-needle{height:12px;width:2px;background:var(--gold);position:relative;margin-inline:3px}.sr-needle::before{content:'';width:6px;height:4px;background:var(--gold);position:absolute;top:-1px;left:-2px;clip-path:polygon(0 0,100% 0,50% 100%)}
  .sr-damage .sr-tip{z-index:6;position:absolute;bottom:calc(100% + var(--sr-tip-offset,49px));width:min(231px,96%);padding:10px 12px;border:1px solid #58778b;border-radius:8px;background:#081621;box-shadow:0 5px 20px #0008;font-size:13px;color:#eef7fc;pointer-events:none;line-height:1.4;overflow:hidden}
  .sr-tip>div{display:flex;justify-content:space-between;align-items:baseline;gap:6px}.sr-tip>div:first-child{font-size:13px;color:#eaf4fd;border-bottom:1px solid #34505f;padding-bottom:4px;margin-bottom:4px;font-weight:650}.sr-tip small{color:#becfdd;font-weight:400;font-size:11px}.sr-tip .sr-cool{color:var(--cyan)}.sr-tip .sr-warm{color:var(--coral)}.sr-tip .sr-when{color:var(--gold);font-size:12px;border-top:1px solid #304759;margin-top:5px;padding-top:4px}
  .sr-pane .sr-readings{display:flex;flex-wrap:wrap;gap:4px 13px;margin:0 0 9px;font-size:13px;color:var(--muted)}.sr-pane .sr-readings b{color:var(--text);margin-left:5px}
  .sr-compact .sr-plot{height:100%}.sr-timeline.sr-compact .bm-transport{grid-template-rows:auto minmax(0,1fr)}
  .sr-timeline .sr-ally-total b{color:#80e8a7}:root[data-theme=studio-light] .sr-timeline .sr-ally-total b{color:#146c3a}
  @container transport (max-width:800px){.sr-bottom-key{gap:11px;padding-inline:9px}.sr-bottom-key .sr-guide{display:none}.sr-timeline .sr-numbers{gap:8px}}
  @container transport (max-width:685px){.sr-timeline .sr-numbers{display:none}.sr-bottom-key{justify-content:space-around}.sr-bottom-key .sr-guide{display:flex}.sr-plot{grid-template-columns:165px minmax(0,1fr)}.sr-readout{padding-inline:7px}.sr-readout span{font-size:12px}.sr-readout strong{font-size:15px}}
  @container transport (max-width:525px){.sr-plot{grid-template-columns:115px minmax(0,1fr);height:84px}.sr-readout{grid-template-columns:1fr;gap:1px;padding:2px 8px}.sr-readout strong{font-size:16px;text-align:left}.sr-readout small,.sr-readout .sr-long,.sr-bottom-key .sr-guide{display:none}.sr-readout .sr-short{display:inline}.sr-bottom-key{padding:4px 7px;min-height:23px;gap:3px;justify-content:space-between}.sr-bottom-key>span{gap:4px}.sr-bottom-key .sr-short{display:inline}.sr-bottom-key .sr-long{display:none}.sr-compact .sr-plot{height:100%}}
  @container transport (max-width:340px){.sr-plot{grid-template-columns:101px minmax(0,1fr)}.sr-readout{padding-inline:5px}.sr-readout span{font-size:11px}.sr-bottom-key{font-size:11px;padding-inline:5px}.sr-bottom-key>span{gap:3px}.sr-readout strong{font-size:14px}}
  @media(max-height:690px){.sr-timeline:not(.sr-compact) .sr-plot{height:74px}.sr-bottom-key{min-height:21px;padding-block:2px}.sr-timeline .bm-transport{row-gap:2px}.sr-readout small{font-size:11px}}
  @media(max-height:520px){.sr-timeline:not(.sr-compact) .sr-plot{height:65px}.sr-timeline .sr-readout strong{font-size:14px}.sr-timeline input[data-sr-scrub]{min-height:20px}.sr-timeline .sr-bottom-key{font-size:11px}.sr-timeline .sr-readout span{font-size:11px}}
  @media(max-width:420px){.sr-headline{gap:6px;font-size:11px}dialog#drilldown:has(.sr-timeline) .drill-head{gap:6px}dialog#drilldown:has(.sr-timeline) #drill-close{padding-inline:8px}}
  @media(max-width:360px){.sr-headline .sr-ally-total{display:none}}
  @media(max-width:480px) and (min-height:521px){.sr-timeline:not(.sr-compact){grid-template-rows:minmax(0,68%) minmax(0,1fr)}.sr-timeline .bm-transport{padding:4px 5px;row-gap:1px}}
  @media(max-width:700px) and (max-height:700px) and (min-height:521px){
    .sr-timeline:not(.sr-compact){grid-template-rows:minmax(0,70%) minmax(0,1fr)}
    .sr-timeline .bm-wrap .bm-top{gap:3px;padding:3px 5px}.sr-timeline .bm-wrap .bm-name{line-height:1.15}
    .sr-timeline .bm-wrap .bm-nav svg{display:none}.sr-timeline .bm-wrap .bm-nav button{min-height:29px;padding:3px 2px;font-size:12px}
    .sr-timeline .bm-wrap .bm-foot{display:flex;padding:3px 5px}.sr-timeline .bm-wrap .bm-legend{gap:3px 7px;font-size:11px}
    .sr-timeline .bm-wrap .bm-scale{display:none}.sr-timeline .bm-wrap .bm-overview{width:42px}
    .sr-timeline .sr-controls :is(button,select){min-height:30px}.sr-timeline .bm-deck input[data-sr-scrub]{min-height:20px}
    .sr-timeline:not(.sr-compact) .sr-plot{height:66px}.sr-timeline .sr-tabs button{min-height:35px}
  }
  @media(max-height:520px){.sr-timeline .bm-deck input[data-sr-scrub]{min-height:16px}.sr-timeline .bm-transport{row-gap:1px;padding-block:3px}.sr-timeline .bm-deck{gap:4px}}
  @media(max-height:390px){.sr-damage .sr-tip{font-size:11px;padding:6px 10px;line-height:1.2}.sr-damage .sr-tip>div:first-child{font-size:11px}}
  @media(max-height:370px){.sr-timeline .bm-wrap .bm-tools button{min-height:27px;width:29px}.sr-timeline .bm-wrap .bm-overview{width:42px}}
  .sr-timeline .sr-stop-filters{display:flex;flex-wrap:wrap;gap:5px;margin:0 0 9px}
  .sr-timeline .sr-stop-filters [data-cast-filter]{flex:1 0 auto;font-size:12px;font-weight:580;line-height:1.2;padding:5px 8px;min-height:33px;white-space:nowrap;border:1px solid var(--line);background:var(--panel-2);color:var(--text);border-radius:6px}
  .sr-stop-filters b{margin-left:3px;font-variant-numeric:tabular-nums}.sr-timeline{--sr-blocked:#ff959d;--sr-cancel:#f6c56e}
  :root[data-theme=studio-light] .sr-timeline{--sr-blocked:#a42436;--sr-cancel:#834800}
  .sr-timeline [data-cast-filter=interrupted],.sr-timeline [data-cause=interrupted] .sr-stop-from{color:var(--sr-blocked)}
  .sr-timeline [data-cast-filter=cancelled],.sr-timeline [data-cause=cancelled] .sr-stop-from{color:var(--sr-cancel)}
  .sr-timeline .sr-stop-filters [data-cast-filter=interrupted]{color:var(--sr-blocked)}.sr-timeline .sr-stop-filters [data-cast-filter=cancelled]{color:var(--sr-cancel)}
  .sr-timeline .sr-stop-filters [data-cast-filter][aria-pressed=true]{border-color:currentColor;background:color-mix(in srgb,currentColor 10%,var(--panel))}
  .sr-timeline .sr-stops .sr-stop{display:grid;grid-template-columns:auto minmax(0,1fr);align-items:baseline;gap:10px;margin:0 0 6px;width:100%;border:1px solid var(--line);padding:7px 9px;text-align:left;font:13px/1.38 'Segoe UI',Arial,sans-serif;letter-spacing:0;background:var(--panel-2);color:var(--text);overflow-wrap:anywhere}
  .sr-timeline .sr-stops .sr-stop:hover,.sr-timeline .sr-stops .sr-stop[aria-current=true]{border-color:var(--accent);color:var(--text);background:color-mix(in srgb,var(--accent) 8%,var(--panel))}
  .sr-stop time{color:var(--accent);font-weight:600;font-variant-numeric:tabular-nums}.sr-stop b,.sr-stop small,.sr-stop .sr-stop-from{display:block}.sr-stop small{color:var(--muted);font-size:12px}.sr-stop .sr-stop-from{font-weight:600}
  @media(pointer:coarse){.sr-timeline .sr-stop-filters [data-cast-filter]{min-height:38px}}
  `;
  function srClock(n) {
    if(n==null)return '—';var t=Math.max(0,Math.floor(n/1000));return Math.floor(t/60)+':'+String(t%60).padStart(2,'0');
  }
  function srButton(ix,ms,text) {
    var at=ms==null?'':' data-sr-start="'+Number(ms)+'"';
    return '<button type="button" class="sr-watch"'+at+drillAttrs('fight-row','Fight '+Number(ix),'','Recorded combat events',String(ix))+'>'+esc(text||('Fight '+ix))+'</button>';
  }
  function srLinks(ids) {return '<div class="sr-row">'+ids.map(function(ix){return srButton(ix,null);}).join('')+'</div>';}
  function srMetrics(stats,who) {
    var kinds={dn:'Downs / 10 min',dead:'Deaths / 10 min',burst:'Burst DPS',strips:'Strips / min',cleanses:'Cleanses / min',cc:'CC / min'};
    var keys=Object.keys(kinds).filter(function(k){return stats&&stats[k];});
    if(!keys.length)return '';
    return '<div><div class="sr-metric sr-muted"><span>Per player</span><b>'+esc(who)+'</b><b>Rest</b></div>'+keys.map(function(k){return '<div class="sr-metric"><span>'+kinds[k]+'</span><b>'+fmt(stats[k][0])+'</b><span>'+fmt(stats[k][1])+'</span></div>';}).join('')+'</div>';
  }
  function srSynergy(s) {
    if(!s||!s.covered)return '';
    var text='<div class="sr-sub"><div class="sr-split"><h3>Squad Synergy</h3><small>'+fmt(s.covered)+(s.covered===1?' fight':' fights')+' with complete parties · '+fmt(s.lineups)+(s.lineups===1?' distinct lineup':' distinct lineups')+'</small></div>';
    var row=s.squad, dn=row.metrics.dn, dead=row.metrics.dead;
    if(dn&&row.fights>1){
      text+='<div class="sr-call">Across <b>'+fmt(row.fights)+' fights</b>, members of recurring parties went down <b>'+fmt(dn[0])+'</b> times per 10 player-minutes. Other squadmates in those fights: <b>'+fmt(dn[1])+'</b>.'+(dead?' Deaths were '+fmt(dead[0])+' vs '+fmt(dead[1])+'.':'')+'</div>';
    }else if(!s.recurring.length){text+='<p>'+(s.covered===1?'Add a second fight to compare returning lineups.':'No five players repeated as a group on the same specializations.')+'</p>';}
    else text+='<p>'+fmt(s.recurring.length)+' lineups repeated across '+fmt(s.repeat_fights)+' fights. A lineup follows the same players and specializations, even if the party number changes.</p>';
    if(s.swaps.length){
      var swaps=s.swaps.map(function(x){return '<p><b>'+x.specs.map(esc).join(' · ')+'</b></p><div class="sr-lineups">'+x.sides.map(function(y){return '<div class="sr-lineup"><b>With '+esc(y.fifth)+'</b><small>'+fmt(y.fights)+' fights · '+fmt(y.days)+' dates · '+fmt(y.pm)+' player-min</small>'+srMetrics(y.core,'Core')+srLinks(y.ids)+'</div>';}).join('')+'</div>';});
      text+='<details><summary>Same four players, different fifth · '+fmt(s.swaps.length)+' comparisons</summary><p class="sr-muted">The same four players kept their specializations. The rest excludes their fifth. Matchups also changed, so a difference cannot be credited to one player.</p>'+swaps.join('')+'</details>';
    }
    if(s.recurring.length){
      text+='<details><summary>Recurring lineups · '+fmt(s.recurring.length)+'</summary><p class="sr-muted">Most fights first. Each group is compared with other squadmates in the same fights. Burst DPS uses the squad’s strongest three seconds. Rates use full fight time.</p><div class="sr-lineups">'+s.recurring.map(function(r){return '<div class="sr-lineup"><b>'+esc(r.label)+' · '+fmt(r.fights)+' fights</b><span>'+r.specs.map(esc).join(' · ')+'</span><small>'+fmt(r.pm)+' player-min · '+fmt(r.days)+' dates'+(r.known_odds?' · Outnumbered in '+fmt(r.outnumbered)+' of '+fmt(r.known_odds):'')+'</small>'+srMetrics(r.metrics,'Five')+'<details><summary>Fights</summary>'+srLinks(r.ids)+'</details></div>';}).join('')+'</div></details>';
    }
    if(s.incomplete||s.unresolved) text+='<small>Excluded: '+fmt(s.incomplete)+' partial or oversized '+(s.incomplete===1?'party':'parties')+' and '+fmt(s.unresolved)+' with unclear membership.</small>';
    return text+'</div>';
  }
  function srCompare(c) {
    if(!c||!c.pairs.length)return '';
    var p=c.pairs,m=c.metrics,d=m.find(function(x){return x.metric.startsWith('Squad downs');}),a=m.find(function(x){return x.metric.startsWith('Stability');});
    var intro='';
    if(d)intro='In the five seconds after the heaviest exchange, the squad averaged <b>'+fmt(d.win)+' downs in wins</b> and <b>'+fmt(d.loss)+' in losses</b>.';
    if(a&&a.n>=3&&a.higher>=Math.ceil(a.n*.7)&&a.win-a.loss>5)intro+=' Stability covered more of the squad in '+fmt(a.higher)+' of '+fmt(a.n)+' wins than in their paired losses. Check when it landed in the clips below.';
    function pair(x){var max=Math.max(x.win,x.loss,1);return '<div class="sr-compare"><b>'+esc(x.metric)+'</b><small>'+fmt(x.n)+' matched pairs</small>'+['win','loss'].map(function(k){return '<span>'+(k==='win'?'Wins':'Losses')+'<strong>'+fmt(x[k])+'</strong></span><i style="width:'+(100*x[k]/max)+'%"></i>';}).join('')+'</div>';}
    function jump(ix){var f=model.combat_review.fights.find(function(row){return row.index===ix;});return srButton(ix,f.burst_ms,'Fight '+ix+' · '+srClock(f.burst_ms));}
    return '<div class="sr-sub"><div class="sr-split"><h3>Similar matchups</h3><small>'+fmt(p.length)+(p.length===1?' pair':' pairs')+' · wins vs losses</small></div><p>'+intro+'</p><div class="sr-comparisons">'+m.slice(0,3).map(pair).join('')+'</div><details><summary>Compare exchanges and open supporting fights</summary><p class="sr-muted">Similar squad size, friendly count and largest opposing side. No fight is reused. Results compare observed enemy and squad deaths. Exchanges show the three busiest seconds for incoming damage. Stability is measured at the midpoint of the hardest second.</p><div class="sr-comparisons">'+m.slice(3).map(pair).join('')+'</div>'+p.map(function(x){return '<div class="sr-row">Win '+jump(x[0])+' Loss '+jump(x[1])+'</div>';}).join('')+'</details></div>';
  }
  function srReview() {
    var r=model&&model.combat_review;if(!r||!r.fights.length)return '';
    var buttons=r.plays.map(function(p){return '<article class="sr-play"><b class="sr-kicker">'+esc(p.category)+'</b><b>Fight '+fmt(p.index)+' · '+srClock(p.ms)+'</b><p>'+esc(p.text)+'</p>'+srButton(p.index,p.ms,r.compact?'See this moment':'Watch this moment')+'</article>';}).join('');
    return '<section class="sr-review"><div class="sr-split"><h2>'+(buttons?'Plays of the Session':'Fight momentum')+'</h2><small>'+fmt(r.fights.length)+(r.fights.length===1?' timeline':' timelines')+(r.compact?' · compact copy':'')+'</small></div>'+(buttons?'<div class="sr-playgrid">'+buttons+'</div>':'')+
      '<details><summary>Open any fight'+(r.compact?' timeline':' replay')+'</summary>'+srLinks(r.fights.map(function(f){return f.index;}))+'</details>'+srCompare(r.comparison)+srSynergy(r.synergy)+'</section>';
  }
  function trackName(p,i){return (p.squad||p.ally)?p.label:'Enemy '+(i+1);}
  function srTimeline(ix,stats) {
    var r=model&&model.combat_review;if(!r)return '';
    var f=r.fights.find(function(q){return q.index===Number(ix);});if(!f)return '';
    var x=f.exchange,playable=(f.tracks||[]).some(function(a){return a.xy.length;});
    function jump(t,label){return t==null?'':'<button type="button" data-sr-jump="'+Number(t)+'">'+esc(label)+' '+srClock(t)+'</button>';}
    function eventRow(label,arr){
      if(arr==null)return '';
      var side=label.startsWith('Enemy')?'enemy':'squad';
      var buttons=arr.map(function(t,n){
        var exact=srClock(t)+'.'+String(t%1000).padStart(3,'0');
        var caption=label+' · '+(n+1)+' of '+arr.length+' · '+exact;
        return '<button type="button" data-sr-jump="'+Number(t)+'" title="'+esc(caption)+'" aria-label="'+esc(caption)+'">'+srClock(t)+'.'+Math.floor(t%1000/100)+'</button>';
      }).join('');
      return '<section class="sr-lane" data-side="'+side+'"><h3 class="sr-lane-name"><span class="sr-side" aria-hidden="true"></span>'+label+' <strong>'+fmt(arr.length)+'</strong></h3>'+(buttons?'<div class="sr-times">'+buttons+'</div>':'')+'</section>';
    }
    var intro=x?'<b>'+srClock(x.ms)+'–'+srClock(x.ms+3000)+'</b> · '+fmt(x.in)+' incoming damage'+(x.out==null?'':' vs '+fmt(x.out)+' dealt to enemy players')+(x.strips!=null?' · '+fmt(x.strips)+' strips':'')+(x.cc!=null?' · '+fmt(x.cc)+' CC events':'')+'. ':'';
    if(x&&x.downs!=null&&x.enemy_downs!=null)intro+='Downs in the next five seconds: '+fmt(x.downs)+' squad, '+fmt(x.enemy_downs)+' enemy. ';
    if(f.first){intro+=(f.first==='tie'?'Both sides went down at the same time.':(f.first==='enemy'?'An enemy':'A squad member')+' went down first.');}
    var cov=Object.entries({stab:'Stability',aegis:'Aegis',dist:'Distortion',prot:'Protection'}).filter(function(k){return f.coverage[k[0]];}).map(function(k){var ab=f.coverage[k[0]];return k[1]+' '+ab[0]+'/'+ab[1];});
    var controls='<div class="bm-transport">'+
      '<div class="sr-row sr-controls"><button type="button" data-sr-play>Play</button><button type="button" data-sr-skip="-5000" aria-label="Back five seconds">−5 s</button><button type="button" data-sr-skip="5000" aria-label="Forward five seconds">+5 s</button><select aria-label="Playback speed" data-sr-speed>'+[.25,.5,1,2,4].map(function(k){return '<option '+(k===1?'selected':'')+' value="'+k+'">'+k+'×</option>';}).join('')+'</select><button class="sr-restore" type="button" data-sr-restore>Events</button></div>'+
      '<input type="range" data-sr-scrub min="0" max="'+Number(f.ms)+'" step="1" value="0" aria-label="Fight position in milliseconds">'+
      '<span class="sr-now"><output data-sr-clock></output><span class="sr-duration"> / '+srClock(f.ms)+'</span></span>'+
      '<section class="sr-damage" aria-label="Squad damage per second and down events">'+
      '<div class="sr-plot"><div class="sr-rail">'+
      '<div class="sr-readout"><span class="sr-long">Damage dealt</span><span class="sr-short">Dealt to enemies</span><strong data-sr-dealt>—</strong><small>Squad → enemy players</small></div>'+
      '<div class="sr-readout"><span class="sr-long">Damage taken</span><span class="sr-short">Taken by squad</span><strong data-sr-taken>—</strong><small>All sources → squad</small></div></div>'+
      '<div class="sr-rate"><canvas data-sr-chart class="sr-strip" role="slider" tabindex="0" aria-valuemin="0" aria-valuemax="'+Number(f.ms)+'" aria-label="Replay time. Upper bars: squad damage to enemy players per second. Lower bars: squad damage taken from all sources. Triangles: enemy downs. Circles: squad downs. Use arrow keys to move one second."></canvas></div></div>'+
      '<div class="sr-bottom-key"><span><svg width="14" height="13" viewBox="0 0 14 13" aria-hidden="true"><path d="M1 8V4h3v4zm5 0V0h3v8zm5 0V3h3v5z" fill="var(--cyan)"/><path d="M1 9h3v4H1zm5 0h3v2H6zm5 0h3v3h-3z" fill="var(--coral)"/></svg><span class="sr-long">Bars: damage per second</span><span class="sr-short">Damage / sec</span></span>'+
      '<span><svg width="11" height="10" viewBox="0 0 11 10" aria-hidden="true"><path d="M5.5 0 11 10H0Z" fill="var(--coral)"/></svg>Enemy down</span>'+
      '<span><svg width="10" height="10" aria-hidden="true"><circle cx="5" cy="5" r="4.4" fill="var(--cyan)"/></svg>Squad down</span>'+
      '<span class="sr-guide"><i class="sr-needle" aria-hidden="true"></i>Playhead</span><div class="sr-numbers" data-sr-numbers></div></div>'+
      '<div data-sr-tip class="sr-tip" role="tooltip" hidden></div></section></div>';
    var jumps='<div class="sr-moment">'+jump(f.burst_ms,'Burst')+jump(f.peak_in_ms,'Peak hit')+'</div>';
    var lanes=[['Squad downs',f.downs],['Enemy downs',f.enemy_downs],['Squad deaths',f.deaths],['Enemy deaths',f.enemy_deaths],['Squad up',f.recoveries],['Enemy up',f.enemy_recoveries]];
    var rows=lanes.map(function(pair){return eventRow(pair[0],pair[1]);}).join('');
    var events=jumps+'<div class="sr-event-list" role="group" aria-label="Downs, deaths and recoveries">'+(rows||'<p class="sr-muted">No event times recorded.</p>')+'</div>';
    if(f.recoveries||f.enemy_recoveries)events+='<p class="sr-muted">Up means downstate ended without a nearby death or disconnect. It doesn’t identify a reviver.</p>';
    var members=playable?'<label for="sr-follow">Focus player</label><select id="sr-follow" aria-label="Focus player" data-sr-member><option value="all">Whole squad</option>'+f.tracks.map(function(p,i){return '<option value="'+i+'">'+esc(trackName(p,i))+' · '+esc(p.spec)+(p.tag?' · Commander':'')+'</option>';}).join('')+'</select><div class="sr-desc" data-sr-focus></div><h3 data-sr-casttitle>Squad casts</h3><div class="sr-stop-filters" data-sr-filters role="group" aria-label="Recent casts or stopped casts across this fight"></div><div class="sr-stops" data-sr-stops hidden></div><div data-sr-casts class="sr-cast-list"></div>':'';
    var totals='<div class="sr-readings" data-sr-readings></div>'+stats+'<div class="sr-explain"><h3>Fight momentum</h3><p>'+intro+'</p>'+(cov.length?'<p class="sr-muted">At '+srClock(f.peak_in_ms)+' · active members with a recorded state: '+cov.join(' · ')+'</p>':'')+'<p class="sr-muted">Each bar is one second. The top row counts damage your squad dealt to enemy players. The bottom row counts everything your squad took, from all sources. Both rows use the same scale. Down markers show who went down, not who caused it.</p></div>';
    var panes=[['events','Events',events]];
    if(playable)panes.push(['players','Players &amp; casts',members]);
    panes.push(['stats','Stats',totals]);
    var tabs=panes.map(function(p,i){return '<button type="button" role="tab" id="sr-tab-'+p[0]+'" aria-controls="sr-pane-'+p[0]+'" data-sr-tab="'+p[0]+'" aria-selected="'+(i===0)+'" tabindex="'+(i?-1:0)+'">'+p[1]+'</button>';}).join('');
    var panels=panes.map(function(p,i){return '<div class="sr-pane" role="tabpanel" id="sr-pane-'+p[0]+'" aria-labelledby="sr-tab-'+p[0]+'" tabindex="0"'+(i?' hidden':'')+'>'+p[2]+'</div>';}).join('');
    return '<section class="sr-timeline'+(playable?'':' sr-compact')+'" data-sr-timeline data-index="'+Number(ix)+'">'+
      '<div class="bm-deck">'+(playable?BattleMap.html():'')+controls+'</div>'+
      '<aside class="sr-sidebar" aria-label="Fight details"><div class="sr-tabs" role="tablist" aria-label="Fight panels">'+tabs+'</div>'+panels+'</aside></section>';
  }
  function srBind(doc,trigger) {
    if(doc.__srStop) doc.__srStop();
    var box=doc.querySelector('[data-sr-timeline]');if(!box)return;
    var r=model.combat_review,f=r.fights.find(function(x){return x.index===Number(box.dataset.index);});if(!f)return;
    var one=function(s){return box.querySelector('[data-sr-'+s+']');};
    var dlg=doc.getElementById('drilldown'),scrub=one('scrub'),play=one('play'),speed=one('speed'),map=one('map'),chart=one('chart');
    var now=0,id=0,last=0,mounted=true,lastTick=-1,actor=null,camera=null;
    // Let the replay own the available viewport; leave other drilldowns alone.
    document.body.classList.add('replay-open');
    var headline=doc.createElement('div');headline.className='sr-headline';
    headline.innerHTML='<span><b>'+fmt(f.squad)+'</b> squad</span>'+(f.friendly>f.squad?'<span class="sr-ally-total" title="Friendly players outside the squad"><b>'+fmt(f.friendly-f.squad)+'</b> allies</span>':'')+'<span><b>'+fmt(f.enemy)+'</b> enemies</span><span class="sr-optional">'+srClock(f.ms)+'</span>';
    dlg.querySelector('.drill-head').insertBefore(headline,doc.getElementById('drill-close'));
    var tabs=Array.from(box.querySelectorAll('[data-sr-tab]'));
    function showPane(key,focus){
      tabs.forEach(function(tab){
        var on=tab.dataset.srTab===key;
        tab.setAttribute('aria-selected',String(on));tab.tabIndex=on?0:-1;
        doc.getElementById(tab.getAttribute('aria-controls')).hidden=!on;
        if(on&&focus)tab.focus({preventScroll:true});
      });
    }
    tabs.forEach(function(tab,index){
      tab.addEventListener('click',function(){showPane(tab.dataset.srTab,false);});
      tab.addEventListener('keydown',function(e){
        var to={ArrowLeft:(index+tabs.length-1)%tabs.length,ArrowRight:(index+1)%tabs.length,Home:0,End:tabs.length-1}[e.key];
        if(typeof to==='number'){e.preventDefault();e.stopPropagation();showPane(tabs[to].dataset.srTab,true);}
      });
    });
    one('restore').addEventListener('click',function(){
      box.querySelector('[data-bm-action=expand]').click();showPane('events',true);
    });
    var selectedTime=null;
    function selectTime(target){
      if(selectedTime)selectedTime.removeAttribute('aria-current');
      selectedTime=target;
      if(target)target.setAttribute('aria-current','true');
    }
    var casts=[];(f.tracks||[]).forEach(function(p,ix){p.casts.forEach(function(x){casts.push([x[0],ix,x[2]]);});});casts.sort(function(a,b){return a[0]-b[0];});
    function fit(c){var ratio=Math.min(2,doc.defaultView.devicePixelRatio||1),w=Math.max(1,Math.round(c.clientWidth)),h=Math.max(1,Math.round(c.clientHeight));
      if(c.width!==Math.round(w*ratio)||c.height!==Math.round(h*ratio)){c.width=Math.round(w*ratio);c.height=Math.round(h*ratio);}
      var ctx=c.getContext('2d');ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,w,h);return [ctx,w,h];}
    // A column is one complete second of measured squad damage. Do not stretch the
    // final full second into a partial tail or substitute zero for a missing lane.
    const tip=one('tip'),meter=box.querySelector('.sr-damage');
    const cyan='#65e0f4',coral='#ff929a',gold='#ffdb83';
    const groups=[{values:f.out,events:f.enemy_downs,ink:cyan,sign:1},{values:f.in,events:f.downs,ink:coral,sign:-1}];
    let maximum=1,hoverMoment=null,background=null,cacheKey='',lastSecond=-1,gesture=null;
    for(const lane of groups)for(const v of lane.values||[])if(Number.isFinite(v))maximum=Math.max(maximum,v);
    const countAt=(arr,i)=>arr==null?null:arr.reduce((n,t)=>n+Number(Math.floor(t/1000)===i),0);
    const amount=(arr,i)=>arr&&Number.isFinite(arr[i])?fmt(arr[i]):'—';
    const secondsAt=t=>Math.floor(Math.min(f.ms-1,Math.max(0,t))/1000);
    const eventClock=t=>srClock(t)+'.'+String(t%1000).padStart(3,'0');
    const secondLabel=i=>srClock(1000*i)+' – '+(1000*(i+1)>f.ms?eventClock(f.ms):srClock(1000*(i+1)));
    function readings(i){
      const out=amount(f.out,i),taken=amount(f.in,i);
      one('dealt').textContent=out;one('taken').textContent=taken;
      const extra=[['strips','Boon strips'],['cc','CC events']].filter(k=>f[k[0]]!=null).map(k=>'<span>'+k[1]+'<b>'+amount(f[k[0]],i)+'</b></span>').join('');
      one('numbers').innerHTML=extra;
      one('readings').innerHTML='<span>Damage dealt / s<b>'+out+'</b></span><span>Damage taken / s<b>'+taken+'</b></span>'+extra;
      chart.setAttribute('aria-valuetext',secondLabel(i)+'. Damage dealt '+out+', taken '+taken+'. Enemy downs '+fmt(countAt(f.enemy_downs,i))+', squad downs '+fmt(countAt(f.downs,i))+'.');
    }
    function drawStrip(g,w,h){
      const mid=h/2,gap=h<75?7:8,pad=h<75?10:13,scale=Math.max(1,mid-gap-pad-1)/maximum,step=w*1000/f.ms;
      g.fillStyle='#0a1824';g.fillRect(0,0,w,h);g.fillStyle='#1a1b29';g.fillRect(0,mid,w,h-mid);
      const seconds=f.ms/1000,interval=[1,2,5,10,15,20,30,45,60,90,120,180,240,300,600,1200,1800,3600,7200,14400,43200,86400].find(n=>n*step>=Math.min(78,Math.max(54,w/7)))||86400;
      g.fillStyle='#93b3c324';for(let i=interval;i<seconds;i+=interval)g.fillRect(Math.floor(i*step),0,1,h);
      for(const a of groups){
        const top=a.sign===1,base=mid-a.sign*gap,edge=top?pad:h-pad;
        const ramp=g.createLinearGradient(0,base,0,edge);ramp.addColorStop(0,top?'#2099b5':'#b94d67');ramp.addColorStop(1,a.ink);
        const list=a.values||[];g.fillStyle=ramp;
        for(let i=0;i<list.length;i++){
          const value=list[i];if(!Number.isFinite(value)||value<=0)continue;
          const size=Math.max(.8,scale*value),x=i*step,bw=Math.max(.8,step-Math.min(1.8,step*.14));
          g.fillRect(x,base,bw,-a.sign*size);
          if(size>2){g.fillStyle=a.ink;g.fillRect(x,base-a.sign*size,bw,a.sign*1.2);g.fillStyle=ramp;}
        }
        if(!list.length){g.font='12px "Segoe UI",Arial,sans-serif';g.fillStyle='#c0ced9';g.textAlign='center';g.fillText('Damage not recorded',w/2,top?mid*.6:mid*1.6);}
        g.fillStyle=top?coral:cyan;g.lineWidth=1;g.strokeStyle='#06101c';
        for(const t of a.events||[]){
          const x=t*w/f.ms,y=top?pad/2:h-pad/2,r=h<75?3.25:4.2;
          g.beginPath();if(top){g.moveTo(x,y-r);g.lineTo(x+r,y+r*.8);g.lineTo(x-r,y+r*.8);g.closePath();}else g.arc(x,y,r-.5,0,Math.PI*2);
          g.fill();g.stroke();
        }
      }
      g.fillStyle='#0a141f';g.fillRect(0,mid-gap,w,2*gap);g.fillStyle='#314455';g.fillRect(0,mid-gap,w,1);g.fillRect(0,mid+gap-1,w,1);
      g.fillStyle='#b0c5d4';g.font='500 '+(h<75?10:11)+'px Consolas,monospace';g.textBaseline='middle';g.textAlign='left';g.fillText('0:00',4,mid+.5);
      g.textAlign='center';for(let i=interval;i<seconds;i+=interval)if(i*step<w-46&&i*step>42)g.fillText(srClock(i*1000),i*step,mid+.5);
      g.textAlign='right';g.fillText(srClock(f.ms),w-4,mid+.5);
    }
    function series(){
      const [g,w,h]=fit(chart),ratio=g.getTransform().a,key=[chart.width,chart.height,ratio].join(':');
      if(cacheKey!==key){
        cacheKey=key;background=doc.createElement('canvas');background.width=chart.width;background.height=chart.height;
        const bg=background.getContext('2d');bg.setTransform(ratio,0,0,ratio,0,0);drawStrip(bg,w,h);
      }
      g.drawImage(background,0,0,w,h);const x=Math.min(w-1,Math.max(1,now*w/f.ms));
      const start=secondsAt(now)*1000*w/f.ms;g.fillStyle='#ffde8e1a';g.fillRect(start,0,1000*w/f.ms,h);
      g.fillStyle='#07121eaa';g.fillRect(x-2,0,4,h);g.fillStyle=gold;g.fillRect(x-1,0,2,h);
      g.beginPath();g.moveTo(x-4,0);g.lineTo(x+4,0);g.lineTo(x,6);g.closePath();g.fill();
      if(hoverMoment){const sx=hoverMoment.t*w/f.ms;g.strokeStyle='#f0f8ff';g.lineWidth=1.3;g.setLineDash([3,3]);g.beginPath();g.moveTo(sx,0);g.lineTo(sx,h);g.stroke();g.setLineDash([]);}
      chart.setAttribute('aria-valuenow',String(now));const i=secondsAt(now);if(i!==lastSecond){lastSecond=i;readings(i);}
    }
    function locate(e){
      const b=chart.getBoundingClientRect(),x=Math.max(0,Math.min(b.width,e.clientX-b.left)),y=e.clientY-b.top;
      const top=y<=12,low=y>=b.height-12,list=top?f.enemy_downs:low?f.downs:null;
      let t=Math.round(x/b.width*f.ms),nearest=e.pointerType==='touch'?9:5,mark='';
      for(const time of list||[]){const dist=Math.abs(time*b.width/f.ms-x);if(dist<nearest){t=time;nearest=dist;mark=top?'Enemy down':'Squad down';}}
      return {t,mark};
    }
    function inspectMoment(pos){
      hoverMoment=pos;const i=secondsAt(pos.t);
      const line=(label,value,cl='')=>'<div class="'+cl+'"><span>'+label+'</span><b>'+value+'</b></div>';
      tip.innerHTML='<div><span>'+secondLabel(i)+'</span><small>'+(1000*(i+1)>f.ms?'Partial second':'1 second')+'</small></div>'+
        line('Dealt to enemy players',amount(f.out,i),'sr-cool')+line('Taken by squad',amount(f.in,i),'sr-warm')+
        line('Enemy downs',fmt(countAt(f.enemy_downs,i)))+line('Squad downs',fmt(countAt(f.downs,i)))+
        (pos.mark?line(pos.mark,eventClock(pos.t),'sr-when'):'');
      tip.hidden=false;const b=chart.getBoundingClientRect(),rect=meter.getBoundingClientRect();
      const controlTop=box.querySelector('.sr-controls').getBoundingClientRect().top;
      tip.style.setProperty('--sr-tip-offset',Math.ceil(rect.top-controlTop+12)+'px');
      tip.style.left=Math.max(0,Math.min(meter.clientWidth-tip.offsetWidth,b.left-rect.left+b.width*pos.t/f.ms-tip.offsetWidth/2))+'px';series();
    }
    function dismissMoment(){if(!mounted||!hoverMoment)return;hoverMoment=null;tip.hidden=true;series();}
    chart.addEventListener('pointerdown',function(e){if(!e.isPrimary||e.button!==0)return;gesture=e.pointerId;chart.setPointerCapture(gesture);const p=locate(e);jump(p.t);inspectMoment(p);});
    chart.addEventListener('pointermove',function(e){if(!e.isPrimary)return;const p=locate(e);if(gesture===e.pointerId)jump(p.t);if(e.pointerType!=='touch'||gesture===e.pointerId)inspectMoment(p);});
    chart.addEventListener('pointerup',function(e){if(gesture!==e.pointerId)return;const p=locate(e);gesture=null;jump(p.t);inspectMoment(p);});
    chart.addEventListener('pointercancel',function(){gesture=null;dismissMoment();});
    chart.addEventListener('lostpointercapture',function(){gesture=null;});
    // Touch generates a pointerleave on release. Keep its details until the
    // next interaction instead of flashing them while the finger is down.
    chart.addEventListener('pointerleave',function(e){if(gesture==null&&e.pointerType!=='touch')dismissMoment();});
    box.addEventListener('pointerdown',function(e){if(e.target!==chart)dismissMoment();},true);
    chart.addEventListener('blur',dismissMoment);
    chart.addEventListener('keydown',function(e){
      const delta=e.shiftKey?5000:1000,dest={ArrowLeft:now-delta,ArrowDown:now-delta,ArrowRight:now+delta,ArrowUp:now+delta,Home:0,End:f.ms};
      if(e.key==='Escape'&&hoverMoment){e.preventDefault();e.stopPropagation();dismissMoment();return;}
      if(!Object.hasOwn(dest,e.key))return;e.preventDefault();e.stopPropagation();jump(dest[e.key]);inspectMoment({t:now,mark:''});
    });
    function active(rows,ms){return rows&&rows.some(function(x){return x[0]<=ms&&x[1]>ms;});}
    function sample(track,ms){
      var t=track.row,n=2*(Math.floor(ms/f.poll)-t.first);
      if(ms<t.start||ms>=t.end||active(t.dc,ms)||n<0||n+1>=t.xy.length||!Number.isFinite(t.xy[n])||!Number.isFinite(t.xy[n+1]))return null;
      return [t.xy[n],t.xy[n+1]];
    }
    function state(lane){var v;for(var pair of (lane||[])){if(pair[0]>now)break;v=pair[1];}return v;}
    function describe(own,foes,focus,allies){
      var body='';
      if(actor){var hp=state(actor.hp);body='<b>'+esc(trackName(actor,f.tracks.indexOf(actor)))+'</b> · '+esc(actor.spec)+(actor.ally?' · Outside squad':'')+'<br>'+(focus?(focus.dead?'Dead':focus.down?'Down':hp!=null?'Health '+fmt(hp)+'%':'Tracked'):'No position at this time');
        Object.entries({stab:'Stability',aegis:'Aegis',dist:'Distortion',prot:'Protection'}).forEach(function(k){if(state(actor.effects[k[0]])>0)body+=' · '+k[1];});
      }else body='<b>'+fmt(own)+'</b> squad · <b>'+fmt(allies)+'</b> allies outside squad · <b>'+fmt(foes)+'</b> enemies';
      var detail=one('focus');if(detail.__srHTML!==body){detail.innerHTML=body;detail.__srHTML=body;}
    }
    let castView='recent',stopRows=[],shownStops=60;
    const causes=[['interrupted','Interrupted'],['cancelled','Cancelled'],['unknown','Cause unknown']];
    function causeOf(x){return x[3]===null?'unknown':x[3]===0?'cancelled':'interrupted';}
    function stopName([end,start,skill,by]){
      if(by==null)return 'Cut short · cause unknown';
      if(by===0)return 'Cancelled';
      // An interrupt event sometimes echoes the original cast's skill ID.
      // Keep the confirmed timing, not an unsupported attribution.
      const cause=(f.skills[String(by)]||'').trim();
      const cast=(f.skills[String(skill)]||'').trim();
      if(by<0||by===skill||!cause||cause.toLowerCase()===cast.toLowerCase())return 'Interrupted · skill unclear';
      return 'Interrupted by '+cause;
    }
    function fillStops(){
      const list=one('stops'),live=castView==='recent';
      one('casts').hidden=!live;list.hidden=live;
      const heading=one('casttitle');
      heading.textContent=actor?.ally?'Ally outside squad':!actor?'Squad casts':actor.squad?'Player casts':'Enemy casts';
      if(live){list.replaceChildren();return;}
      const rows=stopRows.filter(r=>r.kind===castView);
      const description=castView==='interrupted'?'An interrupt matched the end of the cast.':castView==='cancelled'?'No interrupt matched. The log can’t tell us why the cast stopped.':'The cast ended early, but the cause couldn’t be verified.';
      const buttons=rows.slice(0,shownStops).map(({stop:q,index})=>{
        const who=f.tracks[index],name=trackName(who,index),skill=f.skills[String(q[2])]||'Skill '+q[2];
        return '<button type="button" class="sr-stop" data-cause="'+castView+'" data-sr-jump="'+Number(q[0])+'" title="Jump to '+eventClock(q[0])+'"><time>'+eventClock(q[0])+'</time><span><b>'+esc(skill)+'</b><span class="sr-stop-from">'+esc(stopName(q))+'</span><small>'+(actor?'':esc(name)+' · ')+fmt(q[0]-q[1])+' ms cast</small></span></button>';
      }).join('');
      list.innerHTML='<p class="sr-muted">'+description+' Select a time to replay it.</p>'+buttons+(rows.length>shownStops?'<button class="sr-more" type="button" data-sr-more>Show more · '+fmt(rows.length-shownStops)+' left</button>':'');
    }
    function chooseCast(view){
      castView=view;shownStops=60;
      for(const b of box.querySelectorAll('[data-cast-filter]'))b.setAttribute('aria-pressed',String(view===b.dataset.castFilter));
      fillStops();lastTick=-1;
      if(view==='recent'&&camera)drawMap();
    }
    function resetCasts(){
      stopRows=[];
      (f.tracks||[]).forEach((t,i)=>{
        if(actor?actor!==t:!t.squad)return;
        for(const stop of t.stops||[])stopRows.push({stop,index:i,kind:causeOf(stop)});
      });
      stopRows.sort((a,b)=>a.stop[0]-b.stop[0]||a.index-b.index);
      const group=one('filters');group.hidden=stopRows.length===0;
      const filters=causes.map(([kind,title])=>{
        const count=stopRows.filter(s=>s.kind===kind).length;
        return count?'<button type="button" data-cast-filter="'+kind+'">'+title+' <b>'+fmt(count)+'</b></button>':'';
      }).join('');
      group.innerHTML='<button type="button" data-cast-filter="recent">Recent</button>'+filters;
      chooseCast('recent');
    }
    if(map){
      resetCasts();
      one('filters').addEventListener('click',e=>{
        const button=e.target.closest('[data-cast-filter]');if(!button)return;
        chooseCast(button.dataset.castFilter);
        // Reveal the first result inside the cast pane, not by scrolling the map.
        const first=one(castView==='recent'?'casts':'stops').querySelector('button');
        if(!first)return;
        const pane=first.closest('.sr-pane'),bounds=pane.getBoundingClientRect(),row=first.getBoundingClientRect();
        if(row.bottom>bounds.bottom||row.top<bounds.top){
          pane.scrollTop+=Math.min(row.top-bounds.top-3,row.bottom-bounds.bottom+6);
        }
      });
      one('stops').addEventListener('click',e=>{
        if(e.target.closest('[data-sr-more]')){const scroll=one('stops').closest('.sr-pane');const y=scroll.scrollTop;shownStops+=60;fillStops();scroll.scrollTop=y;}
      });
    }
    function drawMap(){
      camera.frame(now);
      if(castView!=='recent')return;
      var tick=Math.floor(now/100);
      if(tick===lastTick)return;lastTick=tick;
      var recent=[];
      for(var ci=casts.length-1;ci>=0;ci--){var c=casts[ci];if(c[0]>now)continue;if(c[0]<now-3000)break;
        if(actor?actor===f.tracks[c[1]]:f.tracks[c[1]].squad)recent.push('<button type="button" data-sr-jump="'+Number(c[0])+'"><b>'+srClock(c[0])+' · '+esc(trackName(f.tracks[c[1]],c[1]))+'</b>'+esc(f.skills[String(c[2])]||'Skill')+'</button>');}
      var empty=actor&&actor.ally?'Allies are shown for positioning only.':actor&&!actor.casts.length?'No usable casts recorded for this player.':'No casts recorded in the last three seconds.';
      var markup=recent.join('')||'<p class="sr-muted">'+empty+'</p>';
      if(markup!==one('casts').__srHTML){one('casts').innerHTML=markup;one('casts').__srHTML=markup;}
    }
    function paint(t){if(!mounted)return;now=Math.max(0,Math.min(f.ms,Math.round(Number(t)||0)));scrub.value=String(now);one('clock').textContent=srClock(now)+'.'+Math.floor(now%1000/100);
      scrub.setAttribute('aria-valuetext',one('clock').textContent);
      if(selectedTime&&Number(selectedTime.dataset.srJump)!==now)selectTime(null);
      series();if(map)drawMap();}
    function pause(){if(id)cancelAnimationFrame(id);id=0;play.textContent='Play';}
    function frameTick(timestamp){if(!mounted||!dlg.open||!box.isConnected||doc!==frame.contentDocument){pause();return;}
      if(timestamp-last>=50){paint(now+(timestamp-last)*Number(speed.value));last=timestamp;}
      if(now>=f.ms)pause();else id=requestAnimationFrame(frameTick);}
    play.addEventListener('click',function(){if(id){pause();return;}if(now>=f.ms)paint(0);last=performance.now();play.textContent='Pause';id=requestAnimationFrame(frameTick);});
    function jump(t){pause();paint(t);}
    box.addEventListener('click',function(e){var target=e.target.closest('[data-sr-jump],[data-sr-skip]');if(!target)return;selectTime(target.closest('.sr-times,.sr-moment,.sr-stops')?target:null);jump(target.hasAttribute('data-sr-jump')?Number(target.dataset.srJump):now+Number(target.dataset.srSkip));});
    scrub.addEventListener('input',function(){jump(scrub.value);});
    scrub.addEventListener('keydown',function(e){if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();jump(now+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?5000:250));}});
    if(map){
      var tracks=f.tracks.map(function(p,index){return {row:p,index:index,own:p.squad,ally:!!p.ally,tag:p.tag,label:trackName(p,index),spec:p.spec,xy:p.xy};});
      function selectActor(i){
        if(i!=null)showPane('players',false);
        actor=i==null?null:f.tracks[i];one('member').value=i==null?'all':String(i);
        resetCasts();
        lastTick=-1;paint(now);
      }
      camera=BattleMap.mount(box.querySelector('.bm-wrap'),{
        atlas:r.atlas,id:f.map,space:f.space||'ei',dims:f.dims,interval:f.poll,origin:0,tracks:tracks,sample:sample,
        status:function(t,k,ms){return active(t.row[k],ms);},onCounts:describe,
        onPlay:function(){play.click();},onSelect:selectActor
      });
      one('member').addEventListener('change',function(){var i=this.value==='all'?null:Number(this.value);camera.setFocus(i);selectActor(i);});
    }
    var ro=new ResizeObserver(function(){if(mounted)paint(now);});ro.observe(chart);
    function stop(){document.body.classList.remove('replay-open');headline.remove();pause();mounted=false;if(camera)camera.destroy();ro.disconnect();dlg.removeEventListener('close',stop);if(doc.__srStop===stop)doc.__srStop=null;}
    function opening(){
      // Explicit highlight clocks, even 0:00, are never moved. A general fight
      // selection should show a real exchange rather than an empty first poll.
      if(trigger.hasAttribute('data-sr-start'))return Number(trigger.dataset.srStart);
      if(!map)return 0;
      for(var t of [f.burst_ms,f.peak_in_ms]){
        if(t!=null&&tracks.some(function(row){return sample(row,t);}))return t;
      }
      var first=f.ms;
      for(var row of tracks){
        var a=row.row;
        for(var i=0;i<a.xy.length/2;++i){
          var tick=(a.first+i)*f.poll;
          if(tick>=first)break;
          if(tick>=0&&sample(row,tick)){first=tick;break;}
        }
      }
      return first<f.ms?first:0;
    }
    doc.__srStop=stop;dlg.addEventListener('close',stop);paint(opening());
  }
'''
