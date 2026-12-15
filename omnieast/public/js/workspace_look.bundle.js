/* Workspace look: banner, tile icons and arrows on every workspace (styles in workspace_look.css).
   Display only. Leaves alone: the CEO Workspace and the branded Home / Self Service pages (own design),
   workspaces holding a custom block, and any workspace while it is being edited. */
(() => {
	if (window.workspace_look) return;
	const svg = (p) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
	const I = {
		doc: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
		report: '<path d="M4 20V4M4 20h16"/><path d="M8 16v-4M12.5 16V8M17 16v-6"/>',
		board: '<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>',
		person: '<circle cx="12" cy="8" r="4"/><path d="M4.5 21a7.5 7.5 0 0 1 15 0"/>',
		people: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.8a3.5 3.5 0 0 1 0 6.4M18 14.2a6.500 6.500 0 0 1 3.500 5.800"/>',
		cash: '<rect x="2.500" y="6" width="19" height="12" rx="2"/><circle cx="12" cy="12" r="2.600"/><path d="M6 9.500v5M18 9.500v5"/>',
		card: '<rect x="2.500" y="5" width="19" height="14" rx="2"/><path d="M2.500 10h19M6 15h4"/>',
		invoice: '<path d="M5 3v18l2.500-1.500L10 21l2-1.500L14 21l2.500-1.500L19 21V3z"/><path d="M9 8h6M9 12h6"/>',
		book: '<path d="M5 4.500A1.500 1.500 0 0 1 6.500 3H19v15H6.500A1.500 1.500 0 0 0 5 19.500z"/><path d="M5 19.500A1.500 1.500 0 0 0 6.500 21H19M9 7.500h6"/>',
		scale: '<path d="M12 4v16M7 20h10M5 7h14"/><path d="M5 7l-2.500 6h5zM19 7l-2.500 6h5z"/>',
		calendar: '<rect x="3" y="4.500" width="18" height="16.500" rx="2"/><path d="M16 2.500v4M8 2.500v4M3 9.500h18"/>',
		clock: '<circle cx="12" cy="12" r="8.500"/><path d="M12 7.500V12l3 2"/>',
		cart: '<circle cx="9" cy="19.500" r="1.500"/><circle cx="17" cy="19.500" r="1.500"/><path d="M3 4h2.500l2.200 11h10l2-8H6.300"/>',
		box: '<path d="M12 3l8 4.200v9.600L12 21l-8-4.200V7.200z"/><path d="M4 7.200l8 4.300 8-4.300M12 11.500V21"/>',
		truck: '<path d="M3 7h11v9H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="17.500" r="1.800"/><circle cx="17" cy="17.500" r="1.800"/>',
		sign: '<path d="M14.500 4.500l5 5L9 20H4v-5z"/><path d="M3 21h18"/>',
		tag: '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.500" cy="8.500" r="1.300"/>',
		swap: '<path d="M4 8h14l-3.500-3.500M20 16H6l3.500 3.500"/>',
		exit: '<path d="M14 4h5v16h-5M3 12h11M10 8l4 4-4 4"/>',
		upload: '<path d="M12 15V4M8 8l4-4 4 4M4 16v4h16v-4"/>',
		pin: '<path d="M12 21s-7-5.500-7-11a7 7 0 0 1 14 0c0 5.500-7 11-7 11z"/><circle cx="12" cy="10" r="2.500"/>',
		gear: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
		headset: '<path d="M4.500 13v-1a7.500 7.500 0 0 1 15 0v1"/><rect x="3" y="13" width="4.500" height="6" rx="1.500"/><rect x="16.500" y="13" width="4.500" height="6" rx="1.500"/>',
		shield: '<path d="M12 3 4 6v6c0 4.500 3.400 8.300 8 9 4.600-.7 8-4.500 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
		building: '<rect x="5" y="3" width="14" height="18" rx="1.500"/><path d="M9 7.500h2M13 7.500h2M9 11.500h2M13 11.500h2M10 21v-4h4v4"/>',
		bank: '<path d="M3 9l9-5 9 5zM5 9v9M10 9v9M14 9v9M19 9v9M3 21h18"/>',
		gem: '<path d="M6 4h12l3 5-9 11L3 9z"/><path d="M3 9h18M9 9l3 11 3-11"/>',
		star: '<path d="M12 3.500l2.600 5.300 5.900.9-4.300 4.100 1 5.800L12 16.900l-5.200 2.700 1-5.800-4.300-4.100 5.900-.9z"/>',
		arrow: '<path d="M7 17 17 7M8 7h9v9"/>',
	};
	// first match wins: the more specific words come first
	const RULES = [
		[/dashboard|console|board|tracker|pulse/i, "board"],
		[/helpdesk|ticket|support|issue/i, "headset"],
		[/contract.*sign|signature/i, "sign"],
		[/check ?in|check ?out|\blocation|\bcamps?\b/i, "pin"],
		[/leave|holiday|vacation|planner|calendar/i, "calendar"],
		[/attendance|overtime|timesheet|shift|time/i, "clock"],
		[/upload|import/i, "upload"],
		[/clearance|exit|separation|final/i, "exit"],
		[/transfer|reconcil|movement/i, "swap"],
		[/sales report|sell-through/i, "report"],
		[/arrival|travel|trip|visa|vehicle|truck|fleet|driver|delivery|shipment/i, "truck"],
		[/payable|receivable|ageing|aging|ledger|journal|chart of accounts|masters/i, "book"],
		[/trial balance|profit|balance sheet|cash flow|statement|\btax|zatca|\bvat\b/i, "scale"],
		[/cash|voucher|salary|payroll|loan|expense|advance|pay ?slip/i, "cash"],
		[/payment|withdrawal|credit/i, "card"],
		[/bank/i, "bank"],
		[/invoice|billing|quotation/i, "invoice"],
		[/purchase|buying|supplier|material request|procure/i, "cart"],
		[/contract|agreement/i, "sign"],
		[/report|register|summary|analy|trend|salary slip/i, "report"],
		[/appraisal|performance|goal|kpi/i, "star"],
		[/customer|client|lead|opportunit|contact|crm|recruit|applicant|employees|team/i, "people"],
		[/employee|user|candidate|offer|designation/i, "person"],
		[/asset/i, "gem"],
		[/item|stock|warehouse|inventory|bundle|batch|serial/i, "box"],
		[/price|selling|sales|coupon/i, "tag"],
		[/insurance|complian|audit|permission|role/i, "shield"],
		[/company|department|branch|propert|facilit|address|project/i, "building"],
		[/setting|setup|tool|custom|config/i, "gear"],
	];
	const BY_TYPE = { Report: "report", Dashboard: "board", Page: "board" };
	const iconFor = (label, type) => I[(RULES.find(([re]) => re.test(label)) || [])[1] || BY_TYPE[type] || "doc"];
	const AR = /[؀-ۿ]/;

	const open = () => ((frappe.get_route && frappe.get_route()) || [])[0] === "Workspaces";
	const find = () => [...document.querySelectorAll(".layout-main-section")].find((r) => r.offsetParent && r.querySelector(".codex-editor__redactor"));
	const ownDesign = (r) => document.body.classList.contains("ceo-ws") || r.querySelector(".jw-splash, .ceo-hero, .custom-block-widget-box");
	const editing = (r) => !!r.querySelector(".widget.edit-mode, .ce-header[contenteditable='true'], .ce-paragraph[contenteditable='true']");

	function banner(root) {
		let h = root.querySelector(":scope > .wsl-hero");
		const route = frappe.get_route();
		const title = __(route[route.length - 1] || "");
		const now = new Date(), hr = now.getHours();
		const hello = hr < 12 ? __("Good morning") : hr < 17 ? __("Good afternoon") : __("Good evening");
		const name = (frappe.session.user_fullname || "").trim().split(/\s+/)[0] || "";
		const esc = frappe.utils.escape_html;
		const html = `<div class="wsl-hero__eb"><span>${esc(title)}</span></div>
			<div class="wsl-hero__t">${hello}${name ? `, <span>${esc(name)}</span>` : ""}</div>
			<div class="wsl-hero__m"><span class="wsl-chip">${svg(I.calendar)}${now.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" })}</span><span class="wsl-chip">${svg(I.clock)}${now.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}</span></div>`;
		if (!h) {
			h = document.createElement("div");
			h.className = "wsl-hero";
			root.prepend(h);
		}
		if (h._html !== html) h.innerHTML = h._html = html;
	}

	const typeOf = (label) => {
		const d = frappe.workspace && frappe.workspace.page_data;
		const s = ((d && d.shortcuts && d.shortcuts.items) || []).find((x) => x.label === label || __(x.label) === label);
		return s && s.type;
	};
	const el = (cls, html) => Object.assign(document.createElement("div"), { className: cls, innerHTML: svg(html) });

	function paint() {
		const root = open() && find();
		const on = !!root && !ownDesign(root) && !editing(root);
		document.body.classList.toggle("wsl", on);
		if (!on) return;
		root.classList.add("wsl-root");
		banner(root);
		let first = true, run = [], kind = "";
		const endRun = () => run.forEach((b, i) => {
			b.classList.toggle("wsl-new", i === 0);
			b.classList.toggle("wsl-four", run.length > 3 && run.length % 3 !== 0); // figures: 4 a row when 3 would leave a gap
		});
		const blocks = [...root.querySelectorAll(".codex-editor__redactor > .ce-block")].map((b) => {
			const text = b.querySelector(".ce-header, .ce-paragraph");
			const w = b.querySelector(".widget:not(.spacer)");
			if (text && AR.test(text.textContent)) text.lang = "ar";
			return { b, w, head: !!b.querySelector(".ce-header"), skip: !w && !(text && (text.textContent.trim() || text.querySelector("img"))) && !b.querySelector("img, iframe") };
		});
		// a section title with nothing under it is not shown (it is still there in Edit)
		blocks.forEach((x, i) => {
			if (!x.head || x.skip) return;
			const next = blocks.slice(i + 1).find((y) => !y.skip);
			x.skip = !next || next.head;
		});
		blocks.forEach(({ b, w, head, skip }) => {
			b.classList.toggle("wsl-skip", skip);
			b.classList.toggle("wsl-head", head);
			b.classList.toggle("wsl-first", !skip && first);
			if (skip) return;
			first = false;
			const k = w ? (w.className.match(/(shortcut|links|number|quick-list|dashboard)-widget-box/) || [])[1] || "" : "";
			b.classList.toggle("wsl-w", !!w);
			if (k) b.classList.add("wsl-k-" + k);
			if (k !== kind) { endRun(); run = []; kind = k; } // a title has no kind, so it ends a run
			if (k) run.push(b);
		});
		endRun();
		root.querySelectorAll(".shortcut-widget-box, .links-widget-box").forEach((w) => {
			const head = w.querySelector(".widget-head");
			w.classList.toggle("wsl-counted", /\S/.test((w.querySelector(".widget-control") || {}).textContent || ""));
			if (!head || head.querySelector(".wsl-ic")) return;
			const label = (w.querySelector(".widget-title") || w).textContent.trim();
			head.prepend(el("wsl-ic", iconFor(label, typeOf(label))));
			if (w.classList.contains("shortcut-widget-box")) head.append(el("wsl-go", I.arrow));
		});
	}

	// blocks are drawn one by one, so watch the page, only while a workspace is open
	let t, watching = false;
	const soon = () => { clearTimeout(t); t = setTimeout(paint, 40); };
	const mo = new MutationObserver((rs) => {
		if (rs.every((r) => r.target.closest && r.target.closest(".wsl-hero, .wsl-ic, .wsl-go, .chart-container"))) return;
		soon();
	});
	function sync() {
		const on = open();
		if (on && !watching) mo.observe(document.querySelector("#body") || document.body, { childList: true, subtree: true });
		if (!on && watching) mo.disconnect();
		watching = on;
		paint();
	}
	function start() {
		frappe.router.on("change", () => setTimeout(sync, 50));
		setInterval(() => watching && !document.hidden && paint(), 30000); // the clock
		sync();
	}
	window.workspace_look = { paint, icon: (label, type) => svg(iconFor(label, type)), svg: (name) => svg(I[name]) };
	if (window.frappe && frappe.router && frappe.boot && document.querySelector("#body")) start();
	else $(document).on("startup", start);
})();
