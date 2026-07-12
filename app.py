<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sentinel — Fraud Detection</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root{
    --bg:#FFFFFF;
    --surface:#F6F7F9;
    --surface-2:#EEF0F4;
    --ink:#10151F;
    --muted:#5B6472;
    --muted-2:#98A1AF;
    --line:#E4E7EC;
    --accent:#2647E0;
    --accent-dim:#EBEFFD;
    --accent-ink:#16309E;
    --risk:#C13A22;
    --risk-dim:#FBEBE6;
    --safe:#177A54;
    --safe-dim:#E7F5EE;
    --display:'Space Grotesk', sans-serif;
    --sans:'Inter', sans-serif;
    --mono:'IBM Plex Mono', monospace;
  }
  *{margin:0;padding:0;box-sizing:border-box;}
  html{scroll-behavior:smooth;}
  body{
    background:var(--bg);color:var(--ink);font-family:var(--sans);
    line-height:1.6;-webkit-font-smoothing:antialiased;
  }
  ::selection{background:var(--accent);color:#fff;}
  a{color:inherit;}
  .wrap{max-width:1100px;margin:0 auto;padding:0 32px;}

  /* ---------- Nav ---------- */
  nav{
    position:sticky;top:0;z-index:50;background:rgba(255,255,255,.86);
    backdrop-filter:blur(10px);border-bottom:1px solid var(--line);
  }
  .nav-row{display:flex;align-items:center;justify-content:space-between;padding:16px 0;}
  .logo{display:flex;align-items:center;gap:9px;}
  .logo-mark{
    width:9px;height:9px;border-radius:2px;background:var(--safe);
    box-shadow:0 0 0 3px var(--safe-dim);
  }
  .logo-name{font-family:var(--display);font-weight:700;font-size:17px;letter-spacing:-0.01em;}
  .nav-links{display:flex;gap:32px;font-size:14px;color:var(--muted);}
  .nav-links a{text-decoration:none;transition:.15s;}
  .nav-links a:hover{color:var(--ink);}
  .nav-cta{
    font-family:var(--sans);font-weight:600;font-size:13.5px;
    background:var(--ink);color:#fff;padding:9px 18px;border-radius:7px;
    text-decoration:none;transition:.15s;
  }
  .nav-cta:hover{background:var(--accent);}
  .nav-mobile-hide{display:flex;}
  @media (max-width:760px){.nav-mobile-hide{display:none;}}

  /* ---------- Hero ---------- */
  .hero{padding:76px 0 64px;}
  .hero-grid{display:grid;grid-template-columns:1.05fr .95fr;gap:56px;align-items:center;}
  @media (max-width:860px){.hero-grid{grid-template-columns:1fr;gap:40px;}}

  .eyebrow{
    display:inline-flex;align-items:center;gap:7px;
    font-family:var(--mono);font-size:11.5px;color:var(--accent-ink);
    background:var(--accent-dim);padding:6px 11px;border-radius:20px;
    letter-spacing:.03em;margin-bottom:20px;
  }
  .eyebrow-dot{width:6px;height:6px;border-radius:50%;background:var(--accent);}

  h1{
    font-family:var(--display);font-weight:700;font-size:46px;line-height:1.1;
    letter-spacing:-0.02em;
  }
  .hero p.lead{color:var(--muted);font-size:16.5px;margin-top:18px;max-width:480px;}

  .hero-actions{display:flex;gap:14px;margin-top:30px;flex-wrap:wrap;}
  .btn-primary{
    font-family:var(--sans);font-weight:600;font-size:14.5px;
    background:var(--ink);color:#fff;padding:13px 22px;border-radius:8px;
    text-decoration:none;transition:.15s;display:inline-block;
  }
  .btn-primary:hover{background:var(--accent);}
  .btn-secondary{
    font-family:var(--sans);font-weight:600;font-size:14.5px;color:var(--ink);
    padding:13px 22px;border-radius:8px;border:1px solid var(--line);
    text-decoration:none;transition:.15s;display:inline-block;
  }
  .btn-secondary:hover{border-color:var(--ink);}

  .stat-row{display:flex;gap:28px;margin-top:36px;flex-wrap:wrap;}
  .stat{}
  .stat-num{font-family:var(--mono);font-weight:600;font-size:21px;}
  .stat-label{font-family:var(--mono);font-size:11px;color:var(--muted-2);margin-top:3px;}

  /* ---------- Hero preview card ---------- */
  .preview-card{
    background:var(--ink);border-radius:16px;padding:22px;color:#fff;
    position:relative;overflow:hidden;
  }
  .preview-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;}
  .preview-label{font-family:var(--mono);font-size:11px;color:#8B94A6;letter-spacing:.04em;}
  .preview-live{
    display:flex;align-items:center;gap:6px;font-family:var(--mono);font-size:10px;color:#5FE3A7;
  }
  .preview-live-dot{width:5px;height:5px;border-radius:50%;background:#5FE3A7;animation:blink 1.6s ease-in-out infinite;}
  @keyframes blink{0%,100%{opacity:1;}50%{opacity:.3;}}

  .preview-row{
    display:flex;align-items:center;justify-content:space-between;
    padding:11px 0;border-bottom:1px solid rgba(255,255,255,.08);
    font-family:var(--mono);font-size:12.5px;
  }
  .preview-row:last-of-type{border-bottom:none;}
  .preview-id{color:#8B94A6;}
  .preview-amt{color:#fff;}
  .preview-tag{
    font-size:10px;padding:3px 8px;border-radius:5px;font-family:var(--mono);
  }
  .preview-tag.clear{background:rgba(95,227,167,.14);color:#5FE3A7;}
  .preview-tag.flag{background:rgba(232,109,84,.16);color:#E86D54;}

  .preview-scan{
    position:absolute;left:0;right:0;height:60px;
    background:linear-gradient(180deg, rgba(38,71,224,0) 0%, rgba(38,71,224,.18) 50%, rgba(38,71,224,0) 100%);
    animation:sweep 3s linear infinite;pointer-events:none;
  }
  @keyframes sweep{0%{top:-60px;}100%{top:100%;}}

  /* ---------- Section shared ---------- */
  section{padding:64px 0;}
  .section-head{max-width:560px;margin-bottom:40px;}
  .section-eyebrow{font-family:var(--mono);font-size:11.5px;color:var(--muted-2);letter-spacing:.05em;text-transform:uppercase;}
  h2{font-family:var(--display);font-weight:700;font-size:28px;margin-top:10px;letter-spacing:-0.01em;}
  .section-head p{color:var(--muted);font-size:15px;margin-top:10px;}

  /* ---------- How it works ---------- */
  .steps{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;border-top:1px solid var(--line);padding-top:40px;}
  @media (max-width:760px){.steps{grid-template-columns:1fr;}}
  .step-num{font-family:var(--mono);font-size:12px;color:var(--accent);}
  .step h3{font-family:var(--display);font-weight:600;font-size:17px;margin-top:10px;}
  .step p{color:var(--muted);font-size:14px;margin-top:8px;}

  /* ---------- Demo ---------- */
  .demo-section{background:var(--surface);border-top:1px solid var(--line);border-bottom:1px solid var(--line);}
  .demo-grid{display:grid;grid-template-columns:1fr 1fr;gap:0;background:var(--bg);border:1px solid var(--line);border-radius:16px;overflow:hidden;}
  @media (max-width:820px){.demo-grid{grid-template-columns:1fr;}}
  .demo-col{padding:28px;}
  .demo-col + .demo-col{border-left:1px solid var(--line);}
  @media (max-width:820px){.demo-col + .demo-col{border-left:none;border-top:1px solid var(--line);}}

  .demo-label{font-family:var(--mono);font-size:11px;color:var(--muted-2);text-transform:uppercase;letter-spacing:.05em;margin-bottom:14px;}
  .sample-btns{display:flex;gap:8px;margin-bottom:16px;}
  .btn-sm{
    font-family:var(--mono);font-size:11.5px;background:var(--surface);
    border:1px solid var(--line);color:var(--muted);padding:7px 12px;
    border-radius:6px;cursor:pointer;transition:.15s;
  }
  .btn-sm:hover{border-color:var(--accent);color:var(--accent-ink);background:var(--accent-dim);}

  label{
    display:block;font-family:var(--mono);font-size:11px;color:var(--muted);
    margin-bottom:7px;text-transform:uppercase;letter-spacing:.04em;
  }
  textarea{
    width:100%;background:var(--surface);border:1px solid var(--line);
    color:var(--ink);font-family:var(--mono);font-size:12.5px;
    border-radius:8px;padding:12px;resize:vertical;min-height:110px;outline:none;transition:.15s;
  }
  textarea:focus{border-color:var(--accent);background:#fff;}

  .amount-row{display:flex;gap:14px;margin-top:16px;align-items:flex-end;}
  .amount-field{flex:1;}
  input[type="number"]{
    width:100%;background:var(--surface);border:1px solid var(--line);
    color:var(--ink);font-family:var(--mono);font-size:14px;
    border-radius:8px;padding:10px 12px;outline:none;transition:.15s;
  }
  input[type="number"]:focus{border-color:var(--accent);background:#fff;}

  .analyze-btn{
    font-family:var(--sans);font-weight:600;font-size:14px;
    background:var(--ink);color:#fff;border:none;
    padding:12px 20px;border-radius:8px;cursor:pointer;transition:.15s;white-space:nowrap;
  }
  .analyze-btn:hover{background:var(--accent);}
  .analyze-btn:disabled{opacity:.5;cursor:not-allowed;}
  .error-msg{color:var(--risk);font-family:var(--mono);font-size:12px;margin-top:10px;display:none;}

  /* result col */
  .result-empty{
    height:100%;min-height:220px;display:flex;flex-direction:column;
    align-items:flex-start;justify-content:center;color:var(--muted-2);
  }
  .result-empty p{font-family:var(--mono);font-size:12.5px;max-width:220px;}

  .verdict{
    display:inline-flex;align-items:center;gap:8px;
    font-family:var(--mono);font-weight:600;font-size:12.5px;
    padding:7px 13px;border-radius:6px;letter-spacing:.02em;
  }
  .verdict.clear{background:var(--safe-dim);color:var(--safe);}
  .verdict.flagged{background:var(--risk-dim);color:var(--risk);}
  .verdict-dot{width:6px;height:6px;border-radius:50%;background:currentColor;}

  .prob-num{font-family:var(--mono);font-size:44px;font-weight:600;line-height:1;margin-top:16px;}
  .prob-label{font-family:var(--mono);font-size:11px;color:var(--muted);margin-top:4px;}

  .meter{margin-top:18px;height:7px;background:var(--surface);border-radius:20px;overflow:hidden;border:1px solid var(--line);}
  .meter-fill{height:100%;width:0%;border-radius:20px;background:linear-gradient(90deg, var(--safe), var(--risk));transition:width 1s cubic-bezier(.16,1,.3,1);}
  .meter-scale{display:flex;justify-content:space-between;font-family:var(--mono);font-size:9.5px;color:var(--muted-2);margin-top:6px;}

  .factor-list{margin-top:22px;}
  .factor-list-title{font-family:var(--mono);font-size:10.5px;color:var(--muted-2);text-transform:uppercase;letter-spacing:.05em;margin-bottom:10px;}
  .factor{display:flex;align-items:center;gap:10px;padding:7px 0;}
  .factor-name{font-family:var(--mono);font-size:11.5px;width:34px;color:var(--muted);}
  .factor-bar-wrap{flex:1;height:5px;background:var(--surface);border-radius:3px;overflow:hidden;}
  .factor-bar{height:100%;background:var(--accent);border-radius:3px;}
  .factor-val{font-family:var(--mono);font-size:11px;color:var(--muted-2);width:34px;text-align:right;}

  /* ---------- Model performance ---------- */
  .tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:32px;}
  @media (max-width:700px){.tiles{grid-template-columns:1fr 1fr;}}
  .tile{border:1px solid var(--line);border-radius:12px;padding:18px;}
  .tile-label{font-family:var(--mono);font-size:10.5px;color:var(--muted-2);text-transform:uppercase;letter-spacing:.04em;}
  .tile-val{font-family:var(--display);font-weight:700;font-size:26px;margin-top:8px;color:var(--safe);}

  table{width:100%;border-collapse:collapse;margin-top:32px;font-family:var(--mono);font-size:13px;}
  th,td{text-align:left;padding:13px 14px;border-bottom:1px solid var(--line);}
  th{color:var(--muted-2);font-weight:500;font-size:10.5px;text-transform:uppercase;letter-spacing:.04em;}
  td.metric-name{color:var(--muted);}
  tr.tuned td{color:var(--safe);font-weight:500;}
  tr.tuned td.metric-name{color:var(--ink);font-weight:600;}
  .row-tag{font-size:9.5px;padding:2px 8px;border-radius:4px;margin-left:8px;font-family:var(--mono);}
  .row-tag.warn{background:var(--risk-dim);color:var(--risk);}
  .row-tag.good{background:var(--safe-dim);color:var(--safe);}
  .row-tag.pending{background:var(--surface-2);color:var(--muted);}

  /* ---------- Footer ---------- */
  footer{border-top:1px solid var(--line);padding:28px 0;}
  .footer-row{display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;color:var(--muted-2);font-family:var(--mono);font-size:11.5px;}

  @media (prefers-reduced-motion: reduce){*{animation:none !important;transition:none !important;}}

  /* ---------- Splash (logo opening) ---------- */
  .splash{
    position:fixed;inset:0;z-index:200;background:var(--ink);
    display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;
    animation:splashOut .5s ease 1.3s forwards;
  }
  .splash-mark{animation:splashPop .6s cubic-bezier(.34,1.56,.64,1);}
  .splash-ring{stroke-dasharray:151;stroke-dashoffset:151;animation:ringDraw .7s ease .1s forwards;}
  .splash-check{stroke-dasharray:34;stroke-dashoffset:34;animation:checkDraw .4s ease .55s forwards;}
  .splash-name{font-family:var(--display);font-weight:700;font-size:20px;color:#fff;letter-spacing:.08em;opacity:0;animation:fadeUp .5s ease .5s forwards;}
  .splash-tag{font-family:var(--mono);font-size:12px;color:#8B94A6;opacity:0;animation:fadeUp .5s ease .65s forwards;}
  @keyframes splashPop{0%{transform:scale(.6);opacity:0;}100%{transform:scale(1);opacity:1;}}
  @keyframes ringDraw{to{stroke-dashoffset:0;}}
  @keyframes checkDraw{to{stroke-dashoffset:0;}}
  @keyframes fadeUp{0%{opacity:0;transform:translateY(6px);}100%{opacity:1;transform:translateY(0);}}
  @keyframes splashOut{0%{opacity:1;visibility:visible;}100%{opacity:0;visibility:hidden;pointer-events:none;}}

  /* ---------- Auth gate ---------- */
  .auth-gate{
    position:fixed;inset:0;z-index:150;background:var(--bg);
    display:flex;align-items:center;justify-content:center;padding:24px;
    opacity:0;animation:fadeUp .4s ease forwards;
  }
  .auth-card{width:100%;max-width:380px;border:1px solid var(--line);border-radius:16px;padding:32px;background:#fff;box-shadow:0 12px 40px rgba(16,21,31,.06);}
  .auth-title{font-family:var(--display);font-weight:700;font-size:21px;letter-spacing:-0.01em;}
  .auth-sub{color:var(--muted);font-size:13.5px;margin-top:6px;margin-bottom:20px;}
  .auth-view input{
    width:100%;background:var(--surface);border:1px solid var(--line);color:var(--ink);
    font-family:var(--sans);font-size:14px;border-radius:8px;padding:11px 12px;outline:none;transition:.15s;
  }
  .auth-view input:focus{border-color:var(--accent);background:#fff;}
  .auth-view label{margin-top:2px;}
  .code-input{font-family:var(--mono);font-size:20px;letter-spacing:.3em;text-align:center;}
  .auth-btn{
    width:100%;margin-top:20px;font-family:var(--sans);font-weight:600;font-size:14.5px;
    background:var(--ink);color:#fff;border:none;padding:13px;border-radius:8px;cursor:pointer;transition:.15s;
  }
  .auth-btn:hover{background:var(--accent);}
  .auth-btn:disabled{opacity:.5;cursor:not-allowed;}
  .auth-error{color:var(--risk);font-family:var(--mono);font-size:12px;margin-top:12px;min-height:1px;display:none;}
  .auth-links{margin-top:18px;display:flex;flex-direction:column;gap:8px;font-size:13px;}
  .auth-links a{color:var(--accent-ink);text-decoration:none;cursor:pointer;}
  .auth-links a:hover{text-decoration:underline;}

  /* ---------- Nav user badge ---------- */
  .nav-user{display:flex;align-items:center;gap:12px;font-family:var(--mono);font-size:12px;color:var(--muted);}
  .nav-logout{
    font-family:var(--sans);font-weight:600;font-size:12.5px;background:none;
    border:1px solid var(--line);color:var(--ink);padding:6px 12px;border-radius:6px;cursor:pointer;transition:.15s;
  }
  .nav-logout:hover{border-color:var(--ink);}

  /* ---------- V3: tabs ---------- */
  .tab-bar{display:flex;gap:6px;margin-bottom:24px;border-bottom:1px solid var(--line);}
  .tab-btn{
    font-family:var(--mono);font-size:12.5px;color:var(--muted);background:none;border:none;
    padding:10px 4px;margin-right:22px;cursor:pointer;position:relative;top:1px;
    border-bottom:2px solid transparent;transition:.15s;
  }
  .tab-btn:hover{color:var(--ink);}
  .tab-btn.active{color:var(--ink);border-bottom-color:var(--accent);font-weight:600;}
  .tab-panel{display:none;}
  .tab-panel.active{display:block;}

  /* ---------- V3: threshold slider ---------- */
  .threshold-bar{
    display:flex;align-items:center;gap:16px;flex-wrap:wrap;
    background:var(--bg);border:1px solid var(--line);border-radius:12px;
    padding:16px 20px;margin-bottom:24px;
  }
  .threshold-label{font-family:var(--mono);font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap;}
  .threshold-bar input[type="range"]{
    flex:1;min-width:140px;accent-color:var(--accent);cursor:pointer;
  }
  .threshold-val{font-family:var(--mono);font-weight:600;font-size:14px;color:var(--accent-ink);min-width:38px;text-align:right;}
  .threshold-hint{font-family:var(--mono);font-size:10.5px;color:var(--muted-2);width:100%;}

  /* ---------- V3: batch upload ---------- */
  .upload-zone{
    border:1.5px dashed var(--line);border-radius:12px;padding:32px;text-align:center;
    background:var(--surface);transition:.15s;cursor:pointer;
  }
  .upload-zone:hover, .upload-zone.dragover{border-color:var(--accent);background:var(--accent-dim);}
  .upload-zone input[type="file"]{display:none;}
  .upload-zone p{font-family:var(--mono);font-size:12.5px;color:var(--muted);}
  .upload-zone .upload-filename{color:var(--ink);font-weight:600;margin-top:4px;}
  .batch-actions{display:flex;gap:10px;margin-top:16px;flex-wrap:wrap;align-items:center;}
  .batch-progress{font-family:var(--mono);font-size:12px;color:var(--muted);margin-top:12px;display:none;}
  .batch-progress-bar{height:5px;background:var(--surface);border-radius:20px;overflow:hidden;margin-top:6px;border:1px solid var(--line);}
  .batch-progress-fill{height:100%;width:0%;background:var(--accent);border-radius:20px;transition:width .2s ease;}

  .data-table-wrap{overflow-x:auto;margin-top:20px;border:1px solid var(--line);border-radius:10px;}
  .data-table{width:100%;border-collapse:collapse;font-family:var(--mono);font-size:12.5px;}
  .data-table th,.data-table td{text-align:left;padding:10px 14px;border-bottom:1px solid var(--line);white-space:nowrap;}
  .data-table th{
    color:var(--muted-2);font-weight:500;font-size:10px;text-transform:uppercase;letter-spacing:.04em;
    background:var(--surface);cursor:pointer;user-select:none;position:sticky;top:0;
  }
  .data-table th:hover{color:var(--ink);}
  .data-table th.sorted::after{content:' ▾';color:var(--accent);}
  .data-table th.sorted.asc::after{content:' ▴';}
  .data-table tbody tr:last-child td{border-bottom:none;}
  .data-table tbody tr:hover{background:var(--surface);}
  .verdict-pill{
    display:inline-flex;align-items:center;gap:5px;font-family:var(--mono);font-weight:600;
    font-size:11px;padding:3px 9px;border-radius:5px;
  }
  .verdict-pill.clear{background:var(--safe-dim);color:var(--safe);}
  .verdict-pill.flagged{background:var(--risk-dim);color:var(--risk);}
  .table-empty{font-family:var(--mono);font-size:12.5px;color:var(--muted-2);padding:24px;text-align:center;}

  /* ---------- V3: history filters ---------- */
  .filter-row{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin-bottom:20px;}
  .filter-field{min-width:130px;}
  .filter-field label{margin-bottom:5px;}
  .filter-field select,.filter-field input[type="date"],.filter-field input[type="number"]{
    width:100%;background:var(--surface);border:1px solid var(--line);color:var(--ink);
    font-family:var(--mono);font-size:12.5px;border-radius:7px;padding:9px 10px;outline:none;transition:.15s;
  }
  .filter-field select:focus,.filter-field input:focus{border-color:var(--accent);background:#fff;}
  .pagination{display:flex;align-items:center;gap:14px;margin-top:18px;font-family:var(--mono);font-size:12.5px;color:var(--muted);}
  .pagination button{
    font-family:var(--mono);font-size:12px;background:var(--surface);border:1px solid var(--line);
    color:var(--ink);padding:7px 12px;border-radius:6px;cursor:pointer;transition:.15s;
  }
  .pagination button:hover:not(:disabled){border-color:var(--accent);}
  .pagination button:disabled{opacity:.4;cursor:not-allowed;}
  .source-pill{font-family:var(--mono);font-size:10px;color:var(--muted-2);text-transform:uppercase;}
</style>
</head>
<body>

<!-- ============ Splash (logo opening) ============ -->
<div id="splashScreen" class="splash">
  <div class="splash-mark">
    <svg width="52" height="52" viewBox="0 0 52 52" fill="none">
      <circle cx="26" cy="26" r="24" stroke="#5FE3A7" stroke-width="2" class="splash-ring"/>
      <path d="M16 27l7 7 13-15" stroke="#5FE3A7" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" class="splash-check"/>
    </svg>
  </div>
  <div class="splash-name">SENTINEL</div>
  <div class="splash-tag">fraud detection, explained</div>
</div>

<div id="appRoot" style="display:none;">
<nav>
  <div class="wrap nav-row">
    <div class="logo">
      <div class="logo-mark"></div>
      <div class="logo-name">Sentinel</div>
    </div>
    <div class="nav-links nav-mobile-hide">
      <a href="#how">How it works</a>
      <a href="#demo">Try it</a>
      <a href="#model">Model</a>
    </div>
    <a href="#demo" class="nav-cta">Scan a transaction</a>
  </div>
</nav>

<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <div class="eyebrow"><span class="eyebrow-dot"></span>trained on 284,807 real transactions</div>
      <h1>Fraud detection that doesn't get fooled by accuracy.</h1>
      <p class="lead">99.9% of transactions are legitimate — so a model that predicts "not fraud" every time scores 99.9% accuracy and catches nothing. Sentinel is tuned on precision and recall instead, where the real signal lives.</p>
      <div class="hero-actions">
        <a href="#demo" class="btn-primary">Scan a transaction</a>
        <a href="#model" class="btn-secondary">See the model breakdown</a>
      </div>
      <div class="stat-row">
        <div class="stat"><div class="stat-num" id="heroAuc">0.97</div><div class="stat-label">AUC-ROC</div></div>
        <div class="stat"><div class="stat-num">0.17%</div><div class="stat-label">fraud rate in data</div></div>
        <div class="stat"><div class="stat-num" id="heroRecall">0.83</div><div class="stat-label">recall, tuned model</div></div>
      </div>
    </div>

    <div class="preview-card">
      <div class="preview-scan"></div>
      <div class="preview-head">
        <div class="preview-label">// live transaction feed</div>
        <div class="preview-live"><span class="preview-live-dot"></span>monitoring</div>
      </div>
      <div class="preview-row"><span class="preview-id">TXN 44192</span><span class="preview-amt">$43.19</span><span class="preview-tag clear">CLEAR</span></div>
      <div class="preview-row"><span class="preview-id">TXN 44193</span><span class="preview-amt">$1.00</span><span class="preview-tag flag">FLAGGED</span></div>
      <div class="preview-row"><span class="preview-id">TXN 44194</span><span class="preview-amt">$212.40</span><span class="preview-tag clear">CLEAR</span></div>
      <div class="preview-row"><span class="preview-id">TXN 44195</span><span class="preview-amt">$0.50</span><span class="preview-tag flag">FLAGGED</span></div>
      <div class="preview-row"><span class="preview-id">TXN 44196</span><span class="preview-amt">$87.02</span><span class="preview-tag clear">CLEAR</span></div>
    </div>
  </div>
</section>

<section id="how">
  <div class="wrap">
    <div class="section-head">
      <div class="section-eyebrow">Approach</div>
      <h2>Three decisions that made this work</h2>
      <p>Not one model — a pipeline built around a single hard problem: 492 fraud cases out of 284,807 transactions.</p>
    </div>
    <div class="steps">
      <div class="step">
        <div class="step-num">01</div>
        <h3>Rebalance before training</h3>
        <p>SMOTE synthesizes minority-class examples so the model actually sees enough fraud to learn its shape, instead of learning to ignore it.</p>
      </div>
      <div class="step">
        <div class="step-num">02</div>
        <h3>Score on precision & recall</h3>
        <p>Accuracy is thrown out as the headline metric. Precision, recall, F1, and AUC-ROC decide which model ships.</p>
      </div>
      <div class="step">
        <div class="step-num">03</div>
        <h3>Tune the threshold, not just the model</h3>
        <p>Where you set the decision boundary is a business call — catch more fraud, or flag fewer real customers. Both are valid; the tradeoff is explicit.</p>
      </div>
    </div>
  </div>
</section>

<section class="demo-section" id="demo">
  <div class="wrap" style="padding:64px 0;">
    <div class="section-head">
      <div class="section-eyebrow">Try it</div>
      <h2>Scan transactions</h2>
      <p>Score one transaction at a time, upload a CSV for batch scoring, or review the audit trail — all against the trained model.</p>
    </div>

    <div class="threshold-bar">
      <span class="threshold-label">Risk threshold</span>
      <input type="range" id="thresholdSlider" min="0.1" max="0.9" step="0.01" value="0.5" oninput="onThresholdInput()">
      <span class="threshold-val" id="thresholdVal">0.50</span>
      <span class="threshold-hint">Moves the flag/clear line and recomputes verdicts from stored probabilities — nothing gets rescored.</span>
    </div>

    <div class="tab-bar">
      <button class="tab-btn active" id="tabBtnSingle" onclick="switchTab('single')">Single scan</button>
      <button class="tab-btn" id="tabBtnBatch" onclick="switchTab('batch')">Batch upload</button>
      <button class="tab-btn" id="tabBtnHistory" onclick="switchTab('history')">History</button>
    </div>

    <!-- ===== Single scan ===== -->
    <div class="tab-panel active" id="panelSingle">
      <div class="demo-grid">
        <div class="demo-col">
          <div class="demo-label">// feature vector</div>
          <div class="sample-btns">
            <button class="btn-sm" onclick="loadSample('legit')">Load legit sample</button>
            <button class="btn-sm" onclick="loadSample('fraud')">Load fraud sample</button>
          </div>
          <label for="features">V1–V28 (PCA-transformed)</label>
          <textarea id="features" spellcheck="false"></textarea>
          <div class="amount-row">
            <div class="amount-field">
              <label for="amount">Amount ($)</label>
              <input type="number" id="amount" value="43.19" step="0.01">
            </div>
            <button class="analyze-btn" id="analyzeBtn" onclick="analyze()">Analyze</button>
          </div>
          <div class="error-msg" id="errorMsg">Couldn't parse the feature vector — check the format and try again.</div>
        </div>

        <div class="demo-col">
          <div id="resultEmpty" class="result-empty">
            <div class="demo-label" style="margin-bottom:8px;">// result</div>
            <p>Run a scan on the left and the verdict, probability, and contributing signals will appear here.</p>
          </div>
          <div id="resultBlock" style="display:none;">
            <div class="demo-label">// result</div>
            <div class="verdict" id="verdictBadge"><div class="verdict-dot"></div><span id="verdictText">—</span></div>
            <div class="prob-num" id="probNum">0%</div>
            <div class="prob-label">fraud probability</div>
            <div class="meter"><div class="meter-fill" id="meterFill"></div></div>
            <div class="meter-scale"><span>0% low risk</span><span>100% high risk</span></div>
            <div class="factor-list">
              <div class="factor-list-title">Top contributing signals <span id="factorSource" style="font-weight:400;color:var(--muted-2);"></span></div>
              <div id="factorList"></div>
            </div>
          </div>
        </div>
      </div>

      <div class="live-stats" id="liveStats" style="display:none;margin-top:24px;border-top:1px solid var(--line);padding-top:20px;">
        <div class="demo-label">// live usage (this deployment)</div>
        <div style="display:flex;gap:32px;flex-wrap:wrap;font-family:var(--mono);font-size:13px;">
          <div><span id="statTotal">0</span> <span style="color:var(--muted-2);">scans logged</span></div>
          <div><span id="statFlagRate">0%</span> <span style="color:var(--muted-2);">flag rate</span></div>
          <div><span id="statLatency">0ms</span> <span style="color:var(--muted-2);">avg latency</span></div>
        </div>
      </div>
    </div>

    <!-- ===== Batch upload ===== -->
    <div class="tab-panel" id="panelBatch">
      <label for="batchFile" style="display:block;">
        <div class="upload-zone" id="uploadZone">
          <input type="file" id="batchFile" accept=".csv" onchange="onBatchFileSelected()">
          <p>Drop a CSV here or click to choose a file</p>
          <p style="margin-top:4px;">Columns: <code>id</code> (optional), <code>V1</code>…<code>V28</code>, <code>Amount</code></p>
          <p class="upload-filename" id="uploadFilename"></p>
        </div>
      </label>
      <div class="batch-actions">
        <button class="analyze-btn" id="batchUploadBtn" onclick="uploadBatch()" disabled>Score CSV</button>
        <button class="btn-sm" onclick="downloadSampleCsv()">Download sample CSV</button>
        <button class="btn-sm" id="downloadFlaggedBtn" onclick="downloadFlaggedCsv()" style="display:none;">Download flagged rows</button>
      </div>
      <div class="error-msg" id="batchError"></div>
      <div class="batch-progress" id="batchProgress">
        <span id="batchProgressText">Scoring…</span>
        <div class="batch-progress-bar"><div class="batch-progress-fill" id="batchProgressFill"></div></div>
      </div>

      <div class="data-table-wrap" id="batchTableWrap" style="display:none;">
        <table class="data-table" id="batchTable">
          <thead>
            <tr>
              <th data-sort="row">Row</th>
              <th data-sort="id">ID</th>
              <th data-sort="amount">Amount</th>
              <th data-sort="fraud_probability">Probability</th>
              <th data-sort="verdict">Verdict</th>
            </tr>
          </thead>
          <tbody id="batchTableBody"></tbody>
        </table>
      </div>
      <div class="table-empty" id="batchEmpty">Upload a CSV to see per-row results here.</div>
    </div>

    <!-- ===== History ===== -->
    <div class="tab-panel" id="panelHistory">
      <div class="filter-row">
        <div class="filter-field">
          <label for="histVerdict">Verdict</label>
          <select id="histVerdict" onchange="fetchHistory(1)">
            <option value="">All</option>
            <option value="flagged">Flagged</option>
            <option value="clear">Clear</option>
          </select>
        </div>
        <div class="filter-field">
          <label for="histDateFrom">From</label>
          <input type="date" id="histDateFrom" onchange="fetchHistory(1)">
        </div>
        <div class="filter-field">
          <label for="histDateTo">To</label>
          <input type="date" id="histDateTo" onchange="fetchHistory(1)">
        </div>
        <div class="filter-field">
          <label for="histAmountMin">Min amount</label>
          <input type="number" id="histAmountMin" step="0.01" placeholder="0" onchange="fetchHistory(1)">
        </div>
        <div class="filter-field">
          <label for="histAmountMax">Max amount</label>
          <input type="number" id="histAmountMax" step="0.01" placeholder="Any" onchange="fetchHistory(1)">
        </div>
        <button class="btn-sm" onclick="clearHistoryFilters()">Clear filters</button>
      </div>

      <div class="data-table-wrap" id="historyTableWrap" style="display:none;">
        <table class="data-table">
          <thead>
            <tr><th>Date</th><th>Source</th><th>Amount</th><th>Probability</th><th>Verdict</th><th>Latency</th></tr>
          </thead>
          <tbody id="historyTableBody"></tbody>
        </table>
      </div>
      <div class="table-empty" id="historyEmpty">No scans logged yet.</div>

      <div class="pagination" id="historyPagination" style="display:none;">
        <button id="histPrevBtn" onclick="fetchHistory(historyState.page - 1)">← Prev</button>
        <span id="histPageInfo">Page 1 of 1</span>
        <button id="histNextBtn" onclick="fetchHistory(historyState.page + 1)">Next →</button>
        <span id="histTotalInfo" style="margin-left:auto;"></span>
      </div>
    </div>
  </div>
</section>

<section id="model">
  <div class="wrap">
    <div class="section-head">
      <div class="section-eyebrow">Why accuracy lies here</div>
      <h2>Model performance</h2>
      <p>The baseline looks nearly perfect and catches almost nothing. The tuned model trades a little accuracy for the recall that actually matters.</p>
    </div>

    <div class="tiles">
      <div class="tile"><div class="tile-label">Precision</div><div class="tile-val" id="tilePrecision">0.87</div></div>
      <div class="tile"><div class="tile-label">Recall</div><div class="tile-val" id="tileRecall">0.83</div></div>
      <div class="tile"><div class="tile-label">F1 Score</div><div class="tile-val" id="tileF1">0.85</div></div>
      <div class="tile"><div class="tile-label">AUC-ROC</div><div class="tile-val" id="tileAuc">0.97</div></div>
    </div>

    <table>
      <thead><tr><th>Model</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th><th>AUC-ROC</th></tr></thead>
      <tbody>
        <tr>
          <td class="metric-name" id="baseName">Baseline — Logistic Regression<span class="row-tag warn" id="baseTag">misleading</span></td>
          <td id="baseAcc">99.91%</td><td id="basePrec">0.06</td><td id="baseRec">0.02</td><td id="baseF1">0.03</td><td id="baseAuc">0.61</td>
        </tr>
        <tr class="tuned">
          <td class="metric-name" id="tunedName">Tuned — SMOTE + XGBoost<span class="row-tag good" id="tunedTag">deployed</span></td>
          <td id="tunedAcc">99.2%</td><td id="tunedPrec">0.87</td><td id="tunedRec">0.83</td><td id="tunedF1">0.85</td><td id="tunedAuc">0.97</td>
        </tr>
      </tbody>
    </table>
    <p id="metricsNote" style="font-family:var(--mono);font-size:11.5px;color:var(--muted-2);margin-top:14px;display:none;">
      Model not trained on the server yet — numbers above are illustrative placeholders.
    </p>
  </div>
</section>

<footer>
  <div class="wrap footer-row">
    <span>Sentinel — built by Praveen &amp; Aryan</span>
    <span id="apiFooter">API: connecting…</span>
  </div>
</footer>
</div>
<!-- /#appRoot -->

<script>
  const API_URL = "/api/predict"; // same-origin, single Render service
  let currentThreshold = 0.5; // overwritten by /api/config on load

  const legitSample = [-1.36,-0.07,2.54,1.38,-0.34,0.46,0.24,0.10,0.36,0.09,-0.55,-0.62,-0.99,-0.31,1.47,-0.47,0.21,0.03,0.40,0.25,-0.02,0.28,-0.11,0.07,0.13,-0.19,0.13,-0.02];
  const fraudSample = [-3.04,3.65,-6.44,5.87,-4.24,-1.68,-6.90,3.12,-5.09,-9.30,4.55,-9.99,-1.13,-9.83,0.19,-6.86,-11.94,-4.31,1.31,-0.62,1.61,-0.42,-1.13,0.10,0.36,-0.14,0.35,0.12];

  function loadSample(type){
    const data = type === 'fraud' ? fraudSample : legitSample;
    document.getElementById('features').value = JSON.stringify(data);
    document.getElementById('amount').value = type === 'fraud' ? '1.00' : '43.19';
  }
  loadSample('legit');

  function mockScore(features, amount){
    const magnitude = features.reduce((sum, v) => sum + Math.abs(v), 0) / features.length;
    let score = Math.min(0.97, Math.max(0.01, (magnitude - 0.4) / 6));
    if (amount < 5) score = Math.min(0.97, score + 0.15);
    return score;
  }

  // Fallback only — used if /api/predict is unreachable (e.g. model not
  // trained yet). When the live model responds, real SHAP values from the
  // server are used instead of this heuristic.
  function fallbackFactors(features){
    return features.map((v, i) => ({ feature: 'V' + (i + 1), shap_value: Math.abs(v), direction: v >= 0 ? 'increases_risk' : 'decreases_risk' }))
      .sort((a, b) => Math.abs(b.shap_value) - Math.abs(a.shap_value)).slice(0, 5);
  }

  async function analyze(){
    const raw = document.getElementById('features').value.trim();
    const amount = parseFloat(document.getElementById('amount').value);
    const errorMsg = document.getElementById('errorMsg');
    const btn = document.getElementById('analyzeBtn');
    errorMsg.style.display = 'none';

    let features;
    try {
      features = JSON.parse(raw);
      if (!Array.isArray(features) || features.some(v => typeof v !== 'number')) throw new Error();
    } catch(e){
      errorMsg.style.display = 'block';
      return;
    }

    btn.disabled = true;
    btn.textContent = 'Scanning…';

    let probability, factors;
    let usedLiveModel = false;
    try {
      const res = await fetch(API_URL, {
        method:'POST', headers:{'Content-Type':'application/json'}, credentials:'include',
        body: JSON.stringify({features, amount})
      });
      if (!res.ok) throw new Error('API error');
      const data = await res.json();
      if (typeof data.fraud_probability !== 'number') throw new Error('Bad response');
      probability = data.fraud_probability;
      factors = Array.isArray(data.top_factors) ? data.top_factors : fallbackFactors(features);
      usedLiveModel = true;
    } catch(e){
      probability = mockScore(features, amount);
      factors = fallbackFactors(features);
    }

    renderResult(probability, factors, usedLiveModel);
    window.lastProbability = probability;
    btn.disabled = false;
    btn.textContent = 'Analyze';
    if (usedLiveModel) fetchStats(); // refresh live counters after a real scan gets logged
  }

  function renderResult(probability, factors, usedLiveModel){
    document.getElementById('resultEmpty').style.display = 'none';
    document.getElementById('resultBlock').style.display = 'block';

    const pct = Math.round(probability * 100);
    const isFraud = probability >= currentThreshold;
    const verdictBadge = document.getElementById('verdictBadge');
    verdictBadge.className = 'verdict ' + (isFraud ? 'flagged' : 'clear');
    document.getElementById('verdictText').textContent = isFraud ? 'FLAGGED — HIGH RISK' : 'CLEAR — LOW RISK';

    let current = 0;
    const probNum = document.getElementById('probNum');
    const step = Math.max(1, Math.round(pct / 20));
    clearInterval(window._countInterval);
    window._countInterval = setInterval(() => {
      current = Math.min(pct, current + step);
      probNum.textContent = current + '%';
      if (current >= pct) clearInterval(window._countInterval);
    }, 25);
    document.getElementById('meterFill').style.width = pct + '%';

    document.getElementById('factorSource').textContent = usedLiveModel ? '(SHAP, live model)' : '(approximate, offline)';

    const maxAbs = Math.max(...factors.map(f => Math.abs(f.shap_value)), 0.0001);
    document.getElementById('factorList').innerHTML = factors.map(f => {
      const up = f.direction === 'increases_risk';
      return `
      <div class="factor">
        <div class="factor-name">${f.feature}</div>
        <div class="factor-bar-wrap"><div class="factor-bar" style="width:${(Math.abs(f.shap_value)/maxAbs*100).toFixed(0)}%;background:${up ? 'var(--risk)' : 'var(--safe)'}"></div></div>
        <div class="factor-val" style="color:${up ? 'var(--risk)' : 'var(--safe)'}">${up ? '+' : '−'}${Math.abs(f.shap_value).toFixed(3)}</div>
      </div>
    `;}).join('');

    document.getElementById('apiFooter').textContent = usedLiveModel
      ? 'API: connected — live model'
      : 'API: fallback — mock score (model not trained yet)';
  }

  async function fetchStats(){
    try {
      const res = await fetch('/api/stats', {credentials:'include'});
      const d = await res.json();
      if (!d.total_scans) { document.getElementById('liveStats').style.display = 'none'; return; }
      document.getElementById('liveStats').style.display = 'block';
      document.getElementById('statTotal').textContent = d.total_scans;
      document.getElementById('statFlagRate').textContent = Math.round(d.flag_rate * 100) + '%';
      document.getElementById('statLatency').textContent = d.avg_latency_ms.toFixed(1) + 'ms';
    } catch(e){ /* stats are a bonus, fail silently */ }
  }

  async function fetchModelInfo(){
    try {
      const res = await fetch('/api/model-info', {credentials:'include'});
      const data = await res.json();
      if (!data.trained) {
        document.getElementById('metricsNote').style.display = 'block';
        document.getElementById('baseTag').textContent = 'placeholder';
        document.getElementById('baseTag').className = 'row-tag pending';
        document.getElementById('tunedTag').textContent = 'placeholder';
        document.getElementById('tunedTag').className = 'row-tag pending';
        return;
      }
      const b = data.baseline, t = data.tuned;
      document.getElementById('tilePrecision').textContent = t.precision.toFixed(2);
      document.getElementById('tileRecall').textContent = t.recall.toFixed(2);
      document.getElementById('tileF1').textContent = t.f1.toFixed(2);
      document.getElementById('tileAuc').textContent = t.auc.toFixed(2);
      document.getElementById('heroAuc').textContent = t.auc.toFixed(2);
      document.getElementById('heroRecall').textContent = t.recall.toFixed(2);

      document.getElementById('baseAcc').textContent = (b.accuracy*100).toFixed(2)+'%';
      document.getElementById('basePrec').textContent = b.precision.toFixed(2);
      document.getElementById('baseRec').textContent = b.recall.toFixed(2);
      document.getElementById('baseF1').textContent = b.f1.toFixed(2);
      document.getElementById('baseAuc').textContent = b.auc.toFixed(2);

      document.getElementById('tunedAcc').textContent = (t.accuracy*100).toFixed(2)+'%';
      document.getElementById('tunedPrec').textContent = t.precision.toFixed(2);
      document.getElementById('tunedRec').textContent = t.recall.toFixed(2);
      document.getElementById('tunedF1').textContent = t.f1.toFixed(2);
      document.getElementById('tunedAuc').textContent = t.auc.toFixed(2);

      const tunedNameEl = document.getElementById('tunedName');
      tunedNameEl.childNodes[0].textContent = (data.tuned_model_name || 'Tuned model') + ' ';
    } catch(e){ /* keep placeholders on failure */ }
  }

  function checkApiHealth(){
    fetch('/api/health').then(r => r.json()).then(d => {
      if (!d.model_loaded) {
        document.getElementById('apiFooter').textContent = 'API: connected — model not trained yet';
      }
    }).catch(() => {
      document.getElementById('apiFooter').textContent = 'API: unreachable';
    });
  }

  // ===================== App entry (no auth in this build) =====================

  function enterApp(){
    document.getElementById('appRoot').style.display = 'block';
    fetchStats();
    fetchModelInfo();
    checkApiHealth();
    fetchConfig();
  }

  function initApp(){
    enterApp();
  }

  // ===================== V3: threshold ======================

  async function fetchConfig(){
    try {
      const res = await fetch('/api/config', {credentials:'include'});
      const cfg = await res.json();
      const slider = document.getElementById('thresholdSlider');
      slider.min = cfg.min_threshold;
      slider.max = cfg.max_threshold;
      slider.value = cfg.default_threshold;
      currentThreshold = cfg.default_threshold;
      document.getElementById('thresholdVal').textContent = currentThreshold.toFixed(2);
    } catch(e){ /* keep the 0.5 default on failure */ }
  }

  let _historyRefetchTimer = null;

  function onThresholdInput(){
    currentThreshold = parseFloat(document.getElementById('thresholdSlider').value);
    document.getElementById('thresholdVal').textContent = currentThreshold.toFixed(2);

    // Single scan: recompute the verdict badge only — probability doesn't change.
    if (typeof window.lastProbability === 'number'){
      const isFraud = window.lastProbability >= currentThreshold;
      const verdictBadge = document.getElementById('verdictBadge');
      if (verdictBadge){
        verdictBadge.className = 'verdict ' + (isFraud ? 'flagged' : 'clear');
        document.getElementById('verdictText').textContent = isFraud ? 'FLAGGED — HIGH RISK' : 'CLEAR — LOW RISK';
      }
    }

    // Batch: recompute verdict column from stored probabilities, no refetch.
    if (window.batchResults && window.batchResults.length) renderBatchTable();

    // History: pagination + verdict filtering happen server-side (threshold
    // changes which rows count as flagged/clear, so the page contents and
    // total can change) — debounce so dragging the slider doesn't spam requests.
    if (document.getElementById('panelHistory').classList.contains('active')){
      clearTimeout(_historyRefetchTimer);
      _historyRefetchTimer = setTimeout(() => fetchHistory(1), 300);
    }
  }

  // ===================== V3: tabs ======================

  function switchTab(name){
    ['single','batch','history'].forEach(n => {
      document.getElementById('panel' + n[0].toUpperCase() + n.slice(1)).classList.toggle('active', n === name);
      document.getElementById('tabBtn' + n[0].toUpperCase() + n.slice(1)).classList.toggle('active', n === name);
    });
    if (name === 'history' && !window._historyLoadedOnce){
      window._historyLoadedOnce = true;
      fetchHistory(1);
    }
  }

  // ===================== V3: batch upload ======================

  window.batchResults = [];
  let batchSort = { key: 'row', dir: 1 };

  function onBatchFileSelected(){
    const input = document.getElementById('batchFile');
    const nameEl = document.getElementById('uploadFilename');
    const btn = document.getElementById('batchUploadBtn');
    if (input.files.length){
      nameEl.textContent = input.files[0].name;
      btn.disabled = false;
    } else {
      nameEl.textContent = '';
      btn.disabled = true;
    }
  }

  function downloadSampleCsv(){
    const header = ['id', ...Array.from({length:28}, (_,i) => 'V'+(i+1)), 'Amount'];
    const rows = [
      ['sample-legit', ...legitSample, 43.19],
      ['sample-fraud', ...fraudSample, 1.00],
    ];
    const csv = [header, ...rows].map(r => r.join(',')).join('\n');
    triggerDownload(csv, 'sentinel-sample.csv');
  }

  function triggerDownload(text, filename){
    const blob = new Blob([text], {type:'text/csv'});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = filename;
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  async function uploadBatch(){
    const input = document.getElementById('batchFile');
    const errorEl = document.getElementById('batchError');
    const btn = document.getElementById('batchUploadBtn');
    errorEl.style.display = 'none';
    if (!input.files.length) return;

    window.batchResults = [];
    document.getElementById('batchTableWrap').style.display = 'none';
    document.getElementById('batchEmpty').style.display = 'none';
    document.getElementById('downloadFlaggedBtn').style.display = 'none';
    const progress = document.getElementById('batchProgress');
    const progressText = document.getElementById('batchProgressText');
    const progressFill = document.getElementById('batchProgressFill');
    progress.style.display = 'block';
    progressText.textContent = 'Uploading…';
    progressFill.style.width = '0%';
    btn.disabled = true;

    const form = new FormData();
    form.append('file', input.files[0]);

    let total = null, scored = 0, errors = 0;

    try {
      const res = await fetch('/api/predict/batch', { method:'POST', credentials:'include', body: form });
      if (!res.ok){
        const data = await res.json().catch(() => ({}));
        throw new Error(data.error || `Upload failed (${res.status})`);
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true){
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, {stream:true});
        const lines = buffer.split('\n');
        buffer = lines.pop(); // last (possibly incomplete) line stays in the buffer

        for (const line of lines){
          if (!line.trim()) continue;
          const obj = JSON.parse(line);
          if (obj.done){
            total = obj.total;
            progressText.textContent = `Done — ${obj.total} rows, ${obj.flagged} flagged, ${obj.errors} error(s)`;
            progressFill.style.width = '100%';
            continue;
          }
          if (obj.error){ errors++; } else { scored++; }
          window.batchResults.push(obj);
          if (total) progressFill.style.width = Math.round(((scored + errors) / total) * 100) + '%';
          progressText.textContent = `Scoring… ${scored + errors}${total ? '/' + total : ''} rows`;
        }
      }

      renderBatchTable();
      if (window.batchResults.some(r => !r.error)) document.getElementById('downloadFlaggedBtn').style.display = 'inline-block';
      fetchStats();
    } catch(e){
      errorEl.textContent = e.message || 'Batch upload failed.';
      errorEl.style.display = 'block';
      progress.style.display = 'none';
    }
    btn.disabled = false;
  }

  function sortBatchTable(key){
    batchSort.dir = (batchSort.key === key) ? -batchSort.dir : 1;
    batchSort.key = key;
    renderBatchTable();
  }

  function renderBatchTable(){
    const rows = window.batchResults || [];
    const wrap = document.getElementById('batchTableWrap');
    const empty = document.getElementById('batchEmpty');
    if (!rows.length){ wrap.style.display = 'none'; empty.style.display = 'block'; return; }
    wrap.style.display = 'block'; empty.style.display = 'none';

    const sorted = [...rows].sort((a, b) => {
      const k = batchSort.key;
      let av = a[k], bv = b[k];
      if (k === 'verdict'){ av = a.error ? -1 : (a.fraud_probability >= currentThreshold ? 1 : 0); bv = b.error ? -1 : (b.fraud_probability >= currentThreshold ? 1 : 0); }
      if (av === undefined || av === null) av = a.error ? -1 : 0;
      if (bv === undefined || bv === null) bv = b.error ? -1 : 0;
      if (typeof av === 'string') return av.localeCompare(bv) * batchSort.dir;
      return (av - bv) * batchSort.dir;
    });

    document.querySelectorAll('#batchTable th').forEach(th => {
      th.classList.toggle('sorted', th.dataset.sort === batchSort.key);
      th.classList.toggle('asc', th.dataset.sort === batchSort.key && batchSort.dir === 1);
    });

    document.getElementById('batchTableBody').innerHTML = sorted.map(r => {
      if (r.error){
        return `<tr><td>${r.row}</td><td>${r.id ?? ''}</td><td colspan="3" style="color:var(--risk);">${r.error}</td></tr>`;
      }
      const isFraud = r.fraud_probability >= currentThreshold;
      return `<tr>
        <td>${r.row}</td><td>${r.id ?? ''}</td><td>$${r.amount.toFixed(2)}</td>
        <td>${(r.fraud_probability*100).toFixed(2)}%</td>
        <td><span class="verdict-pill ${isFraud ? 'flagged' : 'clear'}">${isFraud ? 'FLAGGED' : 'CLEAR'}</span></td>
      </tr>`;
    }).join('');
  }

  function downloadFlaggedCsv(){
    const flagged = (window.batchResults || []).filter(r => !r.error && r.fraud_probability >= currentThreshold);
    if (!flagged.length){ return; }
    const header = ['row','id','amount','fraud_probability','verdict'];
    const lines = [header.join(','), ...flagged.map(r =>
      [r.row, r.id ?? '', r.amount, r.fraud_probability, 'flagged'].join(',')
    )];
    triggerDownload(lines.join('\n'), `sentinel-flagged-${Math.round(currentThreshold*100)}pct.csv`);
  }

  // Drag & drop onto the upload zone
  document.addEventListener('DOMContentLoaded', () => {
    const zone = document.getElementById('uploadZone');
    if (!zone) return;
    ['dragenter','dragover'].forEach(evt => zone.addEventListener(evt, e => {
      e.preventDefault(); zone.classList.add('dragover');
    }));
    ['dragleave','drop'].forEach(evt => zone.addEventListener(evt, e => {
      e.preventDefault(); zone.classList.remove('dragover');
    }));
    zone.addEventListener('drop', e => {
      const files = e.dataTransfer.files;
      if (files.length){
        document.getElementById('batchFile').files = files;
        onBatchFileSelected();
      }
    });

    document.querySelectorAll('#batchTable th[data-sort]').forEach(th => {
      th.addEventListener('click', () => sortBatchTable(th.dataset.sort));
    });
  });

  // ===================== V3: history ======================

  window.historyState = { page: 1, page_size: 25 };

  function clearHistoryFilters(){
    document.getElementById('histVerdict').value = '';
    document.getElementById('histDateFrom').value = '';
    document.getElementById('histDateTo').value = '';
    document.getElementById('histAmountMin').value = '';
    document.getElementById('histAmountMax').value = '';
    fetchHistory(1);
  }

  async function fetchHistory(page){
    page = Math.max(1, page || 1);
    const params = new URLSearchParams({
      page, page_size: historyState.page_size, threshold: currentThreshold,
    });
    const verdict = document.getElementById('histVerdict').value;
    const dateFrom = document.getElementById('histDateFrom').value;
    const dateTo = document.getElementById('histDateTo').value;
    const amountMin = document.getElementById('histAmountMin').value;
    const amountMax = document.getElementById('histAmountMax').value;
    if (verdict) params.set('verdict', verdict);
    if (dateFrom) params.set('date_from', dateFrom);
    if (dateTo) params.set('date_to', dateTo);
    if (amountMin) params.set('amount_min', amountMin);
    if (amountMax) params.set('amount_max', amountMax);

    try {
      const res = await fetch('/api/predictions/history?' + params.toString(), {credentials:'include'});
      const data = await res.json();
      historyState.page = data.page;
      renderHistoryTable(data);
    } catch(e){ /* leave whatever was last rendered */ }
  }

  function renderHistoryTable(data){
    const wrap = document.getElementById('historyTableWrap');
    const empty = document.getElementById('historyEmpty');
    const pagination = document.getElementById('historyPagination');

    if (!data.items.length){
      wrap.style.display = 'none'; empty.style.display = 'block'; pagination.style.display = 'none';
      empty.textContent = data.total === 0 && !hasHistoryFilters() ? 'No scans logged yet.' : 'No scans match these filters.';
      return;
    }
    wrap.style.display = 'block'; empty.style.display = 'none'; pagination.style.display = 'flex';

    document.getElementById('historyTableBody').innerHTML = data.items.map(r => {
      const isFraud = r.probability >= currentThreshold;
      const date = new Date(r.created_at + 'Z');
      return `<tr>
        <td>${date.toLocaleString()}</td>
        <td><span class="source-pill">${r.source}</span></td>
        <td>$${r.amount.toFixed(2)}</td>
        <td>${(r.probability*100).toFixed(2)}%</td>
        <td><span class="verdict-pill ${isFraud ? 'flagged' : 'clear'}">${isFraud ? 'FLAGGED' : 'CLEAR'}</span></td>
        <td>${r.latency_ms ? r.latency_ms.toFixed(1) + 'ms' : '—'}</td>
      </tr>`;
    }).join('');

    document.getElementById('histPageInfo').textContent = `Page ${data.page} of ${data.total_pages}`;
    document.getElementById('histTotalInfo').textContent = `${data.total} scan${data.total === 1 ? '' : 's'}`;
    document.getElementById('histPrevBtn').disabled = data.page <= 1;
    document.getElementById('histNextBtn').disabled = data.page >= data.total_pages;
  }

  function hasHistoryFilters(){
    return !!(document.getElementById('histVerdict').value || document.getElementById('histDateFrom').value ||
      document.getElementById('histDateTo').value || document.getElementById('histAmountMin').value ||
      document.getElementById('histAmountMax').value);
  }

  // Splash plays for ~1.3s (see .splash animation-delay), then we decide
  // whether to show the app or the sign-in gate.
  setTimeout(initApp, 300);
</script>

</body>
</html>
